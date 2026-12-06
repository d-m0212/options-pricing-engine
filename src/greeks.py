"""Stage 3: analytical Black-Scholes Greeks and numerical cross-checks.

All values are per underlying unit. Theta is change per calendar year as
time passes; Vega and Rho are per 1.0 change in their decimal inputs.
"""

import csv
import math
from pathlib import Path

from black_scholes import black_scholes_prices, normal_cdf


PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = PROJECT_ROOT / "data" / "greeks_example.csv"

STOCK_PRICE = 100.0
STRIKE = 100.0
TIME_YEARS = 1.0
RATE = 0.05
VOLATILITY = 0.20
GREEK_NAMES = ("delta", "gamma", "vega", "theta", "rho")


def normal_pdf(value: float) -> float:
    """Height of the standard normal density at value."""
    return math.exp(-0.5 * value**2) / math.sqrt(2.0 * math.pi)


def analytic_greeks(
    stock_price: float,
    strike: float,
    time_years: float,
    rate: float,
    volatility: float,
) -> dict[str, dict[str, float]]:
    """Return call and put Delta, Gamma, Vega, calendar Theta, and Rho."""
    # Reuse the pricing function's input checks rather than accepting bad inputs.
    black_scholes_prices(stock_price, strike, time_years, rate, volatility)

    sqrt_time = math.sqrt(time_years)
    d1 = (math.log(stock_price / strike)
          + (rate + 0.5 * volatility**2) * time_years) / (volatility * sqrt_time)
    d2 = d1 - volatility * sqrt_time
    density = normal_pdf(d1)
    discounted_strike = strike * math.exp(-rate * time_years)

    shared_gamma = density / (stock_price * volatility * sqrt_time)
    shared_vega = stock_price * density * sqrt_time
    shared_theta = -stock_price * density * volatility / (2.0 * sqrt_time)

    return {
        "call": {
            "delta": normal_cdf(d1),
            "gamma": shared_gamma,
            "vega": shared_vega,
            "theta": shared_theta - rate * discounted_strike * normal_cdf(d2),
            "rho": time_years * discounted_strike * normal_cdf(d2),
        },
        "put": {
            "delta": normal_cdf(d1) - 1.0,
            "gamma": shared_gamma,
            "vega": shared_vega,
            "theta": shared_theta + rate * discounted_strike * normal_cdf(-d2),
            "rho": -time_years * discounted_strike * normal_cdf(-d2),
        },
    }


def numerical_greeks(
    stock_price: float,
    strike: float,
    time_years: float,
    rate: float,
    volatility: float,
) -> dict[str, dict[str, float]]:
    """Estimate the same sensitivities by repricing after small input bumps."""
    stock_step = min(0.1, stock_price / 2.0)
    time_step = min(1.0 / 365.0, time_years / 2.0)
    volatility_step = min(0.0001, volatility / 2.0)
    rate_step = 0.0001

    base = black_scholes_prices(stock_price, strike, time_years, rate, volatility)
    stock_up = black_scholes_prices(stock_price + stock_step, strike, time_years, rate, volatility)
    stock_down = black_scholes_prices(stock_price - stock_step, strike, time_years, rate, volatility)
    vol_up = black_scholes_prices(stock_price, strike, time_years, rate, volatility + volatility_step)
    vol_down = black_scholes_prices(stock_price, strike, time_years, rate, volatility - volatility_step)
    time_up = black_scholes_prices(stock_price, strike, time_years + time_step, rate, volatility)
    time_down = black_scholes_prices(stock_price, strike, time_years - time_step, rate, volatility)
    rate_up = black_scholes_prices(stock_price, strike, time_years, rate + rate_step, volatility)
    rate_down = black_scholes_prices(stock_price, strike, time_years, rate - rate_step, volatility)

    estimates = {}
    for index, option in enumerate(("call", "put")):
        estimates[option] = {
            "delta": (stock_up[index] - stock_down[index]) / (2.0 * stock_step),
            "gamma": (stock_up[index] - 2.0 * base[index] + stock_down[index]) / stock_step**2,
            "vega": (vol_up[index] - vol_down[index]) / (2.0 * volatility_step),
            # Calendar Theta is -dPrice/d(time remaining).
            "theta": (time_down[index] - time_up[index]) / (2.0 * time_step),
            "rho": (rate_up[index] - rate_down[index]) / (2.0 * rate_step),
        }
    return estimates


def main() -> None:
    """Print and save analytical values beside numerical approximations."""
    exact = analytic_greeks(STOCK_PRICE, STRIKE, TIME_YEARS, RATE, VOLATILITY)
    approximate = numerical_greeks(STOCK_PRICE, STRIKE, TIME_YEARS, RATE, VOLATILITY)
    tolerances = {"delta": 1e-5, "gamma": 1e-5, "vega": 1e-3,
                  "theta": 1e-3, "rho": 1e-3}

    print(f"S=${STOCK_PRICE:.2f}, K=${STRIKE:.2f}, T={TIME_YEARS:.2f} years, "
          f"r={RATE:.1%}, volatility={VOLATILITY:.1%}")
    print("Vega and Rho below are per 1.0 change in the decimal input; "
          "Theta is per calendar year.\n")
    print(f"{'Option':>6} {'Greek':>7} {'Formula':>12} {'Numerical':>12} {'Abs. error':>12}")
    rows = []
    for option in ("call", "put"):
        for greek in GREEK_NAMES:
            formula = exact[option][greek]
            numerical = approximate[option][greek]
            error = abs(formula - numerical)
            if error > tolerances[greek]:
                raise ArithmeticError(f"{option} {greek} numerical check failed: {error}")
            print(f"{option:>6} {greek:>7} {formula:>12.6f} {numerical:>12.6f} {error:>12.2e}")
            rows.append({"option": option, "greek": greek,
                         "formula": f"{formula:.10f}",
                         "numerical": f"{numerical:.10f}",
                         "absolute_error": f"{error:.10e}"})

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nAll 10 numerical checks passed. Saved {len(rows)} rows to {OUTPUT_FILE}")
    print(f"For a 1 percentage point rise in volatility, call Vega suggests "
          f"about ${exact['call']['vega'] * 0.01:.4f} change.")
    print(f"Call Theta suggests a decrease of about "
          f"${-exact['call']['theta'] / 365.0:.4f} over one calendar day, "
          "with other inputs held fixed.")


if __name__ == "__main__":
    main()
