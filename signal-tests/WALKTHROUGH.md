# Walkthrough

A guided tour of the code, in the order it is best read. Each section says what the module does, the one idea to take from it, and a small exercise. Allow about two hours for the whole tour.

## The shape of the problem

Every test in the paper does the same five things:

1. get prices and other data
2. clean them and turn them into returns
3. decide on positions each week (the signal)
4. turn positions into daily returns after costs (the backtest)
5. summarise the returns and compare them with the pass mark

The original scripts did all five in each file, so the same 40 lines appeared in a dozen places. The package gives each step its own module, and a test becomes a few lines that plug the pieces together.

## 1. `transforms.py`: small functions that do one thing

Start here, because everything else is built from these. Each function takes data in and returns new data, with no hidden state.

The idea to take away: **euro returns combine two moves.** A euro investor in a UK stock earns the stock's move and the pound's move: `(1 + r_stock) x (1 + r_fx) - 1`. See `euro_returns`.

Also worth understanding: `align_to`. Currency rates trade on days when a stock market is shut, so the code takes the union of both calendars before carrying values forward. Without the union, a rate set on a market holiday would be lost.

Exercise: in a Python session, build a two-day price and FX table and check `euro_returns` by hand (the first test in `tests/test_core.py` does exactly this).

## 2. `data.py`: classes that hold prepared data

`EquityUniverse` takes the raw download and, in its `__init__`, builds everything the equity signals need: euro returns, a total-return index, traded value, the market return and each stock's beta. It is a class rather than a set of loose variables so that one object can be passed to any signal.

`FuturesMarkets`, `InterestRates` and `ShortInterest` do the same for their data. `ShortInterest.on(date)` is the most interesting method: it only counts a short position from the day it became public. That is what "point in time" means in the paper.

Exercise: open `Workspace` in `workspace.py` and find `cached_property`. Work out why the equity data is only loaded the first time `ws.equities` is used.

## 3. `signals.py`: one class per strategy

All signals share one method: `weights(i, date)`, which returns the positions wanted at the close of day `i`. Because they share it, the backtest can run any signal without knowing what it is. This is the main use of a base class (`Signal`) here.

`IndustryNeutralSignal` holds the ranking logic used by four signals: rank stocks within each industry, buy one end, short the other. A new equity signal only needs a `score` method. Compare `Momentum` and `ShortTermReversal`: the only differences are the score and the `buy_high_scores` flag.

Exercise: add a signal that buys stocks with the highest past-month return within each industry. It should take about ten lines: subclass `IndustryNeutralSignal`, set `name`, write `score`.

## 4. `backtest.py`: timing and costs

This is where look-ahead bias would creep in, so read it slowly.

- `weekly_targets` asks the signal for weights each Friday and records them against the trading day `lag` days later.
- In the return calculation, `weights.shift(1) * returns` means the position held at the close of yesterday earns today's return. Together with the lag, a decision on Friday earns its first return on Tuesday.
- `scale_weekly` sets the volatility scale from the previous six months and applies it from the next day.

The equity backtest adds a market hedge (so the book has zero beta) and a borrowing fee on the short side.

Exercise: run `python -m pytest tests -k execution`. Then change `weights.shift(1)` to `weights` in `FuturesBacktest.from_targets` and run it again. The test fails, because the backtest now earns the return on the day of the trade. Change it back.

## 5. `performance.py` and `preregistration.py`: results and rules

`summary` gives the statistics in every table. The t-statistic is `mean / std x sqrt(days)`: with daily data, a Sharpe ratio of 0.8 over ten years gives a t-statistic of about 2.5.

`preregistration.py` holds the periods and pass marks. They are kept apart from the code that runs the tests so that anyone can check the rules without reading the rest.

## 6. `experiments.py` and `run_tests.py`: putting it together

`run_tests.py` reads almost like the pre-registration: for each test, a signal, a window and a set of periods. The sensitivity runs are the same tests with one setting changed, which is why the ten copied scripts in `original/sensitivity/` became one function.

## 7. `inference.py`: is it luck?

Read this alongside Section 6 of the paper.

- `DeflatedSharpe`: the more strategies tried, the higher the best Sharpe ratio will be by chance. `benchmark(N)` is the Sharpe ratio the best of N unskilled strategies would show.
- `BlockBootstrap`: resamples whole months so that autocorrelation within a month is kept.
- `RealityCheckSPA`: asks whether the best strategy is still significant once we admit we picked it from a list.
- `power`: the chance a test of this length detects a real premium. With a true Sharpe ratio of 0.5, ten years of data find it about a third of the time.

Exercise: compute `power(0.8, 10)` and `power(0.8, 5)`, and explain in one sentence why the hold-out period could not confirm trend on its own.

## Questions to be ready for

- Why is the decision made at Friday's close but the trade at Monday's close?
- How does the code avoid using a short position before it was published?
- Why scale every signal to the same volatility before comparing them?
- What does the deflated Sharpe ratio add to a plain t-statistic?
- Where would you add a new asset class, and which classes would you change?
