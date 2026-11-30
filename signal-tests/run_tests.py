"""Run the pre-registered signal tests.

    python run_tests.py development   # the eleven tests on 2013-2022
    python run_tests.py crisis        # 2008-2012, for the signals that qualified
    python run_tests.py holdout       # the single hold-out run, 2023 onwards
    python run_tests.py sensitivity   # higher costs, a one-day delay, higher borrow
    python run_tests.py etf           # trend rerun on ETFs (downloads prices)
    python run_tests.py all

Run from the folder that holds the data (see sigtests/workspace.py).
Results are saved in results/, one file per test.
"""

import os
import sys

# so the sigtests package is found when this is run from the data folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pickle

import pandas as pd

from sigtests import experiments as ex
from sigtests import preregistration as rules
from sigtests import signals as sg
from sigtests.backtest import FuturesBacktest
from sigtests.data import FuturesMarkets
from sigtests.workspace import Workspace

ws = Workspace(".")
DEV = (rules.DEVELOPMENT, rules.DEV_HALVES)
CRISIS = (rules.CRISIS, rules.CRISIS_PARTS)


def development():
    eq, fut = ws.equities, ws.futures
    stock_tests = [
        ("mom_results.pkl", sg.Momentum(eq)),
        ("rev_results.pkl", sg.ShortTermReversal(eq)),
        ("lowvol_results.pkl", sg.LowVolatility(eq)),
        ("indmom_results.pkl", sg.IndustryMomentum(eq)),
    ]
    for file, signal in stock_tests:
        ws.save(file, ex.equity_test(eq, signal, ex.EQUITY_DEV_WINDOW, *DEV))

    # short interest: a higher borrow fee, as heavily shorted stocks cost more to borrow
    si_costs = ex.with_costs(ex.EQUITY_COSTS, borrow=0.02)
    signal = sg.ShortInterestSignal(eq, ws.short_interest)
    ws.save(
        "si_results.pkl", ex.equity_test(eq, signal, ex.EQUITY_DEV_WINDOW, *DEV, costs=si_costs)
    )

    value = sg.EquityValue(eq)
    ws.save(
        "value_eq_results.pkl",
        ex.equity_test(
            eq, value, ex.EQUITY_VALUE_WINDOW, rules.VALUE_DEVELOPMENT, rules.VALUE_HALVES
        ),
    )

    ws.save(
        "trend_dev_results.pkl", ex.futures_test(fut, sg.Trend(fut), ex.FUTURES_DEV_WINDOW, *DEV)
    )
    ws.save(
        "value_fut_results.pkl",
        ex.futures_test(fut, sg.FuturesValue(fut), ex.FUTURES_DEV_WINDOW, *DEV),
    )

    ext = ws.futures_long
    ws.save(
        "carry_results.pkl",
        ex.carry_test(ext, sg.CurrencyCarry(ext, ws.rates), sg.BondCarry(ext, ws.rates)),
    )

    # the pairs model needs the Part 2 data files in this folder
    if os.path.exists("data600_long.pkl") and os.path.exists("data.pkl"):
        from sigtests.pairs import pairs_test

        ws.save("pairs_dev_results.pkl", pairs_test())
    else:
        print("\nPairs: skipped (data600_long.pkl and data.pkl not found)")
    volatility_managed()


def volatility_managed():
    from sigtests.sources import YahooPrices
    from sigtests.volmanaged import VolatilityManagedIndex, alpha_over_index

    prices = (
        YahooPrices("2004-01-01").named({"EURO STOXX 50": "^STOXX50E", "S&P 500": "^GSPC"}).ffill()
    )
    rows, keep = {}, {}
    for label in ("EURO STOXX 50", "S&P 500"):
        returns = prices[label].pct_change().dropna()
        managed, index, weights = VolatilityManagedIndex().run(returns)
        for p in (rules.DEVELOPMENT, *rules.DEV_HALVES, rules.CRISIS):
            sl = slice(p.start, p.end)
            rows[f"{label} | {p.name}"] = alpha_over_index(managed[sl], index[sl], weights[sl])
        keep[label] = (managed, index, weights)
    T = pd.DataFrame(rows).T
    print("\nVolatility-managed index")
    print(T.round(2).to_string())
    e = {
        p.name: rows[f"EURO STOXX 50 | {p.name}"]
        for p in (rules.DEVELOPMENT, *rules.DEV_HALVES, rules.CRISIS)
    }
    ok = (
        e["2013-2022"]["alpha_pct"] > 0
        and e["2013-2022"]["t"] > rules.MIN_T_STAT
        and e["2013-2017"]["alpha_pct"] > 0
        and e["2018-2022"]["alpha_pct"] > 0
        and e["2008-2012"]["alpha_pct"] > 0
    )
    print("PRE-REGISTERED PASS MARK (EURO STOXX 50):", "PASS" if ok else "FAIL")
    ws.save("volmanaged_results.pkl", dict(T=T, keep=keep))


