"""Stage 2: price European calls and puts with the Black-Scholes model.

Assumptions: no dividends, constant continuously compounded rate and
volatility, positive time to expiry, and European exercise.
"""

import csv
import math
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = PROJECT_ROOT / "data" / "black_scholes_example.csv"

STRIKE = 100.0
TIME_YEARS = 1.0
RATE = 0.05
VOLATILITY = 0.20
STOCK_PRICES = (80.0, 100.0, 120.0)


def normal_cdf(value: float) -> float:
    """Standard normal cumulative distribution function N(value)."""
    return 0.5 * math.erfc(-value / math.sqrt(2.0))


def black_scholes_prices(
    stock_price: float,
    strike: float,
    time_years: float,
    rate: float,
    volatility: float,
) -> tuple[float, float]:
    """Return (call price, put price) per underlying unit, with no dividends."""
    values = (stock_price, strike, time_years, rate, volatility)
    if not all(math.isfinite(value) for value in values):
        raise ValueError("All pricing inputs must be finite numbers.")
    if stock_price <= 0 or strike <= 0 or time_years <= 0 or volatility <= 0:
        raise ValueError("Stock price, strike, time, and volatility must be positive.")

    volatility_over_period = volatility * math.sqrt(time_years)
    d1 = (math.log(stock_price / strike)
          + (rate + 0.5 * volatility**2) * time_years) / volatility_over_period
    d2 = d1 - volatility_over_period
    discounted_strike = strike * math.exp(-rate * time_years)

    call = stock_price * normal_cdf(d1) - discounted_strike * normal_cdf(d2)
    put = discounted_strike * normal_cdf(-d2) - stock_price * normal_cdf(-d1)
    return call, put


def main() -> None:
    """Show a small pricing table, check parity, and save the input/output rows."""
    rows = []
    discounted_strike = STRIKE * math.exp(-RATE * TIME_YEARS)
    print(f"Strike: ${STRIKE:.2f} | Time: {TIME_YEARS:.2f} years"
          f" | Rate: {RATE:.1%} | Volatility: {VOLATILITY:.1%}")
    print("European options, no dividends; prices are per underlying unit.\n")
    print(f"{'Stock today':>12} {'Call price':>12} {'Put price':>12} {'Parity gap':>14}")

    for stock_price in STOCK_PRICES:
        call, put = black_scholes_prices(
            stock_price, STRIKE, TIME_YEARS, RATE, VOLATILITY
        )
        # For these assumptions: call - put = stock_price - discounted_strike.
        parity_gap = (call - put) - (stock_price - discounted_strike)
        if not math.isclose(parity_gap, 0.0, rel_tol=0.0, abs_tol=1e-10):
            raise ArithmeticError("Put-call parity check failed.")

        print(f"${stock_price:>11.2f} ${call:>11.4f} ${put:>11.4f}"
              f" {parity_gap:>14.2e}")
        rows.append({
            "stock_price": stock_price,
            "strike": STRIKE,
            "time_years": TIME_YEARS,
            "rate": RATE,
            "volatility": VOLATILITY,
            "call_price": f"{call:.8f}",
            "put_price": f"{put:.8f}",
            "parity_gap": f"{parity_gap:.12e}",
        })

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nPut-call parity passed. Saved {len(rows)} rows to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
