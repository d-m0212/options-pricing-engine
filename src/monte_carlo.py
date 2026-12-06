"""Stage 4: Monte Carlo European option prices under Black-Scholes assumptions."""

import csv
import math
import random
import statistics
from pathlib import Path

from black_scholes import black_scholes_prices
from convergence_chart import save_convergence_chart
from payoff_basics import call_payoff, put_payoff


PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = PROJECT_ROOT / "data" / "monte_carlo_convergence.csv"
CHART_FILE = PROJECT_ROOT / "assets" / "monte_carlo_convergence.svg"

STOCK_PRICE = 100.0
STRIKE = 100.0
TIME_YEARS = 1.0
RATE = 0.05
VOLATILITY = 0.20
SEED = 42
CHECKPOINTS = (1_000, 5_000, 20_000, 100_000)
Z_95 = 1.96  # Approximate two-sided normal multiplier for a 95% interval.


def simulate_convergence(
    stock_price: float,
    strike: float,
    time_years: float,
    rate: float,
    volatility: float,
    checkpoints: tuple[int, ...],
    seed: int,
) -> list[dict]:
    """Reuse a seeded sequence of terminal prices at increasing sample sizes."""
    analytic_prices = black_scholes_prices(stock_price, strike, time_years, rate, volatility)
    if len(checkpoints) < 2 or tuple(sorted(set(checkpoints))) != checkpoints or checkpoints[0] < 2:
        raise ValueError("Checkpoints must be at least two increasing sample sizes, each >= 2.")

    rng = random.Random(seed)
    discount = math.exp(-rate * time_years)
    drift = (rate - 0.5 * volatility**2) * time_years
    diffusion = volatility * math.sqrt(time_years)
    call_values: list[float] = []
    put_values: list[float] = []
    rows = []

    for count in range(1, checkpoints[-1] + 1):
        z = rng.gauss(0.0, 1.0)
        final_stock = stock_price * math.exp(drift + diffusion * z)
        call_values.append(discount * call_payoff(final_stock, strike))
        put_values.append(discount * put_payoff(final_stock, strike))

        if count not in checkpoints:
            continue
        for option, values, analytic in (("call", call_values, analytic_prices[0]),
                                         ("put", put_values, analytic_prices[1])):
            estimate = statistics.fmean(values)
            standard_error = statistics.stdev(values) / math.sqrt(count)
            margin = Z_95 * standard_error
            rows.append({
                "draws": count,
                "option": option,
                "estimate": estimate,
                "analytic_price": analytic,
                "standard_error": standard_error,
                "ci_lower": estimate - margin,
                "ci_upper": estimate + margin,
                "absolute_error": abs(estimate - analytic),
                "seed": seed,
            })
    return rows


def main() -> None:
    """Print comparisons, save a CSV, and draw a standalone SVG chart."""
    rows = simulate_convergence(
        STOCK_PRICE, STRIKE, TIME_YEARS, RATE, VOLATILITY, CHECKPOINTS, SEED
    )
    print(f"S=${STOCK_PRICE:.2f}, K=${STRIKE:.2f}, T={TIME_YEARS:.2f} years, "
          f"r={RATE:.1%}, volatility={VOLATILITY:.1%}, seed={SEED}")
    print("95% intervals are approximate sampling intervals for each estimate.\n")
    print(f"{'Draws':>8} {'Option':>6} {'MC price':>10} {'BS price':>10} "
          f"{'95% interval':>21} {'Abs. error':>11}")
    for row in rows:
        interval = f"[{row['ci_lower']:.4f}, {row['ci_upper']:.4f}]"
        print(f"{row['draws']:>8,} {row['option']:>6} {row['estimate']:>10.4f} "
              f"{row['analytic_price']:>10.4f} {interval:>21} "
              f"{row['absolute_error']:>11.4f}")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        for row in rows:
            writer.writerow({key: value if key in ("option", "draws", "seed")
                             else f"{value:.8f}" for key, value in row.items()})
    save_convergence_chart(rows, CHART_FILE)
    print(f"\nSaved {len(rows)} comparison rows to {OUTPUT_FILE}")
    print(f"Saved convergence chart to {CHART_FILE}")


if __name__ == "__main__":
    main()
