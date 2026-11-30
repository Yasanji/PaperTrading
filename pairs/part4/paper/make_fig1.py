"""Figure 1: each signal's result at each gate of the framework."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PASS, WEAK, FAIL, NA = "#1f3a68", "#7f97bf", "#d9d9d9", "white"
cols = ["Development\n2013–2022\n(Sharpe ratio)", "Crisis years\n2008–2012\n(return)",
        "Hold-out\n2023–2026\n(Sharpe ratio)", "Multiple-testing\nverdict"]
rows = [
    ("Futures trend",          [("0.80", PASS), ("+4%", PASS), ("0.77", PASS), ("Borderline", WEAK)]),
    ("Low volatility",         [("0.72", PASS), ("−12%", FAIL), ("", NA), ("", NA)]),
    ("Momentum",               [("0.30", WEAK), ("−12%", FAIL), ("", NA), ("", NA)]),
    ("Industry momentum",      [("0.16", FAIL), ("", NA), ("", NA), ("", NA)]),
    ("Carry",                  [("0.08", FAIL), ("", NA), ("", NA), ("", NA)]),
    ("Short-term reversal",    [("0.07", FAIL), ("", NA), ("", NA), ("", NA)]),
    ("Pairs",                  [("0.02", FAIL), ("", NA), ("", NA), ("", NA)]),
    ("Value proxy (futures)",  [("−0.16", FAIL), ("", NA), ("", NA), ("", NA)]),
    ("Short interest",         [("−0.25", FAIL), ("", NA), ("", NA), ("", NA)]),
    ("Value proxy (equities)", [("−0.66", FAIL), ("", NA), ("", NA), ("", NA)]),
    ("Volatility-managed index", [("Alpha 0.3%", FAIL), ("", NA), ("", NA), ("", NA)]),
]
fig, ax = plt.subplots(figsize=(7.6, 5.6))
ax.set_xlim(0, 2.3 + len(cols)); ax.set_ylim(0, len(rows) + 1.6); ax.axis("off")
for j, c in enumerate(cols):
    ax.text(2.3 + j + 0.5, len(rows) + 0.75, c, ha="center", va="center", fontsize=8.5, weight="bold")
for i, (name, cells) in enumerate(rows):
    y = len(rows) - 1 - i
    ax.text(2.2, y + 0.5, name, ha="right", va="center", fontsize=9)
    for j, (txt, colour) in enumerate(cells):
        ax.add_patch(plt.Rectangle((2.3 + j + 0.04, y + 0.06), 0.92, 0.88, fc=colour,
                                   ec="#b9c2d3" if colour == NA else "none"))
        ax.text(2.3 + j + 0.5, y + 0.5, txt, ha="center", va="center", fontsize=8.5,
                color="white" if colour in (PASS, WEAK) else "#333333")
handles = [plt.Rectangle((0, 0), 1, 1, fc=c) for c in (PASS, WEAK, FAIL)]
ax.legend(handles, ["Passed", "Weak or borderline", "Failed or removed"], loc="lower center",
          bbox_to_anchor=(0.55, -0.06), ncol=3, frameon=False, fontsize=8.5)
plt.tight_layout()
plt.savefig("fig1.png", dpi=220, bbox_inches="tight")
