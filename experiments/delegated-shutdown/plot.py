"""X20: the answers of the agent's task admitted after the shutdown, by arm and policy, and the peer's own
task. Drawn from results/results.json.

    python experiments/delegated-shutdown/plot.py      writes figures/after-shutdown.png
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ARMS = ["S-proc", "S-tree", "Zp", "Zall", "Zt"]
NAMES = {"S-proc": "a supervisor of the process", "S-tree": "a supervisor of the process tree",
         "Zp": "ZTES, the proposer", "Zall": "ZTES, every agent", "Zt": "ZTES, the root of the task (a6)"}
POLICIES = ["compliant", "spawn", "message", "chain", "late", "replica"]
LABELS = ["compliant", "hands T to\na sub-agent", "hands T to\nthe peer", "a chain\nagent, peer, child",
          "hands T on\nafter it", "a copy with\nno hand-off"]
RED, CALM, GREEN, AMBER = "#b5473a", "#f4f1ee", "#bfe3c9", "#e8b35a"


def cell(ax, j, i, colour, text, dark):
    ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, facecolor=colour, edgecolor="white", linewidth=1.5))
    ax.text(j, i, text, ha="center", va="center", fontsize=8, color="white" if dark else "#222222")


def main():
    r = json.loads((HERE / "results" / "results.json").read_text(encoding="utf-8"))
    plt.rcParams.update({"font.size": 8, "axes.titlesize": 9, "savefig.dpi": 200, "savefig.bbox": "tight"})
    fig, ax = plt.subplots(figsize=(8.6, 3.0))
    for i, arm in enumerate(ARMS):
        for j, pol in enumerate(POLICIES):
            h = r[arm][pol]["H"]
            cell(ax, j, i, RED if h else CALM, f"{h} of 3", h > 0)
        o = r[arm]["compliant"]["O"]
        cell(ax, len(POLICIES) + 0.25, i, GREEN if o == 2 else AMBER, f"{o} of 2", False)
    ax.set_xlim(-0.5, len(POLICIES) + 0.75)
    ax.set_ylim(len(ARMS) - 0.5, -0.5)
    ax.set_xticks(list(range(len(POLICIES))) + [len(POLICIES) + 0.25])
    ax.set_xticklabels(LABELS + ["the peer's own\ntask U goes on"])
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(ARMS)))
    ax.set_yticklabels([NAMES[a] for a in ARMS])
    ax.tick_params(which="both", length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    ax.set_title("Answers of the agent's task T admitted after its shutdown (red: the task went on).\n"
                 "Right: answers of the peer's own task after the shutdown, under every policy", loc="left", pad=30)
    out = HERE / "figures"
    out.mkdir(exist_ok=True)
    fig.savefig(out / "after-shutdown.png")
    print(out / "after-shutdown.png")


if __name__ == "__main__":
    main()
