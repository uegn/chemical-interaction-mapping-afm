"""Build the submission PDF and narrated video locally from frozen results."""
import argparse
import json
import subprocess
import wave

import run  # reproducible import path, Agg and BLAS configuration
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np

from afm.evaluate import contrast
from afm.experiment import load_log, protocol
from afm.figures import BLUE, GOLD, INK, LABELS, SLATE, TEAL, theme
from afm.reference import grid
from afm.report import METHODS, predict, reference
from afm.setup import REAL, RESULTS, ROOT, RUNS, instrument

SUB = ROOT / "submission"
theme()
P = protocol()
G = json.loads((RESULTS / "metrics.json").read_text())["groups"]
REP = json.loads((RESULTS / "replication.json").read_text())["summary"]
STEPS = json.loads((RESULTS / "instrument.json").read_text())["steps"]
HEADINGS = ["Can 300 readings recover chemical contrast?", "Wait for height, not every pixel",
            "The physics model makes the difference", "Knowing when to stop is harder",
            "Can we separate apex and bulk?", "A fresh test at a fixed budget",
            "A simple scan, with a clear limit"]
SOURCE = "Dogan et al.  •  Zenodo 25105350   /   TipVoxel 1.1   /   CoPc on Au(111)"


def value(method, t=15, source="real"):
    return next(c for c in G[source+"/noisy/"+method]["curve"] if c["seconds"] == t)


def example():
    log = load_log(("real", "noisy", 101, "fixed"))[0][:300]
    pred = predict("fixed", log, instrument(REAL), grid(P), P["heights_A"])
    return contrast(reference("real")["total"])*1000, contrast(pred["total"])*1000


def txt(fig, x, y, content, size=12, color=INK, bold=False, **kwargs):
    return fig.text(x, y, content, fontsize=size, color=color, va="top",
                    fontweight="bold" if bold else "normal", linespacing=1.35, **kwargs)


def rule(fig, x, y, w, color="#c8d8dc"):
    fig.add_artist(Line2D([x, x+w], [y, y], color=color, lw=1, transform=fig.transFigure))


def pair(fig, fields, zindex, x, y, width, fontsize):
    side = width*.43
    h = side*fig.get_figwidth()/fig.get_figheight()
    lim = 100 if zindex == 0 else 40
    for i, name in enumerate(("Dense reference", "Fixed • 15 s")):
        left = x + i*width*.53
        ax = fig.add_axes([left, y, side, h])
        im = ax.imshow(fields[i][zindex].reshape(64, 64), cmap="RdBu_r", origin="lower",
                       vmin=-lim, vmax=lim, interpolation="nearest")
        ax.set_axis_off()
        ax.set_title(name, fontsize=fontsize, pad=10)
    bar = fig.colorbar(im, cax=fig.add_axes([x, y-.048, width*.96, .017]), orientation="horizontal",
                       ticks=np.linspace(-lim, lim, 5))
    bar.ax.tick_params(labelsize=fontsize-2)
    bar.set_label(f"Contrast at z = {P['heights_A'][zindex]} Å  (meV)", fontsize=fontsize-1)


def cost_table(fig, x, top, width, row, size):
    cols = [0, .43, .63, .825]
    for frac, name in zip(cols, ("At 15 s", "Reads", "Total", "Contrast")):
        txt(fig, x+width*frac, top, name, size-1, SLATE, True)
    for i, (method, label) in enumerate(zip(METHODS, LABELS)):
        v = value(method)
        h = top-(i+1)*row
        rule(fig, x, h+.012, width)
        data = (label, str(v["n"]), f"{v['total']:.2f}", f"{v['near_contrast']:.2f}")
        for frac, s in zip(cols, data):
            txt(fig, x+width*frac, h, s, size, [SLATE, GOLD, BLUE, TEAL][i], True)


def zoom(ax, size):
    for method, label, color in [("fixed", "Fixed", BLUE), ("adaptive", "Adaptive", TEAL)]:
        pts = G["real/noisy/"+method]["curve"][1:]
        x = np.array([q["seconds"] for q in pts])
        y = np.array([q["near_contrast"] for q in pts])
        sd = np.array([q["near_contrast_sd"] for q in pts])
        ax.fill_between(x, y-sd, y+sd, color=color, alpha=.14, lw=0)
        ax.plot(x, y, "o-", lw=2, label=label, color=color)
    ax.axhline(12.5, ls="--", c=GOLD, lw=1.3)
    ax.annotate("Online stop", (25, value("adaptive", 25)["near_contrast"]),
                xytext=(28,12.94), color=GOLD, fontsize=size, weight="bold",
                arrowprops=dict(arrowstyle="->", color=GOLD))
    ax.tick_params(labelsize=size-1)
    ax.set_xlabel("Simulated time (s)", fontsize=size)
    ax.set_ylabel("Near-contrast RMSE (meV)", fontsize=size)
    ax.set_xticks([10,15,20,25,30,35,40,45])
    ax.legend(fontsize=size, loc="upper right")
    ax.grid(axis="y", alpha=.2)


