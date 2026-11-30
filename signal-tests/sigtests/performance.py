"""Performance statistics, the same for every test."""

import numpy as np
import pandas as pd

from .transforms import TRADING_DAYS


def max_drawdown(returns):
    """Largest fall from a previous peak, as a fraction (negative)."""
    growth = (1 + returns).cumprod()
    return (growth / growth.cummax() - 1).min()


def summary(returns, gross=None, turnover=None):
    """Annual return, volatility, Sharpe ratio, t-statistic and drawdown, in %.

    The t-statistic tests whether the mean daily return is above zero:
    mean / std x sqrt(number of days). With gross returns and turnover it
    also gives the turnover per year and the break-even cost per trade.
    """
    mean, std, n = returns.mean(), returns.std(), len(returns)
    out = dict(
        ret_pct=mean * TRADING_DAYS * 100,
        vol_pct=std * np.sqrt(TRADING_DAYS) * 100,
        sharpe=mean / std * np.sqrt(TRADING_DAYS),
        t=mean / std * np.sqrt(n),
        max_dd_pct=max_drawdown(returns) * 100,
    )
    if gross is not None and turnover is not None:
        years = n / TRADING_DAYS
        out["worst_month_pct"] = returns.resample("ME").sum().min() * 100
        out["turnover_x_yr"] = turnover.sum() / years
        out["breakeven_bps"] = gross.sum() / turnover.sum() * 1e4 if turnover.sum() > 0 else np.nan
    return out


def table(series_by_label, periods):
    """One row per (series, period): {label: returns or (returns, gross, turnover)}."""
    rows = {}
    for label, series in series_by_label.items():
        returns, gross, turnover = series if isinstance(series, tuple) else (series, None, None)
        for period in periods:
            sl = slice(period.start, period.end)
            g = gross[sl] if gross is not None else None
            t = turnover[sl] if turnover is not None else None
            rows[f"{label} | {period.name}"] = summary(returns[sl], g, t)
    return pd.DataFrame(rows).T
