"""Market data used by the signal tests.

Each class takes the raw data saved by download_data.py and prepares the
series the signals and backtests need. Nothing here looks ahead: every
rolling statistic uses data up to and including the day it is dated.
"""

import pickle

import pandas as pd

from . import transforms as T


def load_pickle(path):
    with open(path, "rb") as f:
        return pickle.load(f)


class EquityUniverse:
    """STOXX 600 constituents, with every series converted to euros."""

    def __init__(self, raw):
        meta = raw["meta"].set_index("yf")
        self.names = list(meta.index)
        self.industry = meta.industry
        prices = raw["px"]
        self.days = prices.index

        currency = meta.currency.replace({"GBp": "GBP"})  # pence are still pounds
        pence_scale = meta.currency.map(lambda c: 0.01 if c == "GBp" else 1.0)
        fx_level = T.fx_to_euro(raw["fx"], currency, self.days)

        self.available = prices.ffill().notna()  # True once a stock has its first price
        self.returns = T.euro_returns(prices, fx_level).where(self.available)
        self.total_return_index = T.total_return_index(self.returns, self.available)
        self.traded_value = T.median_traded_value(
            raw["close"], raw["volume"], pence_scale, fx_level
        )

        # the market is the equal-weighted average of the universe
        self.market = self.returns.mean(axis=1)
        self.beta = T.rolling_beta(self.returns, self.market)

    @classmethod
    def from_file(cls, path):
        return cls(load_pickle(path))


class FuturesMarkets:
    """Daily prices for the 15 futures markets (or ETFs tracking them)."""

    VOL_WINDOW = 63

    def __init__(self, prices, forward_fill=True):
        self.prices = prices.ffill() if forward_fill else prices
        self.days = self.prices.index
        self.columns = self.prices.columns
        self.returns = self.prices.pct_change(fill_method=None)
        self.volatility = T.annualised_vol(self.returns, self.VOL_WINDOW)

    @classmethod
    def from_file(cls, path):
        return cls(load_pickle(path)["px"])


class InterestRates:
    """OECD three-month interbank rates and the US Treasury yield curve."""

    def __init__(self, oecd_csv, treasury_pickle):
        oecd = pd.read_csv(oecd_csv)
        oecd["TIME_PERIOD"] = pd.PeriodIndex(oecd.TIME_PERIOD, freq="M")
        self.interbank = oecd.pivot_table(
            index="TIME_PERIOD", columns="REF_AREA", values="OBS_VALUE"
        )
        treasury = load_pickle(treasury_pickle)
        self.treasury = treasury.apply(pd.to_numeric, errors="coerce").ffill()

    def interbank_month(self, month):
        """Rates for a month, or None if the OECD has not published it."""
        if month not in self.interbank.index:
            return None
        return self.interbank.loc[month]

    def curve_before(self, date):
        """The last Treasury curve published before a date, or None."""
        earlier = self.treasury[self.treasury.index < date]
        if len(earlier) == 0:
            return None
        return earlier.iloc[-1]


class ShortInterest:
    """Point-in-time disclosed net short positions from the AMF (France) and FCA (UK).

    A position counts only from the day it was public: the AMF publication
    date, and two business days after the position date for the FCA.
    Holders below the 0.5% disclosure threshold are ignored.
    """

    THRESHOLD = 0.5

    def __init__(self, amf_csv, fca_xlsx, isin_map_pickle):
        self.ticker_to_isin = load_pickle(isin_map_pickle)["map"]
        self.isin_to_ticker = {isin: t for t, isin in self.ticker_to_isin.items()}
        self.tickers = list(self.ticker_to_isin)
        self.country = pd.Series({t: ("FR" if t.endswith(".PA") else "UK") for t in self.tickers})
        self.amf = self._read_amf(amf_csv)
        self.fca = self._read_fca(fca_xlsx)

    def _read_amf(self, path):
        amf = None
        for encoding in ("utf-8", "latin1"):
            try:
                amf = pd.read_csv(path, sep=";", encoding=encoding)
                break
            except Exception:
                pass
        amf = amf.rename(
            columns={
                "code ISIN": "code",
                "Ratio": "ratio",
                "Detenteur de la position courte nette": "holder",
                "Date de debut de publication position": "pub",
                "Date de fin de publication position": "end",
            }
        )
        amf["ratio"] = pd.to_numeric(amf.ratio.astype(str).str.replace(",", "."), errors="coerce")
        amf["pub"] = pd.to_datetime(amf.pub, errors="coerce", dayfirst=True)
        amf["end"] = pd.to_datetime(amf.end, errors="coerce", dayfirst=True)
        return amf[amf["code"].isin(list(self.isin_to_ticker))]

    def _read_fca(self, path):
        fca = pd.read_excel(path).rename(
            columns={
                "Position Holder": "holder",
                "ISIN": "code",
                "Net Short Position (%)": "ratio",
                "Position Date": "pdate",
            }
        )
        fca["pdate"] = pd.to_datetime(fca.pdate, errors="coerce")
        fca = fca[fca["code"].isin(list(self.isin_to_ticker))]
        fca["avail"] = fca.pdate + pd.offsets.BDay(2)
        return fca

    def on(self, date):
        """Total disclosed short interest per ticker, as known before a date."""
        france = self._latest(self.amf[self.amf.pub < date], "pub")
        uk = self._latest(self.fca[self.fca.avail <= date], "pdate")
        total = pd.concat([france, uk]).groupby(level=0).sum()
        return pd.Series({self.isin_to_ticker[isin]: v for isin, v in total.items()})

    def _latest(self, records, date_column):
        latest = records.sort_values(date_column).groupby(["holder", "code"]).ratio.last()
        return latest[latest >= self.THRESHOLD].groupby(level="code").sum()
