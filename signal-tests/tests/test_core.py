"""Small checks on made-up data. Run with:  python -m pytest tests"""

import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sigtests import transforms as T
from sigtests.backtest import FuturesBacktest, scale_weekly, weekly_targets
from sigtests.data import FuturesMarkets
from sigtests.inference import newey_west_t, power
from sigtests.signals import Signal, Trend


def test_euro_returns_combine_stock_and_currency():
    # stock up 10% in pounds while the pound rises 5% against the euro: 1.10 x 1.05 - 1 = 15.5%
    days = pd.bdate_range("2024-01-01", periods=2)
    prices = pd.DataFrame({"A": [100.0, 110.0]}, index=days)
    fx = pd.DataFrame({"A": [1.0, 1.05]}, index=days)
    assert T.euro_returns(prices, fx).iloc[1, 0] == pytest.approx(0.155)


def test_align_to_carries_fx_from_a_market_holiday():
    days = pd.DatetimeIndex(["2024-01-02", "2024-01-04"])
    fx = pd.Series([1.0, 2.0], index=pd.DatetimeIndex(["2024-01-02", "2024-01-03"]))
    # the rate fixed on the 3rd (no stock trading) is the one in force on the 4th
    assert list(T.align_to(fx, days)) == [1.0, 2.0]


class AlwaysLong(Signal):
    """Test signal: fully long one market every week."""

    min_history = 0

    def weights(self, i, date):
        return pd.Series({"X": 1.0})


def test_trades_happen_the_day_after_the_decision():
    days = pd.bdate_range("2024-01-01", periods=15)
    targets = weekly_targets(AlwaysLong(), days, days[0], days[-1], lag=1)
    for execution_day in targets:
        decision_day = days[days.get_loc(execution_day) - 1]
        assert decision_day.weekday() == 4  # decided on a Friday


def test_no_return_on_the_execution_day_itself():
    # a 50% jump on the day of the trade must not be earned: the position starts the day after
    days = pd.bdate_range("2024-01-01", periods=10)
    prices = pd.DataFrame({"X": [100.0] * 10}, index=days)
    first_trade = days[5]  # the Monday after the first Friday
    prices.loc[first_trade:, "X"] = 150.0
    markets = FuturesMarkets(prices)
    result = FuturesBacktest(markets).run(AlwaysLong(), days[0], days[-1])
    assert result.gross.sum() == pytest.approx(0.0)


def test_volatility_scaling_uses_only_past_returns():
    rng = np.random.default_rng(0)
    days = pd.bdate_range("2020-01-01", periods=400)
    r = pd.Series(rng.normal(0, 0.01, 400), index=days)
    scaled = scale_weekly(r)
    r_changed = r.copy()
    r_changed.iloc[-1] = 0.5  # a huge move on the last day
    # changing the last day's return must not change any earlier scaled return
    pd.testing.assert_series_equal(scale_weekly(r_changed).iloc[:-1], scaled.iloc[:-1])


def test_trend_goes_long_a_rising_market():
    days = pd.bdate_range("2020-01-01", periods=300)
    prices = pd.DataFrame(
        {"Up": np.linspace(100, 200, 300), "Down": np.linspace(200, 100, 300)}, index=days
    )
    markets = FuturesMarkets(prices)
    w = Trend(markets).weights(299, days[299])
    assert w["Up"] > 0 and w["Down"] < 0


def test_newey_west_matches_plain_t_without_autocorrelation():
    rng = np.random.default_rng(1)
    x = rng.normal(0.001, 0.01, 50_000)
    plain = x.mean() / x.std() * np.sqrt(len(x))
    assert newey_west_t(x) == pytest.approx(plain, rel=0.05)


def test_power_of_a_ten_year_test():
    # the paper: a true Sharpe ratio of 0.5 is detected only about a third of the time in ten years
    assert power(0.5, 10) == pytest.approx(0.35, abs=0.01)
