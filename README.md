# European Options Pricing Engine

I built this Python project to see how an option's payoff at expiration becomes a theoretical price today, how that price responds to its inputs, and how simulation compares with the analytical formula. It prices European calls and puts with the no-dividend Black–Scholes model, calculates five Greeks, estimates prices by Monte Carlo, and solves for implied volatility from a quoted premium.

## Main results

With a $100 stock and strike, one year remaining, a 5% continuously compounded rate, and 20% annual volatility, Black–Scholes gives a **$10.4506 call** and **$5.5735 put**. A seeded 100,000-draw Monte Carlo run gives **$10.5068** and **$5.5736**; both analytical prices fall inside the run's approximate 95% sampling intervals. All 10 Greek formula checks agree closely with numerical derivatives. These are **model consistency checks**, not trading results or empirical market validation. See [the research notes](RESEARCH.md) for the complete setup, findings, and limitations.

![Monte Carlo price estimates with approximate sampling intervals and analytical reference prices](assets/monte_carlo_convergence.svg)

The implied-volatility example uses **synthetic premiums constructed for this exercise**. Its [smile chart](assets/illustrative_volatility_smile.svg) demonstrates the solver and **does not show observed market data**.

## Project stages

| Stage | Topic | Status |
| --- | --- | --- |
| 1 | Call and put expiration payoffs | Complete |
| 2 | Black–Scholes analytical prices | Complete |
| 3 | Greeks and numerical checks | Complete |
| 4 | Monte Carlo prices and confidence intervals | Complete |
| 5 | Implied volatility and volatility smile | Complete |
| 6 | Research results and limitations | Complete |

## Run stage 1

Use Python 3.10 or newer. The scripts use only the Python standard library. From this project folder, create and activate a virtual environment, then run the stages in order:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python src/payoff_basics.py
```

The script uses only Python's standard library. The starting example sets a strike of $100 and assumes premiums of $7 for the call and $6 for the put. Those premiums are illustrative inputs, **not** prices calculated by the engine. Each row shows the result for one option unit held to expiration; no contract multiplier, trading costs, or early exercise is modeled.

## Run stage 2

```powershell
python src/black_scholes.py
```

This prints a price and put–call parity check for three illustrative stock prices. It also writes the inputs and higher-precision results to `data/black_scholes_example.csv`. At a $100 stock price and strike, one year remaining, a 5% continuously compounded rate, and 20% annual volatility, the call is about **$10.4506** and the put about **$5.5735** per underlying unit.

The model assumes a European option on a non-dividend-paying underlying, positive time and volatility, and constant rate and volatility. The example values are assumptions, not observed market inputs. The script uses only Python's standard library. Generated `data/` files are excluded from Git.

## Run stage 3

```powershell
python src/greeks.py
```

This calculates Delta, Gamma, Vega, calendar Theta, and Rho for a call and put at the $100 example. It independently estimates the Greeks by repricing options after small changes to one input at a time. The 10 formula-versus-numerical comparisons are saved to `data/greeks_example.csv`. Vega and Rho are quoted per **1.0 change** in the decimal input; multiply by `0.01` for a one percentage point change. Theta is per calendar year; divide by 365 for a rough daily sensitivity with other inputs held fixed.

## Run stage 4

```powershell
python src/monte_carlo.py
```

The script draws possible expiration prices under the **same** no-dividend European Black–Scholes assumptions, averages discounted payoffs, and compares the result with analytical prices at four sample sizes. It saves eight rows to `data/monte_carlo_convergence.csv` and a standalone [convergence chart](assets/monte_carlo_convergence.svg). All code uses Python's standard library. The fixed seed (`42`) makes this illustrative run reproducible. Approximate 95% intervals describe Monte Carlo sampling uncertainty **under the assumed model**, not uncertainty about the market's actual price. One run's absolute error need not decrease at every sample size.

## Run stage 5

```powershell
python src/implied_volatility.py
```

This reads five clearly **synthetic** European call premiums from [illustrative_call_quotes.csv](examples/illustrative_call_quotes.csv), finds the volatility that reprices each premium, and saves `data/illustrative_implied_volatility.csv` and an [illustrative volatility smile](assets/illustrative_volatility_smile.svg). The input premiums were constructed with varying assumed volatilities and rounded to cents; the chart is a demonstration of the inversion and **does not show observed market data**. The solver also accepts a single European put quote through its function. It checks price bounds and repricing residuals and uses only Python's standard library.

## Scope and files

All prices and Greeks are **per underlying unit**. The model assumes European exercise, no dividends, positive time and volatility, and a constant continuously compounded rate and volatility. It does not model bid/ask spreads, fees, early exercise, or actual traded contracts. The checks demonstrate that implementations agree under these assumptions; they do not establish that the assumptions fit a live market.

`src/payoff_basics.py`, `src/black_scholes.py`, `src/greeks.py`, `src/monte_carlo.py`, and `src/implied_volatility.py` implement the five stages. `src/convergence_chart.py` and `src/smile_chart.py` generate the standalone SVG figures. The tracked `examples/` CSV supplies the synthetic quote inputs; the generated `data/` CSVs are excluded from Git. The detailed beginner notes live locally in `lessons/` and are also excluded from Git.
