# Systematic trading research

Systematic research in European equities, global futures and equity options. Every strategy here is tested under rules written down before the test is run, with separate development and hold-out periods, net of costs and point in time.

The code was written with AI coding assistants under my direction. The research questions, test design, pre-registered rules and interpretation of the results are my own.

## Research

| Folder | What it covers | Write-up |
| --- | --- | --- |
| `signal-tests/` | A pre-registered test of eleven signals in European equities and 15 futures markets, with development, crisis and hold-out periods | SSRN: *Testing Trading Signals Under Pre-Registered Rules: A Framework and Evidence from Eleven Strategies* |
| `index-rebalancing/` | Local index-rebalancing signals in UK and German equities | SSRN: *Do Local Rebalancing Signals Predict European Equity Returns? Evidence from the UK and Germany* |
| `vol/` | An equity volatility surface built from listed option quotes, with pricing, greeks and risk views | SSRN: two working papers on public-data volatility surfaces |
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
- SSRN working papers: see the author page for Yasanji Ratnaike

## Licence

MIT. See `LICENSE`.
