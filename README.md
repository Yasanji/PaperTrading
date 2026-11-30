# PaperTrading

Systematic research in European equities and global futures, and a paper trading book that runs the strategies that pass. Every strategy here is tested under rules written down before the test is run, with separate development and hold-out periods, net of costs and point in time.

The code was written with AI coding assistants under my direction. The research questions, test design, pre-registered rules and interpretation of the results are my own.

## Research

| Folder | What it covers | Write-up |
| --- | --- | --- |
| `pairs/` | Part 1: screening EURO STOXX 50 pairs on correlation and cointegration, half-life and Hurst checks, and a point-in-time, net-of-cost backtest | Medium: *From Pairs Trading to a Portfolio in Python*, Part 1 |
| `pairs/part2/` | Part 2: testing the pairs book on the STOXX 600 with rules fixed before the run | Medium, Part 2 |
| `pairs/part3/` | Part 3: adding residual mean reversion, small-cap pairs and a managed-futures sleeve | Medium, Part 3 |
| `pairs/part4/` | A pre-registered test of eleven signals in European equities and 15 futures markets, with development, crisis and hold-out periods | SSRN: *Testing Trading Signals Under Pre-Registered Rules: A Framework and Evidence from Eleven Strategies* |
| `pairs/part5/` | Speculator positioning from the CFTC Commitments of Traders reports, used only from its publication date | Working |
| `pairs/paper2/` | Local index-rebalancing signals in UK and German equities | SSRN: *Do Local Rebalancing Signals Predict European Equity Returns? Evidence from the UK and Germany* |
| `vol/` | An equity volatility surface built from listed option quotes, with pricing, greeks and risk views | SSRN: two working papers on public-data volatility surfaces |

## Paper book

| Folder | What it covers |
| --- | --- |
| `book/` | The paper book: design, pre-registration and amendments, target positions, execution, reconciliation and a kill switch. See `book/DESIGN.md` and `book/RUNNING.md` |
| `pods/` | Strategy pods (trend, index events, pre-dividend and others), each with its own pre-registration |
| `ibkr/` | A small client for an Interactive Brokers **paper** account, with drawdown and exposure monitoring |
| `delta1/` | A point-in-time store for dividends, implied dividends and index reviews |
| `carry/` | Currency and equity carry sleeves |
| `rebal/` | Sleeve C, a month-end rebalancing strategy, with its pre-registration and amendments |

The book trades a paper account only. Order calls still send instructions to that account, so check the account, side, quantity and price before sending anything.

## Running the code

Each folder has its own README with the run order. Data is fetched at runtime (mainly yfinance and public sources), so nothing proprietary is stored here, and results depend on the data available on the day you run it.

```
pip install -r pairs/requirements.txt
python pairs/pairs_trading.py
```

## Writing

- Medium: https://medium.com/@yasanji
- SSRN working papers: see the author page for Yasanji Ratnaike

## Licence

MIT. See `LICENSE`.
