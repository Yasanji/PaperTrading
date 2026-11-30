"""The pre-registered experiments: each function runs one kind of test,
prints its table and verdict, and saves the results.

The windows below are the decision dates. Signals start deciding before
the test period so that positions and volatility scaling are in place on
its first day; only the test period counts in the statistics.
"""

import dataclasses

import pandas as pd

from . import preregistration as rules
from .backtest import Costs, EquityBacktest, FuturesBacktest, scale_weekly
from .performance import summary, table

EQUITY_COSTS = Costs(per_trade=3e-4, borrow=0.0045, hedge_per_trade=1e-4)
FUTURES_COSTS = Costs(per_trade=1e-4)

# decision windows: (first Friday, last Friday)
EQUITY_DEV_WINDOW = ("2012-06-01", "2022-12-31")
EQUITY_VALUE_WINDOW = ("2014-06-01", "2022-12-31")  # needs five years of history first
EQUITY_CRISIS_WINDOW = ("2006-06-01", "2012-12-31")
FUTURES_DEV_WINDOW = ("2011-01-01", "2022-12-31")
FUTURES_CRISIS_WINDOW = ("2005-01-01", "2012-12-31")
CARRY_WINDOW = ("2011-06-01", "2022-12-31")
HOLDOUT_FIRST_DECISION = "2021-06-01"

pd.set_option("display.width", 220)


def _verdict(T, label, main, halves, crisis=False):
    m, h1, h2 = (T.loc[f"{label} | {p.name}"] for p in (main, *halves))
    if crisis:
        print(
            "CRISIS-YEARS RULE (positive 2008-2012):",
            "PASS" if rules.survives_crisis_years(m) else "FAIL -> removed",
        )
    else:
        print(
            "PRE-REGISTERED PASS MARK:",
            "PASS" if rules.passes_development(m, h1, h2) else "FAIL",
            "| combination rule:",
            "IN" if rules.joins_combined_book(h1, h2) else "OUT",
        )


def equity_test(universe, signal, window, main, halves, costs=EQUITY_COSTS, lag=1, crisis=False):
    """Run an industry-neutral (or short-interest) stock signal and report it."""
    result = EquityBacktest(universe, costs).run(signal, *window, lag=lag)
    T = table(
        {
            "Vol-scaled (main)": (result.scaled, result.scaled_gross, result.scaled_turnover),
            "Unscaled": (result.net, result.gross, result.turnover),
        },
        (main, *halves),
    )
    print(f"\n{signal.name}")
    print(T.round(2).to_string())
    _verdict(T, "Vol-scaled (main)", main, halves, crisis)
    return dict(T=T, vs=result.scaled, un=result.net, sc=result.scale, Wd=result.weights)


def futures_test(markets, signal, window, main, halves, costs=FUTURES_COSTS, lag=1, crisis=False):
    """Run a futures signal and report it."""
    result = FuturesBacktest(markets, costs).run(signal, window[0], window[1], lag=lag)
    T = table({"Vol-scaled (main)": result.scaled, "As traded": result.net}, (main, *halves))
    print(f"\n{signal.name}")
    print(T.round(2).to_string())
    test = result.gross[main.start : main.end], result.turnover[main.start : main.end]
    years = int(main.end[:4]) - int(main.start[:4]) + 1
    print(
        f"breakeven {test[0].sum() / test[1].sum() * 1e4:.1f}bp per trade | turnover {test[1].sum() / years:.1f}x a year"
    )
    _verdict(T, "Vol-scaled (main)", main, halves, crisis)
    return dict(T=T, xs=result.scaled, x=result.net)


def carry_test(markets, currency_signal, bond_signal):
    """Test 8: currency and bond carry, each scaled to 5% volatility, then combined."""
    backtest = FuturesBacktest(markets, FUTURES_COSTS)
    fx = backtest.run(currency_signal, *CARRY_WINDOW)
    bonds = backtest.run(bond_signal, *CARRY_WINDOW)
    both = pd.concat([fx.scaled, bonds.scaled], axis=1).dropna().mean(axis=1)
    combined = scale_weekly(both)
    T = table(
        {
            "Currencies + bonds (interim)": combined,
            "Currencies only": fx.scaled,
            "Bonds only": bonds.scaled,
        },
        (rules.DEVELOPMENT, *rules.DEV_HALVES),
    )
    print("\nCarry (currencies, bonds)")
    print(T.round(2).to_string())
    _verdict(T, "Currencies + bonds (interim)", rules.DEVELOPMENT, rules.DEV_HALVES)
    return dict(T=T, comb=combined, fx=fx.net, bd=bonds.net)


def holdout(markets, trend_signal, pairs_net=None):
    """The single hold-out run of the combined book (futures trend), from 2023."""
    result = FuturesBacktest(markets, FUTURES_COSTS).run(trend_signal, HOLDOUT_FIRST_DECISION)
    trend = result.scaled[rules.HOLDOUT_START :]
    out = {"Hold-out book: futures trend": _holdout_stats(trend)}
    by_year = {y: ((1 + g).prod() - 1) * 100 for y, g in trend.groupby(trend.index.year)}
    combo = None
    if pairs_net is not None:
        # for comparison only: trend plus the Part 2 pairs sleeve at equal risk
        both = pd.concat([result.scaled, scale_weekly(pairs_net)], axis=1, join="inner").dropna()
        combo = scale_weekly(both.mean(axis=1))
        start = max(trend.index[0], combo.index[0])
        out["Comparison only: trend + pairs, equal risk"] = _holdout_stats(combo[start:])
        out["Comparison only: trend alone, same dates"] = _holdout_stats(trend[start:])
    T = pd.DataFrame(out).T
    print(T.round(2).to_string())
    print("\ntrend by calendar year, %:", {k: round(v, 1) for k, v in by_year.items()})
    print(
        "PASS CRITERION (positive return after costs):",
        "PASS" if rules.passes_holdout(out["Hold-out book: futures trend"]) else "FAIL",
    )
    return dict(T=T, trend=trend, combo=combo, by_year=by_year)


def _holdout_stats(s):
    growth = (1 + s).cumprod()
    monthly = s.resample("ME").apply(lambda z: (1 + z).prod() - 1)
    stats = summary(s)
    stats.update(
        start=str(s.index[0].date()),
        end=str(s.index[-1].date()),
        worst_month_pct=monthly.min() * 100,
        cum_pct=(growth.iloc[-1] - 1) * 100,
    )
    return stats


def with_costs(costs, **changes):
    """A copy of a Costs object with some values changed, for the sensitivity runs."""
    return dataclasses.replace(costs, **changes)
