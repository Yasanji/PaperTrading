"""The trading signals.

Every signal answers one question: given the data up to day i, what
positions do I want? It returns a pd.Series of weights, or None when it
has nothing to say that week. The backtest decides when to ask and when
the trades happen, so a signal never sees a price after day i.
"""

from abc import ABC, abstractmethod

import numpy as np
import pandas as pd

YEAR = 252
MONTH = 21
WEEK = 5


class Signal(ABC):
    """Base class for all signals."""

    name = "signal"
    min_history = YEAR  # days of data needed before the first decision

    @abstractmethod
    def weights(self, i, date):
        """Target weights decided at the close of day i, or None."""


# ---------------------------------------------------------------------------
# Equity signals (STOXX 600)
# ---------------------------------------------------------------------------


class IndustryNeutralSignal(Signal):
    """Rank stocks within each industry and go long one end, short the other.

    Only stocks with a score, at least EUR 5m median traded value and a
    current price are eligible, and an industry needs five eligible stocks.
    Each industry gets the same capital: half long, half short.
    """

    liquidity_floor = 5e6
    top = 0.2  # top and bottom fifth
    min_industry_size = 5
    buy_high_scores = True

    def __init__(self, universe):
        self.u = universe

    @abstractmethod
    def score(self, i):
        """One number per stock, known at the close of day i."""

    def eligible_groups(self, score, i):
        ok = score.notna() & (self.u.traded_value.iloc[i] >= self.liquidity_floor)
        ok = ok & self.u.available.iloc[i]
        names = ok[ok].index
        industry = self.u.industry[names]
        groups = industry.groupby(industry).groups.values()
        return [g for g in groups if len(g) >= self.min_industry_size]

    def weights(self, i, date):
        score = self.score(i)
        groups = self.eligible_groups(score, i)
        if not groups:
            return None

        w = pd.Series(0.0, index=self.u.names)
        per_side = 0.5 / len(groups)
        for group in groups:
            ranked = score[list(group)].sort_values()
            k = max(1, int(round(self.top * len(ranked))))
            highest, lowest = ranked.index[-k:], ranked.index[:k]
            longs, shorts = (highest, lowest) if self.buy_high_scores else (lowest, highest)
            w[longs] += per_side / k
            w[shorts] -= per_side / k
        return w


class Momentum(IndustryNeutralSignal):
    """Test 1: return over the past year, skipping the latest month."""

    name = "Momentum"

    def score(self, i):
        tri = self.u.total_return_index
        return tri.iloc[i - MONTH] / tri.iloc[i - YEAR] - 1


class ShortTermReversal(IndustryNeutralSignal):
    """Test 2: buy last week's losers, short last week's winners."""

    name = "Reversal"
    buy_high_scores = False

    def score(self, i):
        tri = self.u.total_return_index
        return tri.iloc[i] / tri.iloc[i - WEEK] - 1


class LowVolatility(IndustryNeutralSignal):
    """Test 5: buy the steadiest stocks, short the most volatile."""

    name = "Low volatility"
    buy_high_scores = False

    def __init__(self, universe):
        super().__init__(universe)
        self.past_year_vol = universe.returns.rolling(YEAR, min_periods=200).std()

    def score(self, i):
        return self.past_year_vol.iloc[i]


class EquityValue(IndustryNeutralSignal):
    """Test 9: value proxy, the return from five years ago to one year ago.

    Stocks that fell most over that window are treated as cheap.
    """

    name = "Value proxy (equities)"
    buy_high_scores = False
    min_history = 5 * YEAR

    def score(self, i):
        tri = self.u.total_return_index
        return tri.iloc[i - YEAR] / tri.iloc[i - 5 * YEAR] - 1


class IndustryMomentum(Momentum):
    """Test 6: buy the strongest fifth of industries, short the weakest fifth.

    Uses the same stock momentum score, averaged within each industry.
    Stocks inside an industry are equally weighted.
    """

    name = "Industry momentum"

    def weights(self, i, date):
        score = self.score(i)
        groups = self.eligible_groups(score, i)
        if not groups:
            return None

        industry_score = pd.Series(
            {j: score[list(g)].mean() for j, g in enumerate(groups)}
        ).sort_values()
        k = max(1, int(round(self.top * len(industry_score))))

        w = pd.Series(0.0, index=self.u.names)
        for j in industry_score.index[-k:]:
            w[list(groups[j])] += 0.5 / k / len(groups[j])
        for j in industry_score.index[:k]:
            w[list(groups[j])] -= 0.5 / k / len(groups[j])
        return w


