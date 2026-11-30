"""Test 4: the frozen pairs rules from the relative value series.

The pairs model is the Part 2 design and is kept exactly as it was run
(original/model_600_long.py, which uses part2_moving_anchor.py from
relative-value/part2). This module only runs it on 2013-2022 and scales
the result the same way as every other test.
"""

import os
import sys

import pandas as pd

from . import preregistration as rules
from .backtest import scale_weekly
from .performance import table

HERE = os.path.dirname(os.path.abspath(__file__))


def run_pairs_model():
    sys.path.insert(0, os.path.join(HERE, "..", "original"))
    sys.path.insert(0, os.path.join(HERE, "..", "..", "relative-value", "part2"))
    import model_600_long as model

    # the frozen settings for the signal test: ten slots, 3.5% book volatility,
    # no idle capital in equities and no drawdown backstop
    model.SLOTS, model.SIGMA, model.IDLE_TO_EQUITY, model.BACKSTOP = 10, 0.035, 0.0, 1.0
    book, extra = model.run()
    return book, extra


def pairs_test():
    book, extra = run_pairs_model()
    net = book.pair_net
    assert net.index[-1] <= pd.Timestamp("2022-12-31"), "data must stop at the end of 2022"
    scaled = scale_weekly(net)
    T = table(
        {"Vol-scaled (main)": scaled, "As traded": net}, (rules.DEVELOPMENT, *rules.DEV_HALVES)
    )
    print("\nPairs")
    print(T.round(2).to_string())
    return dict(T=T, x=net, xs=scaled, log=extra["log"])
