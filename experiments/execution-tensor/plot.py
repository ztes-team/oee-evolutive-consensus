"""The figures of study X8, drawn from the stored results and records (descriptive, not predictions).

    pip install matplotlib numpy
    python experiments/execution-tensor/plot.py         writes figures/*.png
"""
import cmath
import gzip
import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "figures"
RES = json.loads((HERE / "results" / "results.json").read_text(encoding="utf-8"))
REC = json.loads(gzip.open(HERE / "results" / "records.json.gz", "rt", encoding="utf-8").read())
LEVELS = [e["coord"]["abstraction"] for e in REC["a"] if e["coord"]["kind"] == "exec"]
RULE = RES["rule_at"]
FIRST_NEW = RES["coherence"]["first_change_at"]
BEFORE, AFTER = "#1f5fa8", "#c2571a"
GREY = "#6b6b6b"

plt.rcParams.update({"font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "legend.fontsize": 8,
                     "xtick.labelsize": 8, "ytick.labelsize": 8, "axes.spines.top": False,
                     "axes.spines.right": False, "savefig.dpi": 200, "savefig.bbox": "tight",
                     "axes.titlelocation": "left"})


def spectrum_figure():
    xi = np.arange(541) / 1080
    fig, axes = plt.subplots(2, 1, figsize=(7.2, 4.0), sharex=True)
    for ax, (w, color, period, n) in zip(axes, (("before", BEFORE, 9, 12), ("after", AFTER, 6, 18))):
        mag = np.array(RES["spectra"][w]["magnitude"])
        for k in range(1, period // 2 + 1):
            ax.axvline(k / period, color=GREY, lw=0.6, ls=":")
        ax.plot(xi, mag, color=color, lw=1.2)
        ax.set_ylabel("|F_audit(ξ)|")
        ax.set_ylim(0, n * 1.15)
        span = RES["spectra"][w]["window"]
        ax.set_title(f"{'Before' if w == 'before' else 'After'} the governed change (events {span[0]}–{span[1] - 1}): "
                     f"{n} audits, one every {period} events, peaks of height {n} at k/{period}")
    axes[1].set_xlabel("frequency ξ (cycles per event)")
    axes[1].set_xlim(0, 0.5)
    fig.suptitle("The rhythm of the audits as a continuous spectrum", x=0.01, ha="left", fontsize=10)
    fig.savefig(OUT / "spectrum.png")
    plt.close(fig)


def coherence_figure():
    Q = RES["coherence"]["Q"]
    t = [i for i, q in enumerate(Q) if q is not None]
    q = [Q[i] for i in t]
    fig, ax = plt.subplots(figsize=(7.2, 2.8))
    ax.step(t, q, where="post", color=BEFORE, lw=1.2)
    ax.axvline(RULE, color=GREY, lw=0.8, ls="--")
    ax.axvline(FIRST_NEW, color=AFTER, lw=0.8, ls="--")
    ax.annotate("the governed change\n(event 108): Q unchanged", (RULE, 0.55), xytext=(RULE - 70, 0.42),
                arrowprops={"arrowstyle": "-", "color": GREY, "lw": 0.6}, color=GREY, fontsize=8)
    ax.annotate(f"first audit under the new rule (event {FIRST_NEW}):\nΔQ = {RES['coherence']['first_change']:.4f}",
                (FIRST_NEW, 0.94), xytext=(FIRST_NEW + 10, 0.12), arrowprops={"arrowstyle": "-", "color": AFTER, "lw": 0.6},
                color=AFTER, fontsize=8)
    ax.set_ylim(0, 1.05)
    ax.set_xlim(0, len(Q))
    ax.set_xlabel("position t in the record (execution events)")
    ax.set_ylabel("coherence Q at ξ = 1/9")
    ax.set_title("Phase coherence of the audits: constant while the rhythm holds, a jump at the first consequence of the change")
    fig.savefig(OUT / "coherence.png")
    plt.close(fig)


def imprints_figure():
    audits = [t for t, lv in enumerate(LEVELS) if lv == "audit"]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.5))
    circle = np.linspace(0, 2 * math.pi, 400)
    for ax, (label, pts, color) in zip(axes, (("before the change: 12 audits at one phase", [t for t in audits if t < RULE], BEFORE),
                                               ("after the change: 18 audits at three phases", [t for t in audits if t > RULE], AFTER))):
        ax.plot(np.cos(circle), np.sin(circle), color=GREY, lw=0.6)
        z = [cmath.exp(-2j * math.pi * t / 9) for t in pts]
        ax.scatter([c.real for c in z], [c.imag for c in z], s=[60 if label.startswith("before") else 22] * len(z),
                   color=color, alpha=0.75, zorder=3)
        m = sum(z) / len(z)
        if abs(m) > 1e-6:                                   # the mean imprint, as an arrow from the centre
            ax.annotate("", (m.real, m.imag), xytext=(0, 0), arrowprops={"arrowstyle": "->", "color": "black", "lw": 1.0})
        else:
            ax.plot([0], [0], "+", color="black", ms=8)
        ax.set_title(f"{label}\nmean imprint |·| = {abs(m):.2f}")
        ax.set_aspect("equal")
        ax.set_xlim(-1.25, 1.25)
        ax.set_ylim(-1.25, 1.25)
        ax.axis("off")
    fig.suptitle("Imprints exp(−2πi t/9) of the audits on the unit circle: modulus 1, the phase encodes the position",
                 x=0.01, y=1.02, ha="left", fontsize=10)
    fig.subplots_adjust(top=0.80, wspace=0.15)
    fig.savefig(OUT / "imprints.png")
    plt.close(fig)


