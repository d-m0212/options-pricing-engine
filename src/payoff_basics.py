"""Stage 1: expiration payoffs for one long European call and put unit.

The premiums below are illustrative inputs, not model-generated prices.
"""

STRIKE = 100.0
CALL_PREMIUM = 7.0
PUT_PREMIUM = 6.0
EXPIRATION_PRICES = (80.0, 100.0, 120.0)


def call_payoff(stock_price: float, strike: float) -> float:
    """Return the call owner's payoff at expiration, per underlying unit."""
    return max(stock_price - strike, 0.0)


def put_payoff(stock_price: float, strike: float) -> float:
    """Return the put owner's payoff at expiration, per underlying unit."""
    return max(strike - stock_price, 0.0)


def main() -> None:
    """Compare payoffs and buyer profits across three possible final prices."""
    print(f"Strike: ${STRIKE:.2f} | Assumed call premium: ${CALL_PREMIUM:.2f}"
          f" | Assumed put premium: ${PUT_PREMIUM:.2f}")
    print("All figures are per option unit held to expiration.\n")
    print(f"{'Final stock':>12} {'Call payoff':>12} {'Call profit':>12}"
          f" {'Put payoff':>12} {'Put profit':>12}")

    for stock_price in EXPIRATION_PRICES:
        call = call_payoff(stock_price, STRIKE)
        put = put_payoff(stock_price, STRIKE)
        print(f"${stock_price:>11.2f} ${call:>11.2f} ${call - CALL_PREMIUM:>11.2f}"
              f" ${put:>11.2f} ${put - PUT_PREMIUM:>11.2f}")


if __name__ == "__main__":
    main()