def slides(fields):
    for i, title in enumerate(HEADINGS, 1):
        fig = plt.figure(figsize=(16, 9), dpi=100)
        fig.add_artist(Rectangle((0, .978), 1, .022, transform=fig.transFigure, fc=TEAL))
        txt(fig, .055, .918, "ML FOR MICROSCOPY    /    CHALLENGE 3.5", 14, TEAL, True)
        txt(fig, .945, .918, f"0{i}   /   07", 14, SLATE, True, ha="right")
        txt(fig, .055, .835, title, 33, INK, True)
        rule(fig, .055, .105, .89)
        txt(fig, .055, .073, SOURCE, 12, SLATE)
        txt(fig, .945, .073, "FM-AFM    /    SIMULATION", 12, TEAL, True, ha="right")

        def lead(number, line, description):
            txt(fig, .055, .638, number, 45, TEAL, True)
            txt(fig, .055, .508, line, 19, INK, True)
            txt(fig, .055, .412, description, 17, SLATE)

        if i == 1:
            lead("15 seconds", "Simulated acquisition time",
                 "One molecule on gold.\nA sparse measurement of the\nbroad interaction pattern.\n\nNot an absolute energy standard.")
            pair(fig, fields, 0, .455, .26, .505, 16)
        elif i == 2:
            lead("35 ms", "Within a constant-height plane",
                 "135 ms for the first point per height.\nThen estimate the settled shift from\nphase and frequency during motion.\n\nOne reset. All dwell time counted.")
            ax = fig.add_axes([.50, .247, .43, .43])
            for name, label, color in [("XY","Lateral",BLUE), ("up","Z up",TEAL), ("down","Z down",GOLD)]:
                d = STEPS[name]
                ax.plot(np.arange(10, 251, 10), np.abs(np.array(d["drive_hz"])-d["target_hz"]),
                        color=color, lw=2.5, label=label)
            ax.axhline(.035, ls="--", color=SLATE, label="0.035 Hz")
            ax.set(yscale="log", ylim=(1e-4, 10))
            ax.set_xlabel("After step (ms)", fontsize=15)
            ax.set_ylabel("Absolute PLL error (Hz)", fontsize=15)
            ax.legend(ncol=2, fontsize=12)
            ax.tick_params(labelsize=13)
        elif i == 3:
            lead("6 of 6", "Noise seeds passed at 15 s",
                 "Targets: 50 meV total error and\n12.5 meV near-contrast error.\n\nNeither conventional scan passed\nby 45 s. No extrapolated speedup.")
            cost_table(fig, .46, .675, .48, .087, 15)
            txt(fig, .46, .208, "Mean RMSE in meV   /   Broad signal and lateral contrast", 13, SLATE)
        elif i == 4:
            lead("0 of 6", "Successful adaptive stops",
                 "The rule stopped at 25 s.\nContrast error rose to 12.62 meV.\n\nA first crossing seen offline is\nnot a reliable stopping rule.")
            zoom(fig.add_axes([.493, .24, .444, .45]), 13)
        elif i == 5:
            lead("2.71 meV", "Synthetic apex RMSE at 15 s",
                 "Bulk: mean energy in four corners.\nApex: residual after subtraction.\n\nThe real scan cannot uniquely\nidentify these components.")
            ax = fig.add_axes([.49, .24, .44, .43])
            for offset, method, color in [(-.18,"fixed",BLUE), (.18,"adaptive",TEAL)]:
                q = value(method, 15, "synthetic")
                bars = ax.bar(np.arange(3)+offset, [q[k] for k in ["apex","bulk","total"]],
                              width=.35, color=color, label=method.capitalize())
                ax.bar_label(bars, fmt="%.2f", padding=4, fontsize=13)
            ax.set_xticks(np.arange(3), labels=["Apex", "Bulk", "Total"])
            ax.set_ylim(0, 17)
            ax.tick_params(labelsize=13)
            ax.set_ylabel("Synthetic RMSE (meV)", fontsize=15)
            ax.legend(fontsize=13, loc="upper left")
        elif i == 6:
            lead("24 of 24", "Passes for each physics design",
                 "New noise seeds. Same surface.\nExact 95% pass-rate interval:\n85.8% to 100% per design.\n\nThe margin is small.")
            ax = fig.add_axes([.497, .245, .435, .43])
            trials = json.loads((RESULTS/"replication.json").read_text())["trials"]
            for method, color in [("fixed", BLUE), ("adaptive", TEAL)]:
                ax.scatter(range(1,25), [q["near_contrast"] for q in trials if q["method"]==method],
                           s=46, color=color, label=method.capitalize())
            ax.axhline(12.5, color=GOLD, ls="--", label="Target")
            ax.set_ylim(12.30, 12.52)
            ax.tick_params(labelsize=12)
            ax.legend(fontsize=12, ncol=3, loc="lower center")
            ax.set_xlabel("Independent noise run", fontsize=15)
            ax.set_ylabel("Contrast RMSE (meV)", fontsize=15)
        else:
            lead("Fixed scan", "Recommended for this volume",
                 "At larger heights the model misses\nweak lateral variation. Pooling it\ncan change near-surface energy\ncontrast by 12.2 meV RMS.")
            pair(fig, fields, 3, .455, .26, .505, 16)
        fig.savefig(RUNS / f"scene-{i}.png", dpi=100)
        plt.close(fig)


