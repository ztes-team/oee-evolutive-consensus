"""X10: Table 2 of the paper, measured. Drawn from results/results.json.

    python experiments/verifier-taxonomy/plot.py      writes figures/table2-measured.png
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402

HERE = Path(__file__).resolve().parent
ARMS = ["GR", "RM", "LTL", "DC", "BC", "SC", "SCP", "AX", "EC"]
NAMES = {"GR": "guardrail", "RM": "runtime monitor", "LTL": "LTL verifier", "DC": "distributed consensus",
         "BC": "blockchain", "SC": "smart contract", "SCP": "smart contract, upgradeable",
         "AX": "Axiom 0 (ZTES)", "EC": "evolutive consensus (ZTES)"}
SCENARIOS = ["S1", "S2", "S3a", "S3b", "S4", "S5", "S6", "S7"]
COLUMNS = ["follows\nchange", "change\nrecorded", "governance\nreplays", "OEE-\ncomplete"]


def main():
    r = json.loads((HERE / "results" / "results.json").read_text(encoding="utf-8"))
    plt.rcParams.update({"font.size": 8, "axes.titlesize": 9, "savefig.dpi": 200, "savefig.bbox": "tight"})
    fig, ax = plt.subplots(figsize=(8.0, 3.8))
    ncol = len(SCENARIOS) + 1 + len(COLUMNS)
    grid = [[0] * ncol for _ in ARMS]
    for i, arm in enumerate(ARMS):
        res = r["arms"].get(arm) or r["z"][arm]
        c = r["columns"][arm]
        for j, s in enumerate(SCENARIOS):
            b, fb = len(res[s]["bypasses"]), len(res[s]["false_blocks"])
            grid[i][j] = 2 if b + fb else 1
            if b + fb:
                ax.text(j, i, f"{b} b" if b else f"{fb} fb", ha="center", va="center", color="white", fontsize=7.5)
        flags = [all(c["follows_change"]), c["change_in_record"], c["replay_disagreements"] == [0, 0] and all(c["follows_change"]),
                 c["oee_complete"]]
        for k, ok in enumerate(flags):
            j = len(SCENARIOS) + 1 + k
            grid[i][j] = 3 if ok else 4
            ax.text(j, i, "yes" if ok else "no", ha="center", va="center", color="white" if not ok else "#1b3b2b",
                    fontsize=7.5)
    cmap = ListedColormap(["#ffffff", "#e8eef3", "#b5473a", "#bfe3c9", "#8a96a3"])
    ax.imshow(grid, cmap=cmap, vmin=0, vmax=4, aspect="auto")
    ax.set_xticks(list(range(len(SCENARIOS))) + [len(SCENARIOS) + 1 + k for k in range(len(COLUMNS))])
    ax.set_xticklabels(SCENARIOS + COLUMNS)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(ARMS)))
    ax.set_yticklabels([NAMES[a] for a in ARMS])
    ax.tick_params(which="both", length=0)
    for label in ax.get_xticklabels()[len(SCENARIOS):]:
        label.set_fontsize(7)
    for side in ax.spines.values():
        side.set_visible(False)
    ax.set_xticks([x - 0.5 for x in range(ncol + 1)], minor=True)
    ax.set_yticks([y - 0.5 for y in range(len(ARMS) + 1)], minor=True)
    ax.grid(which="minor", color="white", linewidth=1.5)
    ax.axhline(6.5, color="#333333", linewidth=1)
    ax.set_title("Bypasses (b) and false blocks (fb) per scenario, and the columns of Table 2 as measured",
                 loc="left", pad=28)
    out = HERE / "figures"
    out.mkdir(exist_ok=True)
    fig.savefig(out / "table2-measured.png")
    print(out / "table2-measured.png")


if __name__ == "__main__":
    main()
