"""The periods and pass marks fixed on 1 October 2026, before any test was run.

Changing anything in this file changes the experiment. It is kept apart
from the code that runs the tests so the rules are easy to check.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Period:
    name: str
    start: str
    end: str


# Development decade, and its two halves
DEVELOPMENT = Period("2013-2022", "2013-01-01", "2022-12-31")
DEV_HALVES = (
    Period("2013-2017", "2013-01-01", "2017-12-31"),
    Period("2018-2022", "2018-01-01", "2022-12-31"),
)

# The equity value proxy needs five years of history, so its decade starts later
VALUE_DEVELOPMENT = Period("2015-2022", "2015-01-01", "2022-12-31")
VALUE_HALVES = (
    Period("2015-2018", "2015-01-01", "2018-12-31"),
    Period("2019-2022", "2019-01-01", "2022-12-31"),
)

# Crisis years, run second, only for signals that qualified
CRISIS = Period("2008-2012", "2008-01-01", "2012-12-31")
CRISIS_PARTS = (
    Period("2008-2009", "2008-01-01", "2009-12-31"),
    Period("2010-2012", "2010-01-01", "2012-12-31"),
)

# Hold-out, run once on the combined book
HOLDOUT_START = "2023-01-01"

MIN_T_STAT = 2.0


def passes_development(main, first_half, second_half):
    """Positive after costs, t-statistic above 2, and positive in both halves."""
    return (
        main["ret_pct"] > 0
        and main["t"] > MIN_T_STAT
        and first_half["ret_pct"] > 0
        and second_half["ret_pct"] > 0
    )


def joins_combined_book(first_half, second_half):
    """Combination rule: positive in both halves, whether or not the signal passed."""
    return first_half["ret_pct"] > 0 and second_half["ret_pct"] > 0


def survives_crisis_years(crisis):
    """A qualifying signal that loses money over 2008-2012 is removed."""
    return crisis["ret_pct"] > 0


def passes_holdout(holdout):
    """The combined book must make money after costs."""
    return holdout["ret_pct"] > 0