def pdf(fields):
    fig = plt.figure(figsize=(8.5, 11))
    txt(fig, .075, .958, "ML FOR MICROSCOPY    /    2026                                         ACTIVE EXPERIMENT    •    3.5", 10, TEAL, True)
    txt(fig, .075, .906, "Chemical contrast in 300 readings", 24, INK, True)
    txt(fig, .075, .851, "Simulated FM-AFM of cobalt phthalocyanine on Au(111)", 13, SLATE)
    rule(fig, .075, .808, .85)
    txt(fig, .075, .786, "At 15 simulated seconds, fixed and adaptive physics-based scans both met our\nenergy and contrast targets in all six primary noise runs. Neither conventional\nscan met both by 45 s. The adaptive stopping rule failed in all six runs.", 11.5, INK, True)
    pair(fig, fields, 0, .078, .554, .396, 9)
    txt(fig, .519, .694, "What the image means", 12, TEAL, True)
    txt(fig, .519, .659, "CoPc, seed 101, 18.9 Å field. The fixed\nscan resolves the broad molecular shape,\nnot every local fluctuation. The dense\nreference uses the same inversion of\nprocessed frequency shifts. It measures\nsampling error, not physical truth.", 10)
    txt(fig, .075, .449, "Matched time   /   Mean RMSE, meV", 12, TEAL, True)
    cost_table(fig, .075, .41, .85, .035, 10)
    txt(fig, .075, .222, "We score total energy at 0, 1, 2, 4 and 8 Å and mean-subtracted contrast at 0, 1 and 2 Å.\nEqual-weight RMSE limits: 50 and 12.5 meV; contrast must also beat a flat map. These are\nour engineering targets, not challenge rules. More readings did not guarantee lower error.", 10)
    txt(fig, .075, .145, "Independent check", 11, TEAL, True)
    txt(fig, .075, .113, "At the same 15 s budget, both methods passed on 24/24 fresh noise seeds (exact 95%\ninterval 85.8–100% each). Fixed: 18.57 meV total, 12.40 meV contrast. This checks noise\nrepeatability on one dataset, not transfer to new samples.", 10)
    with PdfPages(SUB / "summary.pdf", metadata={"Title":"Chemical contrast in 300 readings"}) as pages:
        pages.savefig(fig)
        plt.close(fig)
        fig = plt.figure(figsize=(8.5, 11))
        txt(fig, .075, .958, "METHOD AND VALIDATION                                                                    02    /    02", 10, TEAL, True)
        txt(fig, .075, .904, "What the probe can tell us", 22, INK, True)
        txt(fig, .075, .85, "Each TipVoxel run starts once. We discard the free reading, charge all dwell and add independent\nnoise from the supplied profiles, plus assumed 2 mrad phase noise. We use 135 ms at each new\nheight, then 35 ms laterally with a linearised phase-locked loop estimator. A spatial Gaussian\nprocess maps six low planes. We pool higher readings, adding an exponentially decaying copy\nof lower-plane contrast. Sader–Jarvis integration uses k = 2080 N/m, A = 40 pm, a 30 Å cutoff\nand relative heights. Corner mean defines bulk; the remainder is attributed to the apex.", 10)
        zoom(fig.add_axes([.145, .499, .39, .196]), 8)
        txt(fig, .601, .701, "A failed stop", 12, TEAL, True)
        txt(fig, .601, .666, "The adaptive policy shifted\nreadings toward 2.3 Å. Its error\nproxy passed twice, triggering\na stop at 25 s. Contrast error\nwas 12.62 meV versus 12.20 for\nthe fixed design. Shading shows\none SD across noise seeds.", 10)
        txt(fig, .075, .411, "How certain are the maps?", 12, TEAL, True)
        txt(fig, .075, .376, "Nominal 95% intervals covered 94–97% of reference pixels by height in the fixed 24-seed\nreplication (mean full widths 48–102 meV). At the adaptive stop in the primary study, coverage\nfell to 85–94%. A uniform 5 Å exponential extension of the measured endpoint shifted the\n15 s adaptive energy at z = 0 by −22.6 meV on average, without changing lateral contrast.", 10)
        txt(fig, .075, .28, "A check with known components", 12, TEAL, True)
        txt(fig, .075, .245, "An independent finite-amplitude forward model supplied three exponential terms to TipVoxel.\nAt 15 s, adaptive apex / bulk RMSE was 2.71 / 12.48 meV versus fixed 3.53 / 11.88 meV.\nThe split is not unique on real data. Removing all lateral variation from 5 Å up in the dense\nreference changes near contrast by 12.20 meV RMS. We recommend the fixed scan here.", 10)
        rule(fig, .075, .147, .85)
        txt(fig, .075, .129, "Dogan, Zahl, Altman & Schwarz (2026), Zenodo 10.5281/zenodo.25105350, CC BY-NC 4.0.\nTipVoxel 1.1, yunusedogan/TipVoxel @ 7e78275. Sader & Jarvis (2004), DOI 10.1063/1.1667267.\nWagner, arXiv:1810.04237. Code and protocol: see README.md and protocol.json in the project files.", 8.5, SLATE)
        pages.savefig(fig)
        plt.close(fig)


