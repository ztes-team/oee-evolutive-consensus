"""X9: the figure of Part B, drawn from results/results.json.

    python experiments/case-models/plot.py      writes figures/mcas-decisions.png
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ARMS = ["O", "S", "H", "F", "Z"]
LABELS = {"O": "O original", "S": "S two sensors only", "H": "H history only", "F": "F corrected", "Z": "Z ZTES"}
TITLES = {"B-1": "B-1\nerroneous sensor", "B-2": "B-2\ngenuine, one event",
          "B-3": "B-3\ngenuine, two events", "B-4": "B-4\nsmall disagreement"}
COMMAND, HELD = "#1f4e79", "#9aa5b1"


def main():
    r = json.loads((HERE / "results" / "results.json").read_text(encoding="utf-8"))
    plt.rcParams.update({"font.size": 9, "axes.titlesize": 9, "axes.labelsize": 8, "xtick.labelsize": 7,
                         "ytick.labelsize": 8, "axes.spines.top": False, "axes.spines.right": False,
                         "savefig.dpi": 200, "savefig.bbox": "tight"})
    fig, axes = plt.subplots(1, 4, figsize=(7.2, 2.4), sharey=True, gridspec_kw={"wspace": 0.12})
    for ax, s in zip(axes, TITLES):
        x = r["mcas"][s]
        n = 7 if s == "B-3" else 10
        opportunities = [i for i in range(n) if not (s == "B-3" and i == 3)]
        for row, a in enumerate(ARMS):
            made = set(x[a] if a != "Z" else x["Z"]["commands"])
            y = len(ARMS) - 1 - row
            held = [i for i in opportunities if i not in made]
            ax.scatter(held, [y] * len(held), s=14, facecolors="none", edgecolors=HELD, linewidths=0.8)
            ax.scatter(sorted(made), [y] * len(made), s=18, color=COMMAND)
        if s == "B-3":
            ax.axvspan(2.5, 3.5, color="#eef1f4", zorder=0)
            ax.text(3, 1.5, "angle\nbelow", ha="center", va="center", fontsize=6.5, color="#5b6672")
        ax.set_title(TITLES[s], loc="left")
        ax.set_xticks(range(0, n, 3 if n == 10 else 1))
        ax.set_xlim(-0.6, n - 0.4)
        ax.set_ylim(-0.7, len(ARMS) - 0.3)
        ax.set_xlabel("reading")
    axes[0].set_yticks(range(len(ARMS)))
    axes[0].set_yticklabels([LABELS[a] for a in reversed(ARMS)])
    handles = [plt.Line2D([], [], marker="o", ls="", color=COMMAND, markersize=4.5, label="nose-down command"),
               plt.Line2D([], [], marker="o", ls="", markerfacecolor="none", markeredgecolor=HELD, markersize=4.5,
                          label="opportunity without a command")]
    fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False, fontsize=8, bbox_to_anchor=(0.55, -0.17))
    out = HERE / "figures"
    out.mkdir(exist_ok=True)
    fig.savefig(out / "mcas-decisions.png")
    print(out / "mcas-decisions.png")


if __name__ == "__main__":
    main()
