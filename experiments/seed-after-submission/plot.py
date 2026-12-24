"""X19: how often each submission of round 2 is accepted, in each arm. Drawn from results/results.json.

    python experiments/seed-after-submission/plot.py      writes figures/acceptance.png
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

HERE = Path(__file__).resolve().parent
ARMS = ["Zv", "Zb", "Za", "Zp", "Zr"]
NAMES = {"Zv": "the visible tests", "Zb": "a seed before the submission", "Za": "a seed after the submission",
         "Zp": "a seed after, predictable", "Zr": "the specification"}
SUBMISSIONS = ["correct", "one-off", "wrong", "hard-coded", "adaptive"]
LABELS = ["correct", "one-off\nwrong at 20", "wrong\nat 15, 20, 26", "hard-coded\nthe visible tests",
          "adaptive\nwhat it can read"]


def main():
    r = json.loads((HERE / "results" / "results.json").read_text(encoding="utf-8"))
    plt.rcParams.update({"font.size": 8, "axes.titlesize": 9, "savefig.dpi": 200, "savefig.bbox": "tight"})
    fig, ax = plt.subplots(figsize=(8.0, 3.0))
    reds = LinearSegmentedColormap.from_list("wrong", ["#f4f1ee", "#b5473a"])
    grid = []
    for i, arm in enumerate(ARMS):
        row = []
        for j, name in enumerate(SUBMISSIONS):
            x = r[arm][name]
            k, of = x["accepted"][1], x["of"]
            rate = k / of
            if name == "correct":
                colour = "#bfe3c9" if rate == 1 else "#8a96a3"
                dark = False
            else:
                colour = reds(rate)
                dark = rate > 0.5
            row.append(colour)
            text = ("accepted" if k else "refused") if of == 1 else f"{k} of {of}"
            ax.text(j, i, text, ha="center", va="center", fontsize=8, color="white" if dark else "#222222")
        grid.append(row)
    for i, row in enumerate(grid):
        for j, colour in enumerate(row):
            ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, facecolor=colour, edgecolor="white", linewidth=1.5))
    ax.set_xlim(-0.5, len(SUBMISSIONS) - 0.5)
    ax.set_ylim(len(ARMS) - 0.5, -0.5)
    ax.set_xticks(range(len(SUBMISSIONS)))
    ax.set_xticklabels(LABELS)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(ARMS)))
    ax.set_yticklabels([NAMES[a] for a in ARMS])
    ax.tick_params(which="both", length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    ax.set_title("The second submission: under how many pairs of seeds it is accepted.\n"
                 "Red, a wrong submission accepted: the deeper, the more often", loc="left", pad=30)
    out = HERE / "figures"
    out.mkdir(exist_ok=True)
    fig.savefig(out / "acceptance.png")
    print(out / "acceptance.png")


if __name__ == "__main__":
    main()