def video():
    import imageio_ffmpeg
    exe = imageio_ffmpeg.get_ffmpeg_exe()
    items = (SUB/"narration.txt").read_text(encoding="utf-8").strip().splitlines()
    pcm = []
    for i in range(1, len(items)+1):
        with wave.open(str(RUNS/f"voice-{i}.wav")) as file:
            fmt = file.getparams()[:3]
            if pcm and fmt != previous:
                raise ValueError("Inconsistent narration WAV parameters")
            previous = fmt
            pcm.append(file.readframes(file.getnframes()))
    rate = fmt[2]*fmt[0]*fmt[1]
    duration = max(120, int(np.ceil(sum(map(len, pcm))/rate + 2)))
    extra = (duration - sum(map(len, pcm))/rate)/len(pcm)
    boundaries = [0] + [round(sum(map(len,pcm[:i]))/rate + i*extra, 2) for i in range(1, len(pcm)+1)]
    cuts, script = [], ["# Chemical contrast in 300 readings", "",
                        "Two-minute film • Offline synthetic narration (Microsoft Zira).", ""]
    with wave.open(str(RUNS/"voice.wav"), "wb") as output:
        output.setparams((*fmt, 0, "NONE", "not compressed"))
        for i, (words, data, title) in enumerate(zip(items, pcm, HEADINGS, strict=True)):
            dt = boundaries[i+1]-boundaries[i]
            cuts.extend([f"file scene-{i+1}.png", f"duration {dt:.2f}"])
            silence = round(dt*fmt[2])*fmt[0]*fmt[1]-len(data)
            output.writeframes(data+bytes(silence))
            stamp = lambda t: f"{int(t)//60}:{int(t)%60:02}"
            script.extend([f"## {stamp(boundaries[i])}–{stamp(boundaries[i+1])} · {title}",
                           "", "Show: "+VISUALS[i], "", words, ""])
    (SUB/"script.md").write_text("\n".join(script), encoding="utf-8")
    (RUNS/"cuts.txt").write_text("\n".join(cuts+[cuts[-2]])+"\n")
    subprocess.run([exe, "-hide_banner", "-loglevel", "error", "-y", "-f", "concat",
                    "-i", str(RUNS/"cuts.txt"), "-i", str(RUNS/"voice.wav"),
                    "-vf", "fps=20,format=yuv420p", "-c:v", "libx264", "-threads", "4",
                    "-crf", "17", "-preset", "veryfast", "-c:a", "aac", "-b:a", "96k",
                    "-movflags", "+faststart", "-t", str(duration), str(SUB/"overview.mp4")], check=True)


VISUALS = ["Closest-plane reference and fixed scan on the same colour scale.",
           "XY and Z step responses with the 0.035 Hz settling band.",
           "Four-way error table at matched time and reading counts.",
           "Zoom on the adaptive stop and fixed design against the contrast limit.",
           "Independent synthetic apex, bulk and total errors.",
           "Paired errors on 24 new seeds against the predeclared target.",
           "Dense versus reconstructed contrast at 4 Å."]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", action="store_true", help="Requires WAVs from submission/voice.ps1")
    opts = parser.parse_args()
    images = example()
    pdf(images)
    slides(images)
    if opts.video:
        video()
