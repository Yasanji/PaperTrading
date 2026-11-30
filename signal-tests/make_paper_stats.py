"""The statistics in Sections 4 to 8 of the paper.

Run after run_tests.py, from the same folder:
    python make_paper_stats.py
"""

import os
import sys

# so the sigtests package is found when this is run from the data folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

from sigtests import inference as inf
from sigtests import preregistration as rules
from sigtests.sources import FrenchFactors
from sigtests.transforms import TRADING_DAYS
from sigtests.workspace import Workspace

ws = Workspace(".")

# The ten development series compared in the paper: (results file, series name)
SIGNALS = {
    "Futures trend": ("trend_dev_results.pkl", "xs"),
    "Low volatility": ("lowvol_results.pkl", "vs"),
    "Momentum": ("mom_results.pkl", "vs"),
    "Industry momentum": ("indmom_results.pkl", "vs"),
    "Reversal": ("rev_results.pkl", "vs"),
    "Pairs": ("pairs_dev_results.pkl", "xs"),
    "Short interest": ("si_results.pkl", "vs"),
    "Value proxy (futures)": ("value_fut_results.pkl", "xs"),
    "Value proxy (equities)": ("value_eq_results.pkl", "vs"),
    "Carry (currencies, bonds)": ("carry_results.pkl", "comb"),
}


def series(file, key, period):
    return ws.load(file)[key][period.start : period.end].dropna()


def development_returns():
    out = {}
    for name, (file, key) in SIGNALS.items():
        period = rules.VALUE_DEVELOPMENT if name == "Value proxy (equities)" else rules.DEVELOPMENT
        out[name] = series(file, key, period)
    return out


def section_6_luck(returns):
    """Deflated Sharpe ratios and bootstrap intervals."""
    deflate = inf.DeflatedSharpe(returns.values())
    bootstrap = inf.BlockBootstrap(np.random.default_rng(1))
    rows = {}
    for name, r in returns.items():
        low, high = bootstrap.sharpe_interval(r.values)
        rows[name] = dict(
            sharpe=r.mean() / r.std() * np.sqrt(TRADING_DAYS),
            ci_lo=low,
            ci_hi=high,
            dsr_10=deflate.dsr(r.values, 10),
            dsr_11=deflate.dsr(r.values, 11),
            dsr_26=deflate.dsr(r.values, 26),
        )
    benchmarks = tuple(deflate.benchmark(n) * np.sqrt(TRADING_DAYS) for n in (10, 11, 26))
    print("Section 6: luck benchmark (annualised) N=10 %.2f, N=11 %.2f, N=26 %.2f" % benchmarks)
    print(pd.DataFrame(rows).T.sort_values("sharpe", ascending=False).round(2).to_string())


def section_6_power():
    table = {f"{y} years": {s: inf.power(s, y) for s in (0.3, 0.5, 0.8, 1.0)} for y in (5, 8, 10)}
    print("\nSection 6.2: power of a t > 1.96 test")
    print(pd.DataFrame(table).T.round(2).to_string())


def section_4_newey_west(returns):
    print("\nSection 4: plain vs Newey-West t")
    for name in ("Futures trend", "Low volatility", "Momentum"):
        r = returns[name]
        plain = r.mean() / r.std() * np.sqrt(len(r))
        print(f"  {name:15s} {plain:.2f}  {inf.newey_west_t(r.values):.2f}")


def section_6_data_snooping(returns):
    """Reality Check and SPA on the nine long-short signals (the equity value proxy has a shorter sample)."""
    X = pd.DataFrame({k: v for k, v in returns.items() if k != "Value proxy (equities)"})
    X = X.fillna(0.0).values
    test = inf.RealityCheckSPA()
    runs = np.array([test.p_values(X, seed) for seed in (1, 2, 3, 4, 5)])
    print(
        f"\nSection 6.3: Reality Check p {runs[:, 0].min():.3f}-{runs[:, 0].max():.3f}, "
        f"SPA p {runs[:, 1].min():.3f}-{runs[:, 1].max():.3f} across five runs of 10,000"
    )


def section_5_factors(returns):
    factors = FrenchFactors().europe_six()
    print("\nSection 5.4: alpha % a year (Newey-West t) after six European factors")
    for name in (
        "Low volatility",
        "Momentum",
        "Industry momentum",
        "Short interest",
        "Value proxy (equities)",
        "Reversal",
        "Pairs",
    ):
        alpha, t = inf.factor_alpha(returns[name], factors)
        print(f"  {name:24s} {alpha:5.1f}  (t {t:.1f})")


def section_7_stress():
    """Returns in historical sell-offs, joining the crisis-years and development runs."""
    joined = {
        "Trend": ("pre_trend.pkl", "trend_dev_results.pkl", "xs"),
        "Low volatility": ("pre_lowvol.pkl", "lowvol_results.pkl", "vs"),
        "Momentum": ("pre_mom.pkl", "mom_results.pkl", "vs"),
    }
    full = {
        name: pd.concat([ws.load(crisis)[key]["2008":"2012"], ws.load(dev)[key]["2013":"2022"]])
        for name, (crisis, dev, key) in joined.items()
    }
    episodes = [
        ("Lehman", "2008-09-01", "2008-11-30"),
        ("Momentum crash", "2009-03-01", "2009-05-31"),
        ("Euro crisis", "2011-07-01", "2011-09-30"),
        ("Swiss franc", "2015-01-12", "2015-01-23"),
        ("Covid", "2020-02-19", "2020-03-23"),
        ("Rate shock", "2022-01-01", "2022-10-31"),
    ]
    print("\nSection 7.1: return % in each episode")
    print(
        pd.DataFrame({k: inf.episode_returns(s, episodes) for k, s in full.items()})
        .round(1)
        .to_string()
    )

    print("\nSection 7.2: development Sharpe under each change")
    for name, prefix, key in (
        ("Trend", "trend", "xs"),
        ("Low volatility", "lowvol", "vs"),
        ("Momentum", "mom", "vs"),
    ):
        out = []
        for change in ("cost2", "cost3", "lag", "borrow3"):
            try:
                s = ws.load(f"sens_{prefix}_{change}.pkl")[key]["2013":"2022"].dropna()
            except FileNotFoundError:
                continue  # trend has no borrow change
            out.append(f"{change} {s.mean() / s.std() * np.sqrt(TRADING_DAYS):.2f}")
        print(f"  {name:15s} " + " | ".join(out))


if __name__ == "__main__":
    returns = development_returns()
    section_6_luck(returns)
    section_6_power()
    section_4_newey_west(returns)
    section_6_data_snooping(returns)
    section_5_factors(returns)
    section_7_stress()
