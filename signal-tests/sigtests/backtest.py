"""Turning a signal into daily returns.

The timing is the same for every test: the signal is asked for weights at
each Friday close, and the trades happen at the close `lag` trading days
later (one day in the main runs, two in the delay check). Returns are
earned from the day after the trade. Costs are charged on every change in
weights.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .transforms import TRADING_DAYS, annualised_vol


@dataclass
class Costs:
    per_trade: float  # fraction of the amount traded, e.g. 3e-4 = 3 basis points
    borrow: float = 0.0  # annual fee on short stock positions
    hedge_per_trade: float = 0.0  # cost of trading the market hedge


@dataclass
class BacktestResult:
    net: pd.Series  # daily return after costs, before volatility scaling
    gross: pd.Series  # daily return before costs
    turnover: pd.Series  # daily sum of absolute weight changes
    scaled: pd.Series  # the main series: returns scaled to the target volatility
    scaled_gross: pd.Series = None
    scaled_turnover: pd.Series = None
    weights: pd.DataFrame = None
    scale: pd.Series = None


def weekly_targets(signal, days, start, end, lag=1):
    """Ask the signal for weights every Friday between start and end.

    Returns {execution day: weights}.
    """
    targets = {}
    fridays = [
        d for d in days if d.weekday() == 4 and pd.Timestamp(start) <= d <= pd.Timestamp(end)
    ]
    for d in fridays:
        i = days.get_loc(d)
        if i < signal.min_history or i + lag >= len(days):
            continue
        w = signal.weights(i, d)
        if w is not None:
            targets[days[i + lag]] = w
    return targets


def hold_between_trades(targets, days):
    """Daily weights: each target is held until the next one."""
    return pd.DataFrame(targets).T.reindex(days).ffill().fillna(0.0)


def scale_weekly(returns, target_vol=0.05, window=126):
    """Scale a return series to a target volatility.

    Each Friday, the scale is set from the previous six months of returns
    and applied from the following day, so it only uses past data.
    """
    realised = annualised_vol(returns, window)
    scale = pd.Series(np.nan, index=returns.index)
    for d in [d for d in returns.index if d.weekday() == 4]:
        i = returns.index.get_loc(d)
        if i + 1 < len(returns) and np.isfinite(realised.iloc[i]) and realised.iloc[i] > 0:
            scale.iloc[i + 1] = target_vol / realised.iloc[i]
    return (returns * scale.ffill().shift(1)).dropna()


class FuturesBacktest:
    """Futures positions: return = weight x market return, less trading costs."""

    def __init__(self, markets, costs=Costs(per_trade=1e-4), target_vol=0.05):
        self.m = markets
        self.costs = costs
        self.target_vol = target_vol

    def run(self, signal, start, end=None, lag=1):
        last_decision = end or self.m.days[-1]
        targets = weekly_targets(signal, self.m.days, start, last_decision, lag)
        return self.from_targets(targets, end)

    def from_targets(self, targets, end=None):
        weights = hold_between_trades(targets, self.m.days)[min(targets) : end]
        returns = self.m.returns.reindex(weights.index).fillna(0)
        gross = (weights.shift(1) * returns).sum(axis=1)
        turnover = weights.diff().abs().sum(axis=1)
        net = gross - turnover * self.costs.per_trade
        scaled = scale_weekly(net, self.target_vol)
        return BacktestResult(net, gross, turnover, scaled, weights=weights)


class EquityBacktest:
    """Long-short stock positions, hedged to zero beta with the equal-weighted market.

    Costs: trading costs on the stocks and the hedge, plus a borrow fee on
    the short side. The book is scaled to the target volatility using its
    own previous six months, decided on each signal Friday.
    """

    def __init__(
        self,
        universe,
        costs=Costs(per_trade=3e-4, borrow=0.0045, hedge_per_trade=1e-4),
        target_vol=0.05,
        vol_window=126,
    ):
        self.u = universe
        self.costs = costs
        self.target_vol = target_vol
        self.vol_window = vol_window

    def run(self, signal, start, end, lag=1):
        targets = weekly_targets(signal, self.u.days, start, end, lag)
        weights = hold_between_trades(targets, self.u.days)
        weights = weights[weights.index >= min(targets)]

        beta = self.u.beta.reindex(weights.index).fillna(1.0)
        self._weights = weights
        self._hedge = -(weights * beta).sum(axis=1)  # market position that zeroes the beta
        self._stock_returns = self.u.returns.reindex(weights.index).fillna(0.0)
        self._market_returns = self.u.market.reindex(weights.index).fillna(0.0)

        net, gross, turnover = self._pnl(pd.Series(1.0, index=weights.index))
        scale = self._scale(net, targets)
        scaled, scaled_gross, scaled_turnover = self._pnl(scale.fillna(0))
        return BacktestResult(
            net, gross, turnover, scaled, scaled_gross, scaled_turnover, weights, scale
        )

    def _pnl(self, scale):
        w = self._weights.mul(scale, axis=0)
        hedge = self._hedge * scale
        gross = (w.shift(1) * self._stock_returns).sum(axis=1) + hedge.shift(
            1
        ) * self._market_returns
        turnover = w.diff().abs().sum(axis=1)
        short_book = (-w.clip(upper=0)).sum(axis=1).shift(1)
        cost = (
            turnover * self.costs.per_trade
            + hedge.diff().abs() * self.costs.hedge_per_trade
            + short_book * self.costs.borrow / TRADING_DAYS
        )
        return (gross - cost).fillna(0), gross.fillna(0), turnover.fillna(0)

    def _scale(self, unscaled, targets):
        realised = annualised_vol(unscaled, self.vol_window)
        days = self.u.days
        scale = pd.Series(np.nan, index=unscaled.index)
        for e in targets:
            if e not in scale.index:
                continue
            prior = days[days.get_loc(e) - 1]  # the signal Friday (or the day before the trade)
            if (
                prior in realised.index
                and np.isfinite(realised.loc[prior])
                and realised.loc[prior] > 0
            ):
                scale.loc[e] = self.target_vol / realised.loc[prior]
        return scale.ffill()
