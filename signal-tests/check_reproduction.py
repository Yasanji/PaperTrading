"""Check that the rewritten code gives exactly the results of the original run.

Only useful where the outputs of the original October 2026 run (msb/) are
available. Run from that folder, after `python run_tests.py all`:
    python check_reproduction.py

It compares every return series in results/ with the same series saved
by the original scripts in msb/, and prints IDENTICAL or the difference.
"""

import os
import sys

# so the sigtests package is found when this is run from the data folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pickle

import numpy as np

ORIGINAL, NEW = "msb", "results"

# results file -> the series inside it to compare
FILES = {
    "mom_results.pkl": ["vs", "un"],
    "rev_results.pkl": ["vs", "un"],
    "lowvol_results.pkl": ["vs", "un"],
    "indmom_results.pkl": ["vs", "un"],
    "si_results.pkl": ["vs", "un"],
    "value_eq_results.pkl": ["vs", "un"],
    "trend_dev_results.pkl": ["xs", "x"],
    "value_fut_results.pkl": ["xs", "x"],
    "carry_results.pkl": ["comb", "fx", "bd"],
    "pairs_dev_results.pkl": ["xs", "x"],
    "pre_trend.pkl": ["xs"],
    "pre_lowvol.pkl": ["vs"],
    "pre_mom.pkl": ["vs"],
    "holdout_results.pkl": ["trend"],
    "trend_etf.pkl": ["xs"],
}
for change in ("cost2", "cost3", "borrow3", "lag"):
    FILES[f"sens_lowvol_{change}.pkl"] = ["vs"]
    FILES[f"sens_mom_{change}.pkl"] = ["vs"]
for change in ("cost2", "cost3", "lag"):
    FILES[f"sens_trend_{change}.pkl"] = ["xs"]

# a few files were saved outside msb/ by the original scripts
ORIGINAL_ELSEWHERE = {"pairs_dev_results.pkl": "pairs_dev_results.pkl"}


def load(path):
    with open(path, "rb") as f:
        return pickle.load(f)


def compare(old, new):
    """Largest absolute difference, or None if the dates differ."""
    if not old.index.equals(new.index):
        return None
    a, b = np.asarray(old, dtype=float), np.asarray(new, dtype=float)
    if not (np.isnan(a) == np.isnan(b)).all():
        return None
    return float(np.nanmax(np.abs(a - b))) if len(a) else 0.0


def check_series():
    problems = 0
    for file, keys in FILES.items():
        old_path = ORIGINAL_ELSEWHERE.get(file, os.path.join(ORIGINAL, file))
        new_path = os.path.join(NEW, file)
        if not (os.path.exists(old_path) and os.path.exists(new_path)):
            print(
                f"{file:26s} skipped (missing {old_path if not os.path.exists(old_path) else new_path})"
            )
            continue
        old, new = load(old_path), load(new_path)
        for key in keys:
            diff = compare(old[key], new[key])
            ok = diff is not None and diff < 1e-10
            problems += not ok
            status = (
                "IDENTICAL"
                if ok
                else ("DIFFERENT DATES" if diff is None else f"DIFFERENT (max {diff:.2e})")
            )
            print(f"{file:26s} {key:5s} {status}")
    return problems


def check_pence_order():
    """The pence-to-pounds scale was applied by position in the original run.
    It is only correct if the price columns are in the same order as the stock list."""
    raw = load(os.path.join(ORIGINAL, "long_data.pkl"))
    names = list(raw["meta"].set_index("yf").index)
    same = list(raw["close"].columns) == names
    print("\nPrice columns in the same order as the stock list:", "yes" if same else "NO")
    if not same:
        gbp = raw["meta"].set_index("yf").currency.eq("GBp")
        wrong = sum(1 for n, c in zip(names, raw["close"].columns) if gbp[n] != gbp[c])
        print(f"  {wrong} stocks had the pence scale applied wrongly in the liquidity filter")


if __name__ == "__main__":
    if not os.path.isdir(ORIGINAL):
        print(f"No {ORIGINAL}/ folder here: run this from the folder holding the October 2026 outputs.")
        raise SystemExit(1)
    n = check_series()
    if os.path.exists(os.path.join(ORIGINAL, "long_data.pkl")):
        check_pence_order()
    print("\nALL IDENTICAL" if n == 0 else f"\n{n} series differ")
