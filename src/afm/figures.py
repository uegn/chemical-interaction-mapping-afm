"""Rebuild manuscript figures solely from the benchmark logs and evaluator."""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

from .evaluate import contrast
from .experiment import load_log, protocol
from .reconstruct import LEVELS
from .reference import grid
from .report import METHODS, predict, reference
from .setup import REAL, RESULTS, RUNS, instrument

INK = "#102d40"
TEAL = "#00796a"
SLATE = "#51677c"
GOLD = "#b55319"
BLUE = "#375bc0"
COLORS = [SLATE, GOLD, BLUE, TEAL]
LABELS = ["Settled raster", "Uniform", "Fixed physics", "Adaptive"]
MARKERS = ["s", "^", "D", "o"]


def theme():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                         "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": "#b1bfc7",
                         "axes.spines.top": False, "axes.spines.right": False,
                         "xtick.color": SLATE, "ytick.color": SLATE, "axes.titleweight": "bold",
                         "axes.titlecolor": INK, "axes.titlesize": 12, "legend.frameon": False,
                         "figure.facecolor": "white", "savefig.facecolor": "white"})


def heading(fig, title, detail):
    fig.text(.055, .951, title, fontsize=19, weight="bold", va="top")
    fig.text(.055, .889, detail, fontsize=10.5, color=SLATE, va="top")


def finish(fig, name):
    fig.savefig(RESULTS / (name + ".png"), dpi=155)
    plt.close(fig)


def curves(groups):
    fig, axes = plt.subplots(2, 2, figsize=(12.4, 8.1))
    heading(fig, "Energy and chemical contrast at equal cost",
            "CoPc on Au(111)   /   Noisy TipVoxel scans   /   Six seeds   /   Mean ± one run SD   /   Lower is better")
    fig.subplots_adjust(top=.75, left=.10, right=.96, bottom=.11, hspace=.44, wspace=.23)
    for row, (metric, ylabel, target) in enumerate([
            ("total", "Total U · RMSE (meV)", 50), ("near_contrast", "Near contrast · RMSE (meV)", 12.5)]):
        for col, (cost, xlabel) in enumerate([("seconds", "Simulated seconds"), ("n", "Readings")]):
            ax = axes[row, col]
            for idx, method in enumerate(METHODS):
                points = groups["real/noisy/"+method]["curve"]
                x = np.array([v[cost] for v in points])
                y = np.array([v[metric] for v in points])
                std = np.array([v[metric+"_sd"] for v in points])
                ax.fill_between(x, np.maximum(y-std, 1), y+std, color=COLORS[idx], alpha=.10, lw=0)
                ax.plot(x, y, color=COLORS[idx], marker=MARKERS[idx], markersize=6 if idx != 2 else 7,
                        lw=2, label=LABELS[idx], markerfacecolor="white" if idx == 2 else COLORS[idx])
            ax.axhline(target, color="#9e446b", lw=1.3, ls="--")
            ax.set(xlabel=xlabel, ylabel=ylabel, yscale="log")
            ax.set_xticks([5, 15, 25, 35, 45] if not col else [100, 300, 500, 700, 900])
            ax.set_yticks([10, 20, 50, 100, 200] if row == 0 else [10, 12.5, 20, 50, 100, 200],
                          labels=["10", "20", "50", "100", "200"] if row == 0
                          else ["10", "12.5", "20", "50", "100", "200"])
            ax.set_ylim(bottom=6 if row == 0 else 9)
            ax.minorticks_off()
            ax.grid(axis="y", alpha=.23)
    h, l = axes[0, 0].get_legend_handles_labels()
    fig.legend(h+[Line2D([], [], ls="--", color="#9e446b")], l+["Target"], loc="upper center",
               bbox_to_anchor=(.5, .845), ncol=5)
    fig.text(.055, .022, "Common checkpoints: 15 / 30 / 45 s and 100 / 200 / 300 readings. Curves continue past online stops. Logarithmic error axes.",
             color=SLATE, fontsize=9.5)
    finish(fig, "cost")


def tile(ax, values, cmap, lim):
    side = int(np.sqrt(values.size))
    im = ax.imshow(values.reshape(side, side), origin="lower", extent=(.35, 19.55, .35, 19.55),
                   cmap=cmap, vmin=lim[0], vmax=lim[1], interpolation="nearest")
    ax.set_xticks([1, 10, 19])
    ax.set_yticks([1, 10, 19])
    ax.tick_params(labelsize=8, length=2, pad=2)
    return im


