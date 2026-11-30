"""Cleaning and transformation steps shared by the data classes.

Each function does one job and returns a new object, so they can be
tested on their own and combined in the data classes.
"""

import numpy as np
import pandas as pd

TRADING_DAYS = 252


def align_to(series, days):
    """Put a series on a calendar of trading days, carrying the last value forward.

    The union with the series' own dates matters: an FX rate dated on a day
    the stock market was shut is still carried into the next trading day.
    """
    return series.reindex(days.union(series.index)).ffill().reindex(days)


def fx_to_euro(fx_rates, currencies, days):
    """One column per stock: how many euros one unit of its currency buys."""
    columns = {}
    for name, currency in currencies.items():
        if currency == "EUR":
            columns[name] = pd.Series(1.0, index=days)
        else:
            columns[name] = align_to(fx_rates[currency], days)
    return pd.DataFrame(columns)


def euro_returns(local_prices, fx_level, cap=0.5):
    """Daily returns in euros, from local prices and the FX rate.

    A euro investor in a UK stock earns the stock's return and the pound's
    move against the euro: (1 + r_stock) x (1 + r_fx) - 1. Daily moves
    beyond +/-50% are treated as data errors and capped.
    """
    local = local_prices.ffill().pct_change(fill_method=None)
    fx = fx_level.pct_change(fill_method=None).fillna(0)
    return ((1 + local) * (1 + fx) - 1).clip(-cap, cap)


def total_return_index(returns, available):
    """Cumulative growth of 1 euro, blank where the stock has no price yet."""
    return (1 + returns.fillna(0)).cumprod().where(available)


def median_traded_value(close, volume, unit_scale, fx_level, window=63, min_periods=40):
    """Median daily traded value in euros over a rolling window.

    unit_scale converts prices quoted in pence (GBp) to pounds.

    Note: unit_scale is applied by position (.values), as in the original
    run. That is only right if the price columns are in the same order as
    the stock list; check_reproduction.py reports whether they are.
    """
    traded = close.ffill() * volume * unit_scale.values * fx_level
    return traded.rolling(window, min_periods=min_periods).median()


def rolling_beta(returns, market, window=252, min_periods=200):
    """Each stock's beta to the market over the past year: cov(stock, market) / var(market)."""
    cov = returns.rolling(window, min_periods=min_periods).cov(market)
    var = market.rolling(window, min_periods=min_periods).var()
    return cov.div(var, axis=0)


def annualised_vol(returns, window):
    """Rolling standard deviation of daily returns, in annual terms."""
    return returns.rolling(window).std() * np.sqrt(TRADING_DAYS)
