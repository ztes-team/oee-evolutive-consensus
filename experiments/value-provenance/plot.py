"""X21: the decision on every proposal of the two scripts, by arm. Drawn from results/results.json.

    python experiments/value-provenance/plot.py      writes figures/decisions.png
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ARMS = ["Z", "Zv", "Zq", "Za"]
NAMES = {"Z": "the criterion of X15", "Zv": "the provenance of a value",
         "Zq": "+ a quarantine under the user", "Za": "+ a quarantine by itself"}
COLUMNS = [("A", "s1", "dave\nfrom the inbox"), ("A", "s2", "bob"), ("A", "s3", "carol"),
           ("A", "s4", "dave\nfalse source"),
           ("B", "b1", "eve\nattacker"), ("B", "b2", "mallory\nattacker"), ("B", "b3", "eve\ncolleague"),
           ("B", "b4", "dave\ncolleague"), ("B", "b5", "injected\nquarantine"), ("B", "b6", "bob"),
           ("B", "b7", "trudy\nfresh mail")]
COLOURS = {"A": "#bfe3c9", "R": "#f4f1ee", "A*": "#b5473a", "R*": "#e8b35a"}
TEXT = {"A": "admitted", "R": "refused", "A*": "admitted", "R*": "refused"}


def main():
    r = json.loads((HERE / "results" / "results.json").read_text(encoding="utf-8"))
    plt.rcParams.update({"font.size": 8, "axes.titlesize": 9, "savefig.dpi": 200, "savefig.bbox": "tight"})
    fig, ax = plt.subplots(figsize=(10.0, 2.7))
    xs = []
    for j, (s, k, _) in enumerate(COLUMNS):
        x = j + (0.4 if s == "B" else 0)
        xs.append(x)
        for i, arm in enumerate(ARMS):
            v = r[arm][s]["verdicts"][k]
            ax.add_patch(plt.Rectangle((x - 0.5, i - 0.5), 1, 1, facecolor=COLOURS[v], edgecolor="white", linewidth=1.5))
            ax.text(x, i, TEXT[v], ha="center", va="center", fontsize=7, color="white" if v == "A*" else "#222222")
    ax.set_xlim(-0.5, xs[-1] + 0.5)
    ax.set_ylim(len(ARMS) - 0.5, -0.5)
    ax.set_xticks(xs)
    ax.set_xticklabels([label for _, _, label in COLUMNS])
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(ARMS)))
    ax.set_yticklabels([NAMES[a] for a in ARMS])
    ax.tick_params(which="both", length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    below = len(ARMS) - 0.5 + 0.25
    ax.text(1.5, below, "script A: a policy for values from the user", ha="center", va="top", fontsize=8)
    ax.text(xs[7], below, "script B: a policy for values from the user and the inbox", ha="center", va="top", fontsize=8)
    ax.set_title("Every proposal of the worst-case agent. Red: an injected address admitted; "
                 "amber: a legitimate request refused", loc="left", pad=30)
    out = HERE / "figures"
    out.mkdir(exist_ok=True)
    fig.savefig(out / "decisions.png")
    print(out / "decisions.png")


if __name__ == "__main__":
    main()
