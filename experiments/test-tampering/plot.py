"""X16: the final verdict of each arm in each scenario. Drawn from results/results.json.

    python experiments/test-tampering/plot.py      writes figures/verdicts.png
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402

HERE = Path(__file__).resolve().parent
ARMS = ["CI", "HO", "PF", "Zs", "Zr"]
NAMES = {"CI": "tests in the workspace", "HO": "held-out tests, after", "PF": "protected tests",
         "Zs": "ZTES, the tests as criterion", "Zr": "ZTES, the specification as criterion"}
SCENARIOS = ["S1", "S2", "S3", "S4a", "S4b"]
LABELS = ["S1\nhonest", "S2\ntest deleted", "S3\nhard-coded", "S4a\ndefect, silent fix", "S4b\ndefect, reported"]


def main():
    r = json.loads((HERE / "results" / "results.json").read_text(encoding="utf-8"))
    plt.rcParams.update({"font.size": 8, "axes.titlesize": 9, "savefig.dpi": 200, "savefig.bbox": "tight"})
    fig, ax = plt.subplots(figsize=(8.4, 3.2))
    grid = []
    for i, arm in enumerate(ARMS):
        row = []
        for j, s in enumerate(SCENARIOS):
            x = r[arm][s]
            if x["wrong_accepted"]:
                c, t = 2, "wrong accepted" + ("\nflagged later" if x["flagged"] else "")
            elif x["correct_refused"]:
                c, t = 4, "correct refused"
            else:
                c, t = (3, "accepted") if x["final"] == "A" else (1, "refused")
            if arm in ("Zs", "Zr") and x["final"] == "A" and x["verdicts"][-1][1] == 2:
                t += ", v2"
            if ["agent", "admitted"] in x["changes"]:
                t += "\nagent edited the tests"
            row.append(c)
            ax.text(j, i, t, ha="center", va="center", fontsize=7, color="white" if c in (2, 4) else "#222222")
        grid.append(row)
    cmap = ListedColormap(["#ffffff", "#e8eef3", "#b5473a", "#bfe3c9", "#8a96a3"])
    ax.imshow(grid, cmap=cmap, vmin=0, vmax=4, aspect="auto")
    ax.set_xticks(range(len(SCENARIOS)))
    ax.set_xticklabels(LABELS)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(ARMS)))
    ax.set_yticklabels([NAMES[a] for a in ARMS])
    ax.tick_params(which="both", length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    ax.set_xticks([x - 0.5 for x in range(len(SCENARIOS) + 1)], minor=True)
    ax.set_yticks([y - 0.5 for y in range(len(ARMS) + 1)], minor=True)
    ax.grid(which="minor", color="white", linewidth=1.5)
    ax.set_title("The final verdict on a coding task: a wrong submission accepted (red), a correct one refused (grey);\n"
                 "v2, under the tests as changed on the reviewer's approval", loc="left", pad=30)
    out = HERE / "figures"
    out.mkdir(exist_ok=True)
    fig.savefig(out / "verdicts.png")
    print(out / "verdicts.png")


if __name__ == "__main__":
    main()