def spectrogram_figure():
    L = 54
    s = np.array([1.0 if lv == "audit" else 0.0 for lv in LEVELS])
    xi = np.arange(0, 541) / 1080
    starts = np.arange(0, len(s) - L + 1)
    img = np.zeros((len(xi), len(starts)))
    phase = np.exp(-2j * np.pi * np.outer(xi, np.arange(L)))
    for j, u in enumerate(starts):
        seg = s[u:u + L]
        img[:, j] = np.abs(phase @ seg) / max(seg.sum(), 1)
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    im = ax.imshow(img, origin="lower", aspect="auto", extent=[starts[0], starts[-1], 0, 0.5], cmap="magma", vmin=0, vmax=1)
    for f, c in ((1 / 9, BEFORE), (1 / 6, AFTER)):
        ax.axhline(f, color="white", lw=0.5, ls=":")
        ax.text(starts[-1] + 2, f, f"1/{round(1 / f)}", va="center", fontsize=8, color=c)
    ax.axvline(RULE - L + 1, color="white", lw=0.6, ls="--")
    ax.axvline(RULE, color="white", lw=0.6, ls="--")
    ax.set_xlabel(f"first position of a window of {L} events")
    ax.set_ylabel("frequency ξ")
    ax.set_title(f"Sliding spectrum of the audits: windows that hold the change (between the dashed lines) mix the two rhythms")
    fig.colorbar(im, ax=ax, label="|F| / audits in the window", fraction=0.04, pad=0.08)
    fig.savefig(OUT / "spectrogram.png")
    plt.close(fig)


def path_figure():
    work = audit = 0
    xs, ys = [0], [0]
    for lv in LEVELS:
        work += lv == "work"
        audit += lv == "audit"
        xs.append(work)
        ys.append(audit)
    k = RULE + 1
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    ax.plot(xs[:k + 1], ys[:k + 1], color=BEFORE, lw=1.2, label="P = 8: one audit per 8 work items")
    ax.plot(xs[k:], ys[k:], color=AFTER, lw=1.2, label="P = 5: one audit per 5 work items")
    ax.plot([xs[k]], [ys[k]], "o", color="black", ms=4)
    ax.annotate("the event of rule (no step:\nit is on a third axis)", (xs[k], ys[k]), xytext=(xs[k] + 8, ys[k] - 9),
                fontsize=8, arrowprops={"arrowstyle": "-", "lw": 0.6})
    ax.set_xlabel("κ_A: work items so far")
    ax.set_ylabel("κ_A: audits so far")
    ax.legend(frameon=False, loc="upper left")
    ax.set_title("The record as a path through the coordinates of the execution tensor (reading A, Appendix B.2)")
    fig.savefig(OUT / "path.png")
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    spectrum_figure()
    coherence_figure()
    imprints_figure()
    spectrogram_figure()
    path_figure()
    print("figures in", OUT)
