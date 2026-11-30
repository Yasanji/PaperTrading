"""Where the data lives, loaded once and shared by all the tests."""

import os
import pickle
from functools import cached_property

from .data import EquityUniverse, FuturesMarkets, InterestRates, ShortInterest


class Workspace:
    """The working folder used by the tests.

    The layout is the one the original scripts used, so the new code reads
    the same files:
        tsmom_data.pkl, tsmom_data_ext.pkl     futures prices (2010-, 2004-)
        msb/long_data.pkl, long_data_ext.pkl   STOXX 600 prices (2009-, 2004-)
        msb/oecd_raw.csv, msb/treasury.pkl     interest rates
        msb/isin_map.pkl, shorts/amf.csv, shorts/fca.xlsx   short interest
    Results are written to `results/`.
    """

    def __init__(self, folder=".", results="results"):
        self.folder = folder
        self.results_folder = os.path.join(folder, results)
        os.makedirs(self.results_folder, exist_ok=True)

    def path(self, *parts):
        return os.path.join(self.folder, *parts)

    # Each property loads its data the first time it is used.

    @cached_property
    def equities(self):
        return EquityUniverse.from_file(self.path("msb", "long_data.pkl"))

    @cached_property
    def equities_long(self):
        """Back to 2004, for the crisis years."""
        return EquityUniverse.from_file(self.path("msb", "long_data_ext.pkl"))

    @cached_property
    def futures(self):
        return FuturesMarkets.from_file(self.path("tsmom_data.pkl"))

    @cached_property
    def futures_long(self):
        """Back to 2004, for the crisis years and the hold-out."""
        return FuturesMarkets.from_file(self.path("tsmom_data_ext.pkl"))

    @cached_property
    def rates(self):
        return InterestRates(self.path("msb", "oecd_raw.csv"), self.path("msb", "treasury.pkl"))

    @cached_property
    def short_interest(self):
        return ShortInterest(
            self.path("shorts", "amf.csv"),
            self.path("shorts", "fca.xlsx"),
            self.path("msb", "isin_map.pkl"),
        )

    def save(self, name, obj):
        with open(os.path.join(self.results_folder, name), "wb") as f:
            pickle.dump(obj, f)

    def load(self, name):
        with open(os.path.join(self.results_folder, name), "rb") as f:
            return pickle.load(f)
