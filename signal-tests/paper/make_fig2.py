"""Figure 2: the three test periods, the order in which they were run, and which signals ran in each."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

periods = [
    (2008, 2013, "Crisis years\n2008–2012", "#9aa5b8", "Run second: the 3 signals\nthat qualified, unchanged"),
    (2013, 2018, "Development, first half\n2013–2017", "#1f3a68", "Run first: all 11 signals"),
    (2018, 2023, "Development, second half\n2018–2022", "#3d5a8c", ""),
    (2023, 2026.75, "Hold-out\n2023–Sep 2026", "#7f97bf", "Run last, once:\nthe combined book (trend)"),
]
fig, ax = plt.subplots(figsize=(7.6, 2.4))
for start, end, label, colour, note in periods:
    ax.barh(0, end - start, left=start, height=0.5, color=colour, edgecolor="white")
    ax.text((start + end) / 2, 0, label, ha="center", va="center", color="white", fontsize=8.2, weight="bold")
    if note:
        x = 2015.5 if start in (2013,) else (start + end) / 2
        ax.text(2018 if start == 2013 else x, 0.55, note, ha="center", va="bottom", fontsize=8.2)
ax.set_xlim(2008, 2026.75); ax.set_ylim(-0.5, 1.4)
ax.set_yticks([]); ax.set_xticks(range(2008, 2027, 2))
for s in ("left", "right", "top"):
    ax.spines[s].set_visible(False)
plt.tight_layout()
plt.savefig("fig2.png", dpi=220, bbox_inches="tight")