def crisis():
    eq, fut = ws.equities_long, ws.futures_long
    ws.save(
        "pre_trend.pkl",
        ex.futures_test(fut, sg.Trend(fut), ex.FUTURES_CRISIS_WINDOW, *CRISIS, crisis=True),
    )
    ws.save(
        "pre_lowvol.pkl",
        ex.equity_test(eq, sg.LowVolatility(eq), ex.EQUITY_CRISIS_WINDOW, *CRISIS, crisis=True),
    )
    ws.save(
        "pre_mom.pkl",
        ex.equity_test(eq, sg.Momentum(eq), ex.EQUITY_CRISIS_WINDOW, *CRISIS, crisis=True),
    )


def holdout():
    fut = ws.futures_long
    pairs_net = None
    if os.path.exists("results_600.pkl"):  # the Part 2 pairs book, for the comparison line
        with open("results_600.pkl", "rb") as f:
            pairs_net = pickle.load(f)[10]["pa"].pair_net
    ws.save("holdout_results.pkl", ex.holdout(fut, sg.Trend(fut), pairs_net))


def sensitivity():
    eq, fut = ws.equities, ws.futures
    stock_changes = {
        "cost2": dict(costs=ex.with_costs(ex.EQUITY_COSTS, per_trade=6e-4)),
        "cost3": dict(costs=ex.with_costs(ex.EQUITY_COSTS, per_trade=9e-4)),
        "borrow3": dict(costs=ex.with_costs(ex.EQUITY_COSTS, borrow=0.03)),
        "lag": dict(lag=2),
    }
    for key, signal_class in (("lowvol", sg.LowVolatility), ("mom", sg.Momentum)):
        for change, kwargs in stock_changes.items():
            print(f"\n--- {key}: {change}")
            result = ex.equity_test(eq, signal_class(eq), ex.EQUITY_DEV_WINDOW, *DEV, **kwargs)
            ws.save(f"sens_{key}_{change}.pkl", result)

    futures_changes = {
        "cost2": dict(costs=ex.with_costs(ex.FUTURES_COSTS, per_trade=2e-4)),
        "cost3": dict(costs=ex.with_costs(ex.FUTURES_COSTS, per_trade=3e-4)),
        "lag": dict(lag=2),
    }
    for change, kwargs in futures_changes.items():
        print(f"\n--- trend: {change}")
        ws.save(
            f"sens_trend_{change}.pkl",
            ex.futures_test(fut, sg.Trend(fut), ex.FUTURES_DEV_WINDOW, *DEV, **kwargs),
        )


def etf():
    """Trend rules unchanged, on ETFs tracking the same markets (no futures roll jumps)."""
    from sigtests.sources import ETF_TICKERS, YahooPrices

    prices = YahooPrices("2004-01-01").named(ETF_TICKERS)
    markets = FuturesMarkets(prices, forward_fill=False)
    signal = sg.Trend(markets, divide_by_available=True)
    result = FuturesBacktest(markets).run(signal, "2005-06-01")
    ws.save("trend_etf.pkl", dict(xs=result.scaled))
    print("ETF trend saved; compare with the futures version in the paper's Section 8.")


STEPS = {
    "development": development,
    "crisis": crisis,
    "holdout": holdout,
    "sensitivity": sensitivity,
    "etf": etf,
}

if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "all"
    for name in STEPS if step == "all" else [step]:
        STEPS[name]()
