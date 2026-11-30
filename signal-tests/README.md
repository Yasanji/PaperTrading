# Signal tests

Code for the working paper *Testing Trading Signals Under Pre-Registered Rules: A Framework and Evidence from Eleven Strategies* ([SSRN](https://papers.ssrn.com/abstract=7553278)). Eleven signals in European equities and global futures were each tested under rules fixed before they were run: first on a development decade (2013 to 2022), then on unseen crisis years (2008 to 2012) for those that qualified, and once on a hold-out period (2023 to 2026). The rules and results are in `PREREGISTRATION.md`, and the paper is in `paper/`.

## Layout

```
sigtests/                 the package
    sources.py            downloading raw data (Yahoo, US Treasury, OECD, Ken French, ISIN lookup)
    transforms.py         cleaning and transformation steps (FX to euros, returns, liquidity, beta)
    data.py               prepared data: EquityUniverse, FuturesMarkets, InterestRates, ShortInterest
    signals.py            one class per signal, all with the same weights(i, date) method
    backtest.py           weekly decisions, next-day trades, costs, beta hedge, volatility scaling
    performance.py        return, volatility, Sharpe ratio, t-statistic, drawdown
    preregistration.py    the periods and pass marks fixed on 1 October 2026
    experiments.py        one function per kind of test: prints the table and the verdict
    inference.py          deflated Sharpe ratio, bootstrap, Reality Check and SPA, factor alphas
    volmanaged.py         test 11, the volatility-managed index
    pairs.py              test 4, running the frozen pairs model
    workspace.py          where the data files are, loaded once
download_data.py          step 1: download and save the raw data
run_tests.py              step 2: run the tests
make_paper_stats.py       step 3: the statistics in Sections 4 to 8
check_reproduction.py     compares the results with the original run
tests/                    small checks, including that nothing looks ahead
original/                 the scripts as they were run in October 2026, unchanged
WALKTHROUGH.md            a guided tour of the code
```

## Running it

```
pip install -r requirements.txt
python download_data.py
python run_tests.py all
python make_paper_stats.py
python -m pytest tests
```

Run the three scripts from the folder that holds the data. `run_tests.py` can also run one stage at a time: `development`, `crisis`, `holdout`, `sensitivity` or `etf`.

## How the rewrite was checked

The scripts in `original/` are the record of what was run for the paper and have not been edited. The package in `sigtests/` is a rewrite of them into classes. To check that nothing changed, both versions were run on the same synthetic data set, built in the layout of the real data, and every saved return series compared: they are identical to the last decimal place, as are the paper's statistics (the pairs test, which needs the Part 2 data files, was not part of that check). `check_reproduction.py` makes the same comparison against the outputs of the original run, where those are available.

## Data and its limits

Prices come from Yahoo Finance, using today's index constituents, so survivorship bias is present and grows further back in time. The continuous futures series are not adjusted for contract rolls; the exchange-traded fund check indicates that this understated trend's results. The ICE BofA high-yield spread needed for credit carry is available free only from October 2023, so that part of the carry test could not be run.