def maps(log, estimate, dense, heights, seed, *, fixed=False):
    n, t = len(log), log[-1].seconds
    fig, axes = plt.subplots(3, 5, figsize=(13.0, 9.7))
    label = "Fixed physics" if fixed else "Adaptive online stop"
    heading(fig, "What the sparse scan reconstructs",
            f"CoPc on Au(111)   /   {label}   /   Seed {seed}   /   {n} readings in {t:.0f} s   /   Coordinates in Å")
    fig.subplots_adjust(top=.80, left=.083, right=.98, bottom=.071, hspace=.42, wspace=.32)
    for i, z in enumerate(heights[:3]):
        u = estimate["total"][i]*1000
        ref = dense[i]*1000
        lim = (min(ref.min(), u.min()), max(ref.max(), u.max()))
        fields = [ref, u, estimate["apex"][i]*1000, estimate["bulk"][i]*1000, estimate["sd"][i]*1960]
        for j, (a, title) in enumerate(zip(fields, ["Dense reference", "Total U", "Apex residual", "Bulk reference", "95% half-width"])):
            ax = axes[i, j]
            if i == 0:
                ax.set_title(title, pad=12, fontsize=11)
            if j == 0:
                ax.set_ylabel(f"z = {z} Å\nY (Å)", weight="bold", fontsize=10)
            limits = lim if j in (0, 1, 3) else ((-105, 15) if j == 2 else (0, 70))
            im = tile(ax, a, ("viridis" if j in (0, 1, 3) else "magma" if j == 2 else "cividis"), limits)
            if j == 3:
                ax.text(.5, .5, f"{a.mean():.1f} meV", transform=ax.transAxes, ha="center",
                        va="center", bbox=dict(fc="white", ec="none", alpha=.90, pad=5))
            bar = fig.colorbar(im, ax=ax, orientation="horizontal", fraction=.052, pad=.14, aspect=26)
            bar.ax.tick_params(labelsize=8, length=2)
    fig.text(.055, .017, "All colour scales in meV. Dense, total and bulk share limits within a row. Bulk is constant by construction. X increases to the right.", color=SLATE)
    finish(fig, "fixed" if fixed else "maps")


def residuals(estimate, dense, heights, seed):
    fig, axes = plt.subplots(2, 3, figsize=(11, 7.7))
    heading(fig, "Where the contrast model breaks down",
            f"Same-height means removed   /   Adaptive stop, seed {seed}   /   Signed contrast in meV   /   XY in Å")
    fig.subplots_adjust(top=.78, left=.10, right=.88, bottom=.085, hspace=.24, wspace=.16)
    for i, j in enumerate([0, 3]):
        a = contrast(dense)[j]*1000
        b = contrast(estimate["total"])[j]*1000
        limit = np.ceil(np.max(np.abs(a))/5)*5
        for k, v in enumerate([a, b, b-a]):
            ax = axes[i, k]
            if not i:
                ax.set_title(["Dense contrast", "Estimated contrast", "Estimate − dense"][k], pad=10)
            im = tile(ax, v, "RdBu_r", (-limit, limit))
        axes[i, 0].set_ylabel(f"z = {heights[j]} Å", weight="bold")
        fig.colorbar(im, ax=list(axes[i]), fraction=.033, pad=.025, label="meV")
    fig.text(.055, .025, "Each row uses a common symmetric scale. Weak structure at larger z is largely missed.", color=SLATE)
    finish(fig, "contrast")


def sampling(log, fixed):
    fig, axes = plt.subplots(1, 3, figsize=(12.7, 5.7), gridspec_kw={"width_ratios":[1, 1, 1.2]})
    fig.text(.055, .93, "Where the instrument spent its readings", fontsize=19, weight="bold")
    fig.text(.055, .86, f"CoPc on Au(111)   /   Online stop: {len(log)} readings   /   Colour indicates acquisition order in simulated seconds", color=SLATE)
    fig.subplots_adjust(top=.74, left=.064, right=.96, bottom=.17, wspace=.37)
    for ax, level in zip(axes[:2], [0, 2.3]):
        plane = [r for r in log if r.z == level]
        sc = ax.scatter([r.x for r in plane], [r.y for r in plane], c=[r.seconds for r in plane],
                        s=37, cmap="viridis", vmin=0, vmax=log[-1].seconds)
        ax.set(xlim=(0,20), ylim=(0,20), xlabel="X (Å)", ylabel="Y (Å)", aspect="equal")
        ax.set_title(f"z = {level} Å   ·   {len(plane)} sites")
    fig.colorbar(sc, cax=fig.add_axes([.106, .068, .388, .021]), orientation="horizontal")
    ax = axes[-1]
    for i, (source, label, color) in enumerate([(fixed, "Fixed", BLUE), (log, "Adaptive", TEAL)]):
        counts = [sum(r.z == z for r in source) for z in LEVELS]
        ax.barh(np.arange(len(LEVELS)) + (i-.5)*.4, counts, height=.38, label=label, color=color)
    ax.set_yticks(np.arange(len(LEVELS)), labels=[f"{z:g}" for z in LEVELS])
    ax.invert_yaxis()
    ax.set(xlabel="Readings per height", ylabel="z (Å)")
    ax.legend(loc="lower right")
    ax.set_title("Equal-time allocation")
    finish(fig, "sampling")


def render(groups):
    theme()
    p = protocol()
    seed = p["held_out_seeds"][0]
    log, decisions = load_log(("real", "noisy", seed, "adaptive"))
    n = next((d["packet"]*p["packet_count"] for d in decisions if d["stop"]), len(log))
    log = log[:n]
    fixed = load_log(("real", "noisy", seed, "fixed"))[0]
    xy = grid(p)
    dense = reference("real")["total"]
    heights = p["heights_A"]
    est = predict("adaptive", log, instrument(REAL), xy, heights)
    np.savez_compressed(RUNS / "example.npz", xy_A=xy, heights_A=heights, dense_eV=dense,
                        **{k+"_eV": est[k] for k in ("total", "bulk", "apex", "sd")})
    curves(groups)
    maps(log, est, dense, heights, seed)
    residuals(est, dense, heights, seed)
    sampling(log, fixed[:n])
    recommended = fixed[:300]
    maps(recommended, predict("fixed", recommended, instrument(REAL), xy, heights),
         dense, heights, seed, fixed=True)