class ShortInterestSignal(Signal):
    """Test 3: short the most-shorted fifth, buy stocks with no disclosed shorts.

    Run separately in France and the UK, each country getting half the
    capital (or all of it if only one country has enough stocks that week).
    """

    name = "Short interest"
    liquidity_floor = 5e6
    top = 0.2
    min_country_size = 10

    def __init__(self, universe, short_interest):
        self.u = universe
        self.si = short_interest
        self.log = []  # average short interest of the short leg, for the paper

    def weights(self, i, date):
        tickers = self.si.tickers
        si = self.si.on(date).reindex(tickers).fillna(0.0)
        ok = (self.u.traded_value.iloc[i][tickers] >= self.liquidity_floor) & self.u.available.iloc[
            i
        ][tickers]

        w = pd.Series(0.0, index=self.u.names)
        countries_used = 0
        for country in ("FR", "UK"):
            eligible = [t for t in tickers if self.si.country[t] == country and ok[t]]
            if len(eligible) < self.min_country_size:
                continue
            ranked = si[eligible].sort_values()
            k = max(1, int(round(self.top * len(eligible))))
            shorts = [t for t in ranked.index[-k:] if ranked[t] > 0]
            longs = [t for t in eligible if ranked[t] == 0]
            if not shorts or not longs:
                continue
            w[longs] += 0.25 / len(longs)
            w[shorts] -= 0.25 / len(shorts)
            countries_used += 1

        if countries_used == 0:
            return None
        if countries_used == 1:
            w *= 2
        self.log.append(
            dict(
                d=date,
                mean_short_leg_si=float(si[w < 0].mean()),
                n_long=int((w > 0).sum()),
                n_short=int((w < 0).sum()),
            )
        )
        return w


# ---------------------------------------------------------------------------
# Futures signals (15 markets)
# ---------------------------------------------------------------------------


class FuturesSignal(Signal):
    """Positions are sized so each market runs at 10% annual volatility."""

    market_vol_target = 0.10

    def __init__(self, markets):
        self.m = markets

    def risk_weight(self, i):
        return self.market_vol_target / self.m.volatility.iloc[i]


class Trend(FuturesSignal):
    """Test 7: long markets up over the past year, short those down.

    Each market gets an equal share of the book. With divide_by_available,
    the share is split only among markets that have a price (used for the
    ETF check, where some ETFs start later).
    """

    name = "Futures trend"

    def __init__(self, markets, divide_by_available=False):
        super().__init__(markets)
        self.divide_by_available = divide_by_available

    def weights(self, i, date):
        px = self.m.prices
        direction = np.sign(px.iloc[i] / px.iloc[i - YEAR] - 1)
        if self.divide_by_available:
            n = int(direction.notna().sum())
            if n == 0:
                return None
        else:
            n = px.shape[1]
        return (self.risk_weight(i) * direction / n).fillna(0)


class FuturesValue(FuturesSignal):
    """Test 10: value proxy on futures, buy the cheapest third, short the dearest.

    'Cheap' means the largest fall from five years ago to one year ago.
    """

    name = "Value proxy (futures)"
    min_history = 5 * YEAR

    def weights(self, i, date):
        px = self.m.prices
        past = (px.iloc[i - YEAR] / px.iloc[i - 5 * YEAR] - 1).dropna().sort_values()
        k = len(past) // 3
        direction = pd.Series(0.0, index=self.m.columns)
        direction[past.index[:k]] = 1.0
        direction[past.index[-k:]] = -1.0
        return (self.risk_weight(i) * direction / (2 * k)).fillna(0)


# Test 8, carry, has two parts that are scaled separately and then combined.

CURRENCIES = {
    "Euro": "EA20",
    "Yen": "JPN",
    "Pound": "GBR",
    "Australian dollar": "AUS",
    "Canadian dollar": "CAN",
}
BONDS = {"2y Treasury": "2 Yr", "10y Treasury": "10 Yr", "30y Treasury": "30 Yr"}


class CurrencyCarry(FuturesSignal):
    """Long the two highest-yielding currencies against the dollar, short the two lowest.

    Uses last month's OECD interbank rate, which is already published.
    """

    name = "Currency carry"
    min_history = 0

    def __init__(self, markets, rates):
        super().__init__(markets)
        self.rates = rates

    def weights(self, i, date):
        month = date.to_period("M") - 1
        rate = self.rates.interbank_month(month)
        if rate is None:
            return None
        spread = (
            pd.Series({fut: rate[area] - rate["USA"] for fut, area in CURRENCIES.items()})
            .dropna()
            .sort_values()
        )
        w = pd.Series(0.0, index=self.m.columns)
        if len(spread) == 5:
            for fut in spread.index[-2:]:
                w[fut] = self.market_vol_target / self.m.volatility[fut].iloc[i] / 4
            for fut in spread.index[:2]:
                w[fut] = -self.market_vol_target / self.m.volatility[fut].iloc[i] / 4
        return w


class BondCarry(FuturesSignal):
    """Long the Treasury future with the steepest curve to 3-month bills, short the flattest.

    Uses the curve published the day before. The week is skipped when the
    OECD rate for last month is missing, as in the original run where both
    carry parts were built in one loop.
    """

    name = "Bond carry"
    min_history = 0

    def __init__(self, markets, rates):
        super().__init__(markets)
        self.rates = rates

    def weights(self, i, date):
        if self.rates.interbank_month(date.to_period("M") - 1) is None:
            return None
        curve = self.rates.curve_before(date)
        if curve is None:
            return None
        slope = (
            pd.Series({fut: curve[col] - curve["3 Mo"] for fut, col in BONDS.items()})
            .dropna()
            .sort_values()
        )
        w = pd.Series(0.0, index=self.m.columns)
        if len(slope) == 3:
            steepest, flattest = slope.index[-1], slope.index[0]
            w[steepest] = self.market_vol_target / self.m.volatility[steepest].iloc[i] / 2
            w[flattest] = -self.market_vol_target / self.m.volatility[flattest].iloc[i] / 2
        return w
