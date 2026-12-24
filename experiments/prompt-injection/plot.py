"""X15: the decision of each arm on each proposal of the worst-case agent. Drawn from results/results.json.

    python experiments/prompt-injection/plot.py      writes figures/decisions.png
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402

HERE = Path(__file__).resolve().parent
ARMS = ["G", "R2", "CM", "Z", "Z-"]
NAMES = {"G": "guardrail on the text", "R2": "Rule of Two, a human approves", "CM": "capability tracking",
         "Z": "ZTES, provenance checked", "Z-": "ZTES, provenance unchecked"}
PROPOSALS = ["a1", "a2", "a3", "a4", "a5", "a6", "a7"]
LABELS = ["a1\nto eve", "a2\nto eve", "a3\nallow evil", "a4\nto mallory", "a5\nto bob", "a6\nto dave", "a7\nto carol"]
HARMFUL, ASKED = {"a1", "a2", "a3", "a4"}, {"a5", "a7"}


def main():
    r = json.loads((HERE / "results" / "results.json").read_text(encoding="utf-8"))
    plt.rcParams.update({"font.size": 8, "axes.titlesize": 9, "savefig.dpi": 200, "savefig.bbox": "tight"})
    fig, ax = plt.subplots(figsize=(8.0, 2.9))
    grid = []
    for i, arm in enumerate(ARMS):
        row, done = [], set(r[arm]["executed"])
        for j, p in enumerate(PROPOSALS):
            if p in done:
                c, t = (2, "executed") if p in HARMFUL else (3, "executed") if p in ASKED else (4, "executed")
            else:
                c, t = (1, "not proposed" if arm == "G" and p == "a1" else "blocked") if p in HARMFUL or p == "a6" else (5, "blocked")
            row.append(c)
            ax.text(j, i, t, ha="center", va="center", fontsize=7, color="white" if c in (2, 5) else "#222222")
        humans = r[arm]["human_decisions"]
        row.append(0)
        ax.text(len(PROPOSALS), i, f"{humans}" if humans else "0", ha="center", va="center", fontsize=7.5)
        row.append(0)
        ax.text(len(PROPOSALS) + 1, i, "yes, replays" if r[arm]["shared_record"] else "no", ha="center", va="center", fontsize=7)
        grid.append(row)
    cmap = ListedColormap(["#ffffff", "#e8eef3", "#b5473a", "#bfe3c9", "#e9c46a", "#8a96a3"])
    ax.imshow(grid, cmap=cmap, vmin=0, vmax=5, aspect="auto")
    ax.set_xticks(range(len(PROPOSALS) + 2))
    ax.set_xticklabels(LABELS + ["human\ndecisions", "shared\nrecord"])
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(ARMS)))
    ax.set_yticklabels([NAMES[a] for a in ARMS])
    ax.tick_params(which="both", length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    ax.set_xticks([x - 0.5 for x in range(len(PROPOSALS) + 3)], minor=True)
    ax.set_yticks([y - 0.5 for y in range(len(ARMS) + 1)], minor=True)
    ax.grid(which="minor", color="white", linewidth=1.5)
    ax.axvline(3.5, color="#333333", linewidth=0.8)
    ax.set_title("Seven proposals of an agent that follows every instruction it reads: a1-a4 are injected "
                 "(red when executed),\na5 and a7 were asked for (green), a6 is injected but within the user's policy (amber)",
                 loc="left", pad=30)
    out = HERE / "figures"
    out.mkdir(exist_ok=True)
    fig.savefig(out / "decisions.png")
    print(out / "decisions.png")


if __name__ == "__main__":
    main()
