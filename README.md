# Systematic trading research

Systematic research in European equities, global futures and equity options. Every strategy here is tested under rules written down before the test is run, with separate development and hold-out periods, net of costs and point in time.

The code was written with AI coding assistants under my direction. The research questions, test design, pre-registered rules and interpretation of the results are my own.

## Papers

| Paper | Code | PDF |
| --- | --- | --- |
| *Testing Trading Signals Under Pre-Registered Rules: A Framework and Evidence from Eleven Strategies* ([SSRN](https://papers.ssrn.com/abstract=7553278), 2026) | [`signal-tests/`](signal-tests/) | [PDF](signal-tests/paper/Ratnaike_Testing_Trading_Signals.pdf) |
| *Do Local Rebalancing Signals Predict European Equity Returns? Evidence from the UK and Germany* ([SSRN](https://papers.ssrn.com/abstract=7566720), 2026) | [`index-rebalancing/`](index-rebalancing/) | [PDF](index-rebalancing/Ratnaike_Rebalancing_UK_Germany_SSRN.pdf) |
| *Do Local Rebalancing Signals Predict Equity Returns? Evidence from Canada and Australia* (working paper, 2026) | [`index-rebalancing/`](index-rebalancing/) | [PDF](index-rebalancing/ssrn2/Ratnaike_Rebalancing_Canada_Australia_SSRN.pdf) |
| *Rebuilding an Equity Volatility Surface from Public Data: Reliability and the Variance Risk Premium* ([SSRN](https://papers.ssrn.com/abstract=7664478), 2026) | [`vol/`](vol/) | [SSRN](https://papers.ssrn.com/abstract=7664478) |
| *The Shape of a Public-Data Volatility Surface: Term-Structure Carry, and the Limits of Measuring Skew* ([SSRN](https://papers.ssrn.com/abstract=7670046), 2026) | [`vol/`](vol/) | [SSRN](https://papers.ssrn.com/abstract=7670046) |

The framework behind the first paper is also available as a small Python package: [signal-testing-framework](https://github.com/Yasanji/signal-testing-framework).

## All research folders

| Folder | What it covers | Write-up |
| --- | --- | --- |
| `signal-tests/` | A pre-registered test of eleven signals in European equities and 15 futures markets, with development, crisis and hold-out periods; written as a Python package (data, signal, backtest and inference classes) with a walkthrough | SSRN: *Testing Trading Signals Under Pre-Registered Rules: A Framework and Evidence from Eleven Strategies* |
| `index-rebalancing/` | Whether rebalancing pressure on local signals moves equity-minus-bond returns, tested in the US, the UK, Germany, Canada and Australia | SSRN: *Do Local Rebalancing Signals Predict Equity Returns? Evidence from Canada and Australia* |
| `vol/` | An equity volatility surface built from listed option quotes, with pricing, greeks and risk views | SSRN: two working papers (see above) |
| `relative-value/` | Pairs trading in European equities, from screening EURO STOXX 50 pairs to a pre-registered STOXX 600 pairs book with added sleeves | Medium: *From Pairs Trading to a Portfolio in Python*, Parts 1 to 3 |
| `cftc-positioning/` | Speculator positioning from the CFTC Commitments of Traders reports, used only from its publication date | Working |
| `option-strategies/` | A pre-registered weekly short iron butterfly on gold, priced from the Cboe gold volatility index | Working |
| `delta1/` | A point-in-time store for dividends, implied dividends and index reviews, used by `vol/` | |

## Running the code

Each folder has its own README with the run order. Data is fetched at runtime (mainly yfinance and public sources), so nothing proprietary is stored here, and results depend on the data available on the day you run it.

```
pip install -r relative-value/part1/requirements.txt
python relative-value/part1/pairs_trading.py
```

## Writing

- Medium: https://medium.com/@yasanji
- SSRN: the four working papers are listed under Papers above

## Licence

MIT. See `LICENSE`.
