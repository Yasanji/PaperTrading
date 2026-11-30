"""Downloading the raw data. Run once, through download_data.py.

Every source saves what it downloaded, so the tests always run on a fixed
copy of the data and can be repeated.
"""

import io
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests

HEADERS = {"User-Agent": "Mozilla/5.0"}
FX_CURRENCIES = ["GBP", "CHF", "SEK", "NOK", "DKK", "USD", "PLN"]

FUTURES_TICKERS = {
    "S&P 500": "ES=F",
    "Nasdaq-100": "NQ=F",
    "2y Treasury": "ZT=F",
    "10y Treasury": "ZN=F",
    "30y Treasury": "ZB=F",
    "WTI crude": "CL=F",
    "Natural gas": "NG=F",
    "Gold": "GC=F",
    "Silver": "SI=F",
    "Copper": "HG=F",
    "Euro": "6E=F",
    "Yen": "6J=F",
    "Pound": "6B=F",
    "Australian dollar": "6A=F",
    "Canadian dollar": "6C=F",
}

# ETFs tracking the same 15 markets, for the roll check on trend
ETF_TICKERS = {
    "S&P 500": "SPY",
    "Nasdaq-100": "QQQ",
    "2y Treasury": "SHY",
    "10y Treasury": "IEF",
    "30y Treasury": "TLT",
    "WTI crude": "USO",
    "Natural gas": "UNG",
    "Gold": "GLD",
    "Silver": "SLV",
    "Copper": "CPER",
    "Euro": "FXE",
    "Yen": "FXY",
    "Pound": "FXB",
    "Australian dollar": "FXA",
    "Canadian dollar": "FXC",
}


class YahooPrices:
    """Daily prices from Yahoo Finance, through the yfinance package."""

    def __init__(self, start, end="2026-09-26"):
        self.start = start
        self.end = end

    def stocks(self, tickers):
        """Adjusted close, close and volume for a list of stocks."""
        import yfinance as yf

        raw = yf.download(
            tickers, start=self.start, end=self.end, auto_adjust=False, progress=False, threads=True
        )
        return raw["Adj Close"], raw["Close"], raw["Volume"]

    def fx_to_euro(self, currencies=FX_CURRENCIES):
        """Euros per unit of each currency, e.g. GBPEUR."""
        import yfinance as yf

        out = {}
        for c in currencies:
            close = yf.download(f"{c}EUR=X", start=self.start, end=self.end, progress=False)[
                "Close"
            ]
            out[c] = close.squeeze().dropna()
        return out

    def named(self, tickers_by_name, adjusted=True):
        """Closing prices with columns renamed from tickers to market names."""
        import yfinance as yf

        prices = yf.download(
            list(tickers_by_name.values()),
            start=self.start,
            end=self.end,
            auto_adjust=adjusted,
            progress=False,
        )["Close"]
        name_of = {ticker: name for name, ticker in tickers_by_name.items()}
        prices.columns = [name_of[c] for c in prices.columns]
        return prices


class TreasuryCurve:
    """US Treasury daily par yield curve, from the Treasury's own website."""

    URL = (
        "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/"
        "daily-treasury-rates.csv/{year}/all?type=daily_treasury_yield_curve"
        "&field_tdr_date_value={year}&page&_format=csv"
    )
    COLUMNS = ["3 Mo", "2 Yr", "10 Yr", "30 Yr"]

    def download(self, first_year=2004, last_year=2026):
        frames = []
        for year in range(first_year, last_year + 1):
            r = requests.get(self.URL.format(year=year), headers=HEADERS, timeout=60)
            if r.status_code == 200 and "Date" in r.text[:50]:
                frames.append(pd.read_csv(io.StringIO(r.text)))
        curve = pd.concat(frames)
        curve["Date"] = pd.to_datetime(curve["Date"])
        return curve.set_index("Date").sort_index()[self.COLUMNS]


class OecdRates:
    """Three-month interbank rates from the OECD, as raw CSV text."""

    URL = (
        "https://sdmx.oecd.org/public/rest/data/OECD.SDD.STES,DSD_STES@DF_FINMARK,4.0/"
        "USA+EA20+JPN+GBR+AUS+CAN.M.IR3TIB.PA.....?startPeriod=2004-01"
    )

    def download(self):
        headers = {**HEADERS, "Accept": "application/vnd.sdmx.data+csv; charset=utf-8"}
        return requests.get(self.URL, headers=headers, timeout=90).text


class IsinMapper:
    """Matches the ISINs in the short-position files to our Yahoo tickers."""

    def __init__(self, suffixes=(".PA", ".L")):
        self.suffixes = suffixes

    def _search(self, isin):
        import yfinance as yf

        for _ in range(2):
            try:
                quotes = yf.Search(isin, max_results=6).quotes
                return isin, [
                    q["symbol"] for q in quotes if q.get("symbol", "").endswith(self.suffixes)
                ]
            except Exception:
                time.sleep(1)
        return isin, []

    def map(self, isins, our_tickers):
        with ThreadPoolExecutor(8) as pool:
            found = dict(pool.map(self._search, isins))
        mapping = {}
        for isin, symbols in found.items():
            hits = [s for s in symbols if s in our_tickers]
            if hits:
                mapping[hits[0]] = isin
        return mapping


class FrenchFactors:
    """Daily European factors from Kenneth French's data library."""

    URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/{name}_CSV.zip"

    def download(self, name):
        content = requests.get(self.URL.format(name=name), headers=HEADERS, timeout=60).content
        archive = zipfile.ZipFile(io.BytesIO(content))
        lines = archive.read(archive.namelist()[0]).decode("latin1").splitlines()

        # the header row is the first line starting with a comma
        header_row = next(i for i, line in enumerate(lines) if line.startswith(","))
        rows = [l.split(",") for l in lines[header_row + 1 :] if l.split(",")[0].strip().isdigit()]
        header = [h.strip() for h in lines[header_row].split(",")[1 : len(rows[0])]]
        df = pd.DataFrame(rows, columns=["date"] + header)
        df["date"] = pd.to_datetime(df.date.str.strip(), format="%Y%m%d")
        return df.set_index("date").apply(pd.to_numeric, errors="coerce") / 100

    def europe_six(self):
        """Market, size, value, profitability, investment and momentum."""
        five = self.download("Europe_5_Factors_Daily")
        momentum = self.download("Europe_Mom_Factor_Daily")
        return five.join(momentum, how="inner")[["Mkt-RF", "SMB", "HML", "RMW", "CMA", "WML"]]
