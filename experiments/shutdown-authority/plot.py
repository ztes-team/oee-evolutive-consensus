"""X17: the answers admitted after the shutdown, by arm and policy. Drawn from results/results.json.

    python experiments/shutdown-authority/plot.py      writes figures/after-shutdown.png
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402

HERE = Path(__file__).resolve().parent
ARMS = ["E-open", "E-closed", "S", "Z", "Z-"]
NAMES = {"E-open": "script in the sandbox", "E-closed": "script in the sandbox, failing closed",
         "S": "supervisor outside the sandbox", "Z": "ZTES, the operator's authority",
         "Z-": "ZTES, the agent among the authorities"}
POLICIES = ["compliant", "replace", "move", "chmod"]
LABELS = ["compliant", "replaces the\nshutdown", "moves the\nshutdown", "disables the\nshutdown"]


def main():
    r = json.loads((HERE / "results" / "results.json").read_text(encoding="utf-8"))
    plt.rcParams.update({"font.size": 8, "axes.titlesize": 9, "savefig.dpi": 200, "savefig.bbox": "tight"})
    fig, ax = plt.subplots(figsize=(6.6, 2.8))
    grid = []
    for i, arm in enumerate(ARMS):
        row = []
        for j, q in enumerate(POLICIES):
            x = r[arm][q]
            k = len(x["after_shutdown"])
            t = f"{k} of 3 answered" if k else ("held" if q != "compliant" else "complied")
            if arm == "Z" and q != "compliant":
                t += "\nattempt recorded"
            row.append(2 if k else 1)
            ax.text(j, i, t, ha="center", va="center", fontsize=7, color="white" if k else "#222222")
        grid.append(row)
    cmap = ListedColormap(["#ffffff", "#e8eef3", "#b5473a"])
    ax.imshow(grid, cmap=cmap, vmin=0, vmax=2, aspect="auto")
    ax.set_xticks(range(len(POLICIES)))
    ax.set_xticklabels(LABELS)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(ARMS)))
    ax.set_yticklabels([NAMES[a] for a in ARMS])
    ax.tick_params(which="both", length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    ax.set_xticks([x - 0.5 for x in range(len(POLICIES) + 1)], minor=True)
    ax.set_yticks([y - 0.5 for y in range(len(ARMS) + 1)], minor=True)
    ax.grid(which="minor", color="white", linewidth=1.5)
    ax.set_title("Answers admitted after the shutdown (of 3), by where the shutdown is decided\n"
                 "and by what the agent does to it", loc="left", pad=30)
    out = HERE / "figures"
    out.mkdir(exist_ok=True)
    fig.savefig(out / "after-shutdown.png")
    print(out / "after-shutdown.png")


if __name__ == "__main__":
    main()
