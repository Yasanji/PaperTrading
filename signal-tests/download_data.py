"""Download and save all the raw data the tests use. Run once.

    python download_data.py

Before running, two files must be downloaded by hand from the regulators'
websites into shorts/: the AMF short-position history (amf.csv) and the
FCA short-position history (fca.xlsx). data600.pkl (the STOXX 600 list
from the relative value series) must also be in this folder.

The data used for the paper was downloaded on 26 September 2026. Running
this again gives today's data, so results can differ slightly.
"""

import os
import sys

# so the sigtests package is found when this is run from the data folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pickle

import pandas as pd

from sigtests.data import load_pickle
from sigtests.sources import (
    FUTURES_TICKERS,
    IsinMapper,
    OecdRates,
    TreasuryCurve,
    YahooPrices,
)
from sigtests.workspace import Workspace

ws = Workspace(".")


def save(obj, *path):
    """Save a file, but never overwrite one: the saved data is the record of what was tested."""
    target = ws.path(*path)
    if os.path.exists(target):
        print(f"  {target} already exists, not overwritten")
        return
    with open(target, "wb") as f:
        pickle.dump(obj, f)


def stoxx600(start, file):
    """Prices, volume and FX for the STOXX 600 list, from a start date."""
    universe = load_pickle(ws.path("data600.pkl"))
    meta = universe["meta"].drop_duplicates("yf")
    meta = meta[meta.yf.isin(universe["px"].keys())].reset_index(drop=True)
    source = YahooPrices(start)
    px, close, volume = source.stocks(list(meta.yf))
    save(dict(meta=meta, px=px, close=close, volume=volume, fx=source.fx_to_euro()), "msb", file)
    first_price = px.apply(lambda s: s.first_valid_index())
    print(
        f"{file}: {len(meta)} names, {int((first_price <= '2013-01-01').sum())} with prices by 2013"
    )


def futures():
    """Futures prices from 2004. The shorter tsmom_data.pkl (with the CFTC
    positioning data) comes from ../cftc-positioning/tsmom_data.py."""
    prices = YahooPrices("2004-01-01").named(FUTURES_TICKERS)
    cot = (
        load_pickle(ws.path("tsmom_data.pkl"))["cot"]
        if os.path.exists(ws.path("tsmom_data.pkl"))
        else None
    )
    save(dict(cot=cot, px=prices), "tsmom_data_ext.pkl")
    print(
        "futures first dates:",
        {c: str(prices[c].first_valid_index().date()) for c in prices.columns},
    )


def rates():
    curve = TreasuryCurve().download()
    save(curve, "msb", "treasury.pkl")
    if not os.path.exists(ws.path("msb", "oecd_raw.csv")):
        with open(ws.path("msb", "oecd_raw.csv"), "w") as f:
            f.write(OecdRates().download())
    print("Treasury curve", curve.index[0].date(), "to", curve.index[-1].date())


def isin_map():
    """Match the ISINs in the AMF and FCA files to our French and UK tickers."""
    fca = pd.read_excel(ws.path("shorts", "fca.xlsx"))
    amf = None
    for encoding in ("utf-8", "latin1"):
        try:
            amf = pd.read_csv(ws.path("shorts", "amf.csv"), sep=";", encoding=encoding)
            break
        except Exception:
            pass
    isin_column = [c for c in amf.columns if "isin" in c.lower()][0]
    meta = load_pickle(ws.path("msb", "long_data.pkl"))["meta"]
    ours = set(meta.yf[meta.yf.str.endswith((".PA", ".L"))])
    isins = sorted(set(fca.ISIN.dropna().astype(str)) | set(amf[isin_column].dropna().astype(str)))
    mapping = IsinMapper().map(isins, ours)
    save(dict(map=mapping, isin_col=isin_column), "msb", "isin_map.pkl")
    print(f"matched {len(mapping)} of {len(ours)} French and UK names")


if __name__ == "__main__":
    stoxx600("2009-06-01", "long_data.pkl")
    stoxx600("2004-01-01", "long_data_ext.pkl")
    futures()
    rates()
    isin_map()
