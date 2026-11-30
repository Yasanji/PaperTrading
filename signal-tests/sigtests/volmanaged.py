"""Test 11: the volatility-managed equity index of Moreira and Muir (2017).

Hold the index at a weight that is high when last month was calm and low
when it was turbulent: weight = long-run variance / last month's variance,
capped at 2. Rebalanced at each month end, effective from the next close.
The test is whether this earns alpha over simply holding the index.
"""

import numpy as np
import pandas as pd

from .transforms import TRADING_DAYS

THREE_YEARS = 756


class VolatilityManagedIndex:
    def __init__(self, cap=2.0, cost_per_trade=2e-4):
        self.cap = cap
        self.cost_per_trade = cost_per_trade

    def weights(self, returns):
        days = returns.index
        month_ends = pd.DatetimeIndex(
            returns.groupby([days.year, days.month]).apply(lambda s: s.index[-1]).values
        )
        w = pd.Series(np.nan, index=days)
        for d in month_ends:
            i = days.get_loc(d)
            if i < THREE_YEARS or i + 1 >= len(days):
                continue
            month = returns[(days.year == d.year) & (days.month == d.month)]
            last_month_var = (month**2).mean() * TRADING_DAYS
            long_run_var = returns.iloc[i - THREE_YEARS + 1 : i + 1].var() * TRADING_DAYS
            if last_month_var > 0:
                w.iloc[i + 1] = min(long_run_var / last_month_var, self.cap)
        return w.ffill()

    def run(self, returns):
        """Returns (managed returns after costs, index returns, weights)."""
        w = self.weights(returns)
        managed = (w.shift(1) * returns - w.diff().abs() * self.cost_per_trade).dropna()
        return managed, returns.reindex(managed.index), w


def alpha_over_index(managed, index, weights):
    """Regress managed on index returns: annual alpha in %, its t-statistic, beta and Sharpe ratios."""
    X = np.column_stack([np.ones(len(index)), index.values])
    coef = np.linalg.lstsq(X, managed.values, rcond=None)[0]
    e = managed.values - X @ coef
    se = np.sqrt(e.var(ddof=2) / len(e) * np.linalg.inv(X.T @ X / len(e))[0, 0])
    return dict(
        alpha_pct=coef[0] * TRADING_DAYS * 100,
        t=coef[0] / se,
        beta=coef[1],
        sharpe_managed=managed.mean() / managed.std() * np.sqrt(TRADING_DAYS),
        sharpe_index=index.mean() / index.std() * np.sqrt(TRADING_DAYS),
        avg_weight=weights.mean(),
    )
