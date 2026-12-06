"""Stage 5: invert Black-Scholes prices and plot illustrative strike IVs."""

import csv
import math
from pathlib import Path

from black_scholes import black_scholes_prices
from smile_chart import save_smile_chart


PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_ROOT / "examples" / "illustrative_call_quotes.csv"
OUTPUT_FILE = PROJECT_ROOT / "data" / "illustrative_implied_volatility.csv"
CHART_FILE = PROJECT_ROOT / "assets" / "illustrative_volatility_smile.svg"
PRICE_TOLERANCE = 1e-8


def implied_volatility(
    option_type: str,
    quoted_price: float,
    stock_price: float,
    strike: float,
    time_years: float,
    rate: float,
    price_tolerance: float = PRICE_TOLERANCE,
) -> float:
    """Find annual decimal volatility reproducing a European option price."""
    if option_type not in ("call", "put"):
        raise ValueError("Option type must be 'call' or 'put'.")
    if not math.isfinite(quoted_price) or quoted_price < 0:
        raise ValueError("Quoted price must be finite and nonnegative.")
    if not math.isfinite(price_tolerance) or price_tolerance <= 0:
        raise ValueError("Price tolerance must be finite and positive.")
    # The pricer checks the shared inputs, even when we are solving for sigma.
    black_scholes_prices(stock_price, strike, time_years, rate, 0.20)

    discounted_strike = strike * math.exp(-rate * time_years)
    if option_type == "call":
        minimum, maximum, index = max(stock_price - discounted_strike, 0.0), stock_price, 0
    else:
        minimum, maximum, index = max(discounted_strike - stock_price, 0.0), discounted_strike, 1

    if quoted_price < minimum - price_tolerance or quoted_price >= maximum:
        raise ValueError(f"{option_type} quote must lie between {minimum:.8f} "
                         f"(zero-vol limit) and {maximum:.8f} (unattainable upper limit).")
    if abs(quoted_price - minimum) <= price_tolerance:
        return 0.0  # Limiting case: Black-Scholes pricer itself requires sigma > 0.

    def model_price(volatility: float) -> float:
        return black_scholes_prices(stock_price, strike, time_years, rate, volatility)[index]

    low, high = 0.0, 0.50
    while model_price(high) < quoted_price and high < 10.0:
        high = min(2.0 * high, 10.0)
    if model_price(high) < quoted_price:
        raise ValueError("Quote implies volatility above the 1000% solver cap.")

    for _ in range(200):
        midpoint = (low + high) / 2.0
        difference = model_price(midpoint) - quoted_price
        if abs(difference) <= price_tolerance:
            return midpoint
        if difference < 0:
            low = midpoint
        else:
            high = midpoint
    raise ArithmeticError("Bisection did not reach the requested price tolerance.")


def main() -> None:
    """Read illustrative quotes, invert each, save results and a labeled chart."""
    with INPUT_FILE.open(newline="", encoding="utf-8") as input_file:
        reader = csv.DictReader(input_file)
        required = {"option_type", "stock_price", "strike", "time_years", "rate", "quoted_price"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"Input CSV needs columns: {sorted(required)}")
        quotes = list(reader)
    if len(quotes) < 3:
        raise ValueError("Need at least three quotes to draw an illustrative curve.")

    rows = []
    print("Illustrative SYNTHETIC call quotes; no observed market data.\n")
    print(f"{'Strike':>8} {'Quote':>10} {'IV':>10} {'Repriced':>11} {'Residual':>11}")
    for quote in quotes:
        option = quote["option_type"].strip().lower()
        stock_price = float(quote["stock_price"])
        strike = float(quote["strike"])
        time_years = float(quote["time_years"])
        rate = float(quote["rate"])
        quoted_price = float(quote["quoted_price"])
        volatility = implied_volatility(
            option, quoted_price, stock_price, strike, time_years, rate
        )
        if volatility == 0.0:
            discounted_strike = strike * math.exp(-rate * time_years)
            repriced = (max(stock_price - discounted_strike, 0.0)
                        if option == "call" else max(discounted_strike - stock_price, 0.0))
        else:
            model_call, model_put = black_scholes_prices(stock_price, strike, time_years, rate, volatility)
            repriced = model_call if option == "call" else model_put
        residual = repriced - quoted_price
        if abs(residual) > PRICE_TOLERANCE:
            raise ArithmeticError(f"Failed to reproduce quote at strike {strike}.")
        rows.append({"option_type": option, "stock_price": stock_price,
                     "strike": strike, "time_years": time_years, "rate": rate,
                     "quoted_price": quoted_price, "implied_volatility": volatility,
                     "repriced": repriced, "residual": residual})
        print(f"${strike:>7.2f} ${quoted_price:>9.2f} {volatility:>9.2%} "
              f"${repriced:>10.4f} {residual:>11.2e}")

    if any(row["option_type"] != "call" for row in rows):
        raise ValueError("This illustrative smile chart expects call quotes only.")
    if len({row["strike"] for row in rows}) != len(rows):
        raise ValueError("The illustrative smile needs unique strike prices.")
    if len({(row["stock_price"], row["time_years"], row["rate"]) for row in rows}) != 1:
        raise ValueError("All smile quotes must share stock price, time, and rate.")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        for row in rows:
            writer.writerow({key: value if key == "option_type" else f"{value:.10f}"
                             for key, value in row.items()})
    save_smile_chart(rows, CHART_FILE)
    print(f"\nSaved {len(rows)} rows to {OUTPUT_FILE}")
    print(f"Saved synthetic smile chart to {CHART_FILE}")


if __name__ == "__main__":
    main()
