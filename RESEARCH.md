# Research notes: European options pricing engine

## Question and scope

Can a small, reproducible Python engine calculate European option prices and sensitivities, and can we check its analytical results against separate numerical methods? I used the no-dividend Black–Scholes setup for one underlying unit. The examples are educational parameter choices, **not historical or live market quotes**. This is a pricing-method study, not a strategy backtest or an estimate of trading returns.

## Analytical price and checks

The baseline has stock price `S = $100`, strike `K = $100`, time to expiration `T = 1` year, continuously compounded annual rate `r = 0.05`, and annual volatility `σ = 0.20`. The formula returns a **$10.45058357 call** and **$5.57352602 put**. For the same strike and expiration, the code checks the no-dividend European relation `call - put = S - K exp(-rT)`; the residual at this baseline is zero to displayed precision. The program also rejects non-finite inputs and nonpositive stock price, strike, time, or volatility. Lesson 01's separate payoff function handles the expiration case rather than asking the pricing formula to divide by zero time.

The formula and risk-neutral terminal-price construction follow [Black and Scholes (1973)](https://www.journals.uchicago.edu/doi/abs/10.1086/260062) and [NYU derivatives lecture notes](https://math.nyu.edu/inmemoriam/cai/Courses/Derivatives/lecture5.pdf). The example rate and volatility were chosen for illustration; they were not inferred from a dated data source.

## Greeks: formulas versus repricing

For the baseline inputs, I calculated each Greek analytically and separately estimated it from small up/down changes to the option inputs and repricing. Theta means **calendar-time sensitivity** (`-∂price/∂T`); Vega and Rho are per `1.0` change in decimal volatility and rate, so multiply by `0.01` for a one-percentage-point approximation. The reported check is per underlying unit.

| Greek | Call | Put | Largest absolute numerical-check error |
| --- | ---: | ---: | ---: |
| Delta | 0.636831 | -0.363169 | 8.60 × 10⁻⁷ |
| Gamma | 0.018762 | 0.018762 | 2.30 × 10⁻⁸ |
| Vega | 37.524035 | 37.524035 | 3.04 × 10⁻⁷ |
| Theta, per calendar year | -6.414028 | -1.657880 | 3.73 × 10⁻⁶ |
| Rho | 53.232482 | -41.890461 | 9.30 × 10⁻⁷ |

All 10 checks pass the example's stated tolerances. Finite differences are numerical approximations, so their errors depend on bump sizes; these figures do not prove accuracy for every possible input. The [Columbia Black–Scholes notes](https://www.columbia.edu/~mh2078/FoundationsFE/BlackScholes.pdf) describe the sensitivities and their local-change interpretation.

## Monte Carlo: same model, different calculation

For each independent standard-normal draw `Z`, the script calculates `S_T = S exp[(r - σ²/2)T + σ√T Z]`, then discounts the call and put expiration payoffs by `exp(-rT)`. It simulates **terminal values directly**, not daily paths. With a fixed seed of `42`, successive sample sizes reuse earlier draws. The approximate 95% interval is the sample mean of discounted payoffs plus or minus `1.96 × (sample standard deviation / √n)`.

| Draws | Call estimate | Call 95% interval | Put estimate | Put 95% interval |
| ---: | ---: | ---: | ---: | ---: |
| 1,000 | $10.4053 | [$9.4633, $11.3473] | $5.8042 | [$5.2562, $6.3522] |
| 5,000 | $10.4017 | [$9.9894, $10.8140] | $5.6100 | [$5.3705, $5.8495] |
| 20,000 | $10.4047 | [$10.2026, $10.6069] | $5.6101 | [$5.4897, $5.7305] |
| 100,000 | $10.5068 | [$10.4151, $10.5984] | $5.5736 | [$5.5199, $5.6273] |

At 100,000 draws, the call differs from its analytical price by **$0.0562** and the put by about **$0.00008**. Both analytical prices fall inside that run's intervals. The call's observed absolute error is slightly larger at 100,000 than at 1,000 draws; a single random sequence does not have to improve monotonically. Its *standard error* falls from about **$0.4806** to **$0.0468**. This checks consistency of two methods under one model. The interval describes Monte Carlo sampling error conditional on the model, **not** uncertainty over whether the model describes market prices. See [the convergence chart](assets/monte_carlo_convergence.svg).

## Implied volatility: synthetic inversion example

I supplied five **constructed call premiums**, one each at strikes `$80`, `$90`, `$100`, `$110`, and `$120`, all with `S = $100`, `T = 0.5` years, and `r = 0.04`. They were generated from selected different model volatilities and rounded to cents; [the input table](examples/illustrative_call_quotes.csv) is tracked so the exercise is reproducible. The solver checks no-dividend European price bounds, uses bisection to find volatility, and reprices each quote. It also accepts a European put price through the same function.

| Strike | Synthetic call premium | Recovered annual IV |
| ---: | ---: | ---: |
| $80 | $22.76 | 30.04% |
| $90 | $13.91 | 24.00% |
| $100 | $6.63 | 20.01% |
| $110 | $3.53 | 23.00% |
| $120 | $2.70 | 28.98% |

All five repricing residuals have absolute value below `1e-8` currency units. The recovered values vary slightly from the construction inputs because the premiums were rounded to cents. The [illustrative smile](assets/illustrative_volatility_smile.svg) is **not market evidence**: these option prices were produced using the same formula that the solver inverts. It demonstrates solver mechanics and input sensitivity, not an empirical volatility pattern.

## Limits and next improvements

- European exercise and no dividends are deliberate scope choices. Many listed contracts have different exercise and dividend features; applying these exact formulas to them without adjustment can distort a market comparison.
- Constant volatility, constant rate, and the model's terminal-price distribution are assumptions. Agreement between analytical and simulated prices cannot verify these assumptions against real data.
- The finite-difference tolerances and seeded Monte Carlo outcomes were checked on illustrative cases. Deeply out-of-the-money or nearly expired options may require more careful numerical treatment; small Vega can make implied volatility sensitive to quote rounding.
- No real option-chain timestamps, bid/ask quotes, liquidity filters, or interest-rate curve are used. The synthetic smile should not be described as a measured market anomaly.
- The Monte Carlo intervals use a large-sample normal approximation and one sequence of nested checkpoints. More independent seeds, variance reduction, and genuine European-style market quotes with documented data provenance would strengthen a later study.

The finding is methodological: **the five components work together and the cross-checks agree within their stated numerical tolerances**. This project does not claim a profitable trading signal or a verified market smile.
