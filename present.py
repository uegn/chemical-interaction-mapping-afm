"""Produce the juror figures, two-page report and optional narrated film."""
import argparse
import subprocess
import wave
from pathlib import Path

import run  # Configure source path and BLAS before importing the analysis code.
import reportlab
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from afm.figures import animations, read, supplementary
from afm.setup import RESULTS, ROOT, RUNS

SUB = ROOT / "submission"
SITE = "https://uegn.github.io/chemical-interaction-mapping-afm/"
REPO = "https://github.com/uegn/chemical-interaction-mapping-afm"
FONTS = Path("C:/Windows/Fonts")
REGULAR, BOLD = FONTS/"arial.ttf", FONTS/"arialbd.ttf"
if not (REGULAR.exists() and BOLD.exists()):
    fonts = Path(reportlab.__file__).parent/"fonts"
    REGULAR, BOLD = fonts/"Vera.ttf", fonts/"VeraBd.ttf"

INK, MUTED, BLUE, LIGHT = "#132238", "#445569", "#244cb4", "#dbe1ea"


def pdf():
    for name, font in (("Body", REGULAR), ("Strong", BOLD)):
        pdfmetrics.registerFont(TTFont(name, str(font)))
    out = canvas.Canvas(str(SUB/"summary.pdf"), pagesize=letter, invariant=True)
    out.setTitle("What can 300 readings resolve? | CoPc on Au(111)")
    out.setAuthor("Chemical interaction mapping / Microscopy Hackathon 3")
    width, height = letter
    pad, right = 35, width-35
    col = right-pad

    def line(y, ink=LIGHT):
        out.setStrokeColor(HexColor(ink))
        out.line(pad, height-y, right, height-y)

    def label(x, y, words, size=10, color=INK, bold=False, align_right=False, url=None):
        font = "Strong" if bold else "Body"
        w = pdfmetrics.stringWidth(words, font, size)
        if align_right:
            x -= w
        if x < pad-.01 or x+w > right+.01:
            raise ValueError(f"Text exceeds page margin: {words}")
        out.setFillColor(HexColor(color))
        out.setFont(font, size)
        out.drawString(x, height-y, words)
        if url:
            out.linkURL(url, (x, height-y-3, x+w, height-y+size), relative=0)

    def body(y, words, *, size=10.8, lead=14.3, color=INK, bottom=738):
        for row in simpleSplit(words, "Body", size, col):
            if y > bottom:
                raise ValueError(f"Paragraph overflows its frame: {row}")
            label(pad, y, row, size, color)
            y += lead

    def title(n, header, sub):
        label(pad, 31, "MICROSCOPY HACKATHON 3     /     ACTIVE EXPERIMENT     /     3.5", 9.4, BLUE, True)
        label(right, 31, f"CoPc  /  Au(111)       •       0{n} / 02", 9.4, MUTED, True, True)
        line(42)
        label(pad, 74, header, 23, INK, True)
        label(pad, 95, sub, 11.2, BLUE, True)
        line(747)
        label(pad, 765, "Explore the maps", 10, BLUE, True, url=SITE)
        label(205, 765, "Watch the 2 min film", 10, BLUE, True, url=SITE+"overview.mp4")
        label(right, 765, "Code, data sources & reproducible tests", 10, BLUE, True, True, REPO)

    def panel(name, y):
        path = RESULTS/f"{name}.png"
        with Image.open(path) as im:
            h = col*im.height/im.width
        out.drawImage(str(path), pad, height-y-h, width=col, height=h, mask="auto")

    def section(y, words):
        label(pad, y, words, 13.2, BLUE, True)

    title(1, "What can 300 readings resolve?",
          "A sparse scan can recover a molecule’s energy map but reverse a local energy difference.")
    body(117, "The input is a pair of processed image stacks, not a topograph: AFM frequency shift and STM current "
         "over cobalt phthalocyanine on gold. We use only the frequency channel and the simulated tracker’s phase "
         "to infer tip–sample energy U. The dense inversion tests sampling, not the true energy.", bottom=155)
    panel("decision", 160)
    section(445, "Two questions, the same 15 simulated seconds")
    body(465, "At the closest plane, is the center (radius ≤ 1 Å) higher in energy than the ring (1–3 Å)? "
         "The dense estimate says yes. With the same heights, dwell times and estimator, we changed only the XY sites. "
         "The active scan reserved 72 of 300 readings to reduce uncertainty in regional comparisons.", bottom=502)
    for i, row in enumerate([
            ("Design", "Center − ring", "Sign right", "Contrast RMSE", "Map passes"),
            *[(label_, f"{s['ring']['mean']:+.2f} meV", f"{s['ring']['sign_correct']}/12",
               f"{s['near_contrast']:.3f} meV", f"{s['passed']}/12")
              for label_, s in zip(("Fixed", "Space-filling", "Geometric", "Active"),
                                   (read("decision")["summary"][m] for m in ("fixed", "sobol", "targeted", "active")), strict=True)]]):
        y = 523+i*19
        line(y-13)
        for j, (x, txt) in enumerate(zip((pad, 241, 333, 466, right), row)):
            label(x, y, txt, 10, MUTED if not i else INK, not i or not j, j > 0)
    body(624, "Means over 12 paired noise runs on this volume. The geometric pattern also got the sign right; "
         "feedback was not necessary for that. Active sampling reduced mean absolute gap error from 4.70 to 1.07 meV "
         "versus fixed (paired change −3.63; 95% t interval −4.14 to −3.13).", bottom=661)
    section(685, "Can fewer targeted readings satisfy both tests?")
    body(705, "On 12 further noise seeds, reserving 36 readings recovered the sign 12/12 times, but contrast error rose "
         "from 12.407 to 12.647 meV. No run with 18, 36, 54 or 72 reserved readings passed both tests. "
         "That is a result for these allocations and tolerances, not an impossibility proof.")
    out.showPage()

    title(2, "How we tested the scan",
          "The fixed design is the better choice here for a map. Use regional sampling for a local comparison.")
    section(123, "Measure the transient, then estimate the settled frequency")
    body(143, "Each unmodified TipVoxel session starts once. We discard the free reading and charge every dwell: "
         "135 ms at the first point per height, 35 ms thereafter. Three passes at 15 heights give 300 readings. "
         "A linearized phase-locked loop corrects the short dwells. A Gaussian process maps six low planes; "
         "higher planes share a background with regularized lateral contrast.", bottom=192)
    body(209, "Sader–Jarvis integration uses k = 2080 N/m, resonance 28,520 Hz and amplitude 40 pm. Height is relative "
         "to the closest plane. We truncate at 30 Å. Each reading has independent file-based noise plus assumed "
         "2 mrad phase noise. If shorter dwells instead increase noise, fixed passed 0/2 tests at 15 s.", bottom=245)
    section(271, "Map accuracy at equal cost")
    body(291, "Our limits: ≤ 50 meV total RMSE at 0, 1, 2, 4 and 8 Å, and ≤ 12.5 meV contrast RMSE at 0, 1 and 2 Å, "
         "also beating a flat map. We pool equally across planes and pixels, subtracting each plane mean for "
         "contrast. These are engineering targets, not instrument resolution.", bottom=327)
    body(346, "At 15 s, mean total / contrast errors (meV) were 13.64 / 12.43 for fixed, 56.79 / 62.02 for uniform "
         "sampling (both 300 readings) and 87.05 / 91.50 for settled raster (100). Neither baseline passed by 45 s "
         "in six runs. Adaptive height allocation passed at 15 s but failed 6/6 times at its own 25 s stop.", bottom=382)
    body(401, "Fixed passed 24/24 fresh noise runs at 15 s (exact 95% interval 85.8–100%). Nominal 95% pointwise "
         "intervals for total U covered 93.9–97.3% of reference pixels by height on average. Full widths were "
         "48–102 meV. Neither these intervals nor the repeat scans establish transfer to a new tip or molecule.", bottom=437)
    panel("stress", 452)
    body(688, "We subtract corner energy as a bulk proxy. Independent synthetic tests compare this with tilted and "
         "spatially varying long-range backgrounds. No unique apex split follows from the real data.", size=10.2, lead=13, bottom=708)
    body(723, "Dogan, Zahl, Altman & Schwarz (2026), Zenodo 25105350, CC BY-NC 4.0 (adapted). TipVoxel 1.1, 7e78275. "
         "Sader & Jarvis (2004), doi:10.1063/1.1667267. Wang et al. (2024), doi:10.1021/acsnano.3c11219. Built with OpenAI Codex.",
         size=8.6, lead=11, color=MUTED)
    out.showPage()
    out.save()


# Key, number of actual Plotly snapshots, chapter, takeaway and figure note.
SCENES = [
    ("signals", 16, "Experimental input", "Two height stacks, not a topograph.",
     "Dogan et al. · Zenodo 25105350 · CC BY-NC 4.0 · Processed and interpolated data · 0–3 Å shown"),
    ("dynamics", 1, "Instrument response", "The tracker needs time to settle after a move.",
     "TipVoxel 1.1 · One reset per scan · The free reading is discarded · Simulated time counts all dwell"),
    ("packet", 20, "Acquisition", "Three passes through 15 heights give 300 readings.",
     "Drive and phase → settled frequency shift → spatial Gaussian process → Sader–Jarvis energy"),
    ("cost", 1, "Whole-map benchmark", "Fixed scan: 24/24 passes in a separate 15 s test.",
     "Plot: six primary runs · Replication: 24 new noise seeds on the same volume · Not 24 molecules"),
    ("scan", 9, "A local question", "Which is higher in energy: the center or the ring?",
     "Exploratory replay · Center radius ≤ 1 Å · Ring from 1 to 3 Å · Geometric regions, not atom labels"),
    ("decision", 3, "Regional sampling", "Change the sites, hold the time and estimator fixed.",
     "The active scan reserves 72 of 300 readings for regional comparisons across the six lowest planes."),
    ("gaps", 1, "Paired comparison", "Correct ordering does not guarantee a good map.",
     "Map limits: 50 meV total and 12.5 meV near contrast · Active mean absolute gap error: 1.07 meV"),
    ("balance", 1, "Follow-up experiment", "No tested allocation reliably passed both tests.",
     "Separate follow-up · 60 scans · One joint success with no reserved readings, none with any reserved"),
    ("stress", 1, "Apex versus bulk", "Choose the scan for the question.",
     "Explore the data, change the budget and test the limits:  uegn.github.io/chemical-interaction-mapping-afm/"),
]


def slide(i, frame):
    key, count, chapter, takeaway, note = SCENES[i]
    src = RUNS/f"{key}-1-{frame:02}.png" if count > 1 else RESULTS/f"{key}_dark.png"
    screen = Image.new("RGB", (1600, 900), "#0d1117")
    with Image.open(src) as plot:
        size = min(1500/plot.width, 680/plot.height)
        plot = plot.convert("RGB").resize((round(plot.width*size), round(plot.height*size)),
                                          Image.Resampling.LANCZOS)
        screen.paste(plot, ((1600-plot.width)//2, 406-plot.height//2))
    drawer = ImageDraw.Draw(screen)

    def caption(x, y, text, font, size, color, anchor="lm"):
        style = ImageFont.truetype(str(font), size)
        if drawer.textlength(text, font=style) > 1440:
            raise ValueError("Caption too long: "+text)
        drawer.text((x, y), text, fill=color, font=style, anchor=anchor)

    caption(76, 37, f"{i+1:02}   /   {chapter.upper()}", BOLD, 23, "#648fff")
    caption(1524, 37, "MICROSCOPY HACKATHON 3     /     3.5     •     CoPc ON GOLD",
            BOLD, 20, "#adbacc", "rm")
    drawer.line((76, 756, 1524, 756), fill="#303c4a", width=3)
    drawer.line((76, 756, 76+1448*(i+1)/len(SCENES), 756), fill="#648fff", width=4)
    caption(76, 803, takeaway, BOLD, 36, "#f0f6fc")
    caption(76, 854, note, REGULAR, 24, "#adbacc")
    name = f"film-{i:02}-{frame:02}.png"
    screen.save(RUNS/name)
    return name


def stamp(t):
    return f"{int(t)//60}:{int(t)%60:02}"


def video():
    import imageio_ffmpeg
    items = (SUB/"narration.txt").read_text(encoding="utf-8").strip().splitlines()
    pcm = []
    for i in range(1, len(items)+1):
        with wave.open(str(RUNS/f"voice-{i}.wav")) as file:
            if not pcm:
                fmt = file.getparams()[:3]
            if file.getparams()[:3] != fmt:
                raise ValueError("Inconsistent narration WAV parameters")
            pcm.append(file.readframes(file.getnframes()))
    stride = fmt[0]*fmt[1]
    rate = fmt[2]
    extra = (120*rate - sum(map(len, pcm))//stride)/len(pcm)
    if extra < .15*rate:
        raise ValueError("Shorten the narration before rendering the two-minute film")
    cuts, script = [], ["# What can 300 readings resolve?", "",
        "Two minutes · [Watch the film]("+SITE+"overview.mp4) · Offline synthetic narration (Microsoft Zira).",
        "", "Maps and curves come from stored planes or measured scan prefixes. No interpolated animation frames.", ""]
    with wave.open(str(RUNS/"voice.wav"), "wb") as out:
        out.setparams((*fmt, 0, "NONE", "not compressed"))
        for i, (words, data, scene) in enumerate(zip(items, pcm, SCENES, strict=True)):
            key, count, title, takeaway, note = scene
            start = out.tell()/rate
            end = round(sum(map(len, pcm[:i+1]))/stride + (i+1)*extra)
            out.writeframes(data+bytes((end-out.tell())*stride-len(data)))
            dt = end/rate-start
            # Give viewers time to inspect both endpoints. No synthetic intermediate maps.
            durations = {
                "signals": [3.3]+[(dt-5.3)/14]*14+[2.0],
                "scan": [1.0,.8,3.4]+[(dt-7.6)/5]*5+[2.4],
                "decision": [.24*dt,.24*dt,.52*dt],
                "packet": [1.6]+[(dt-4.6)/18]*18+[3.0],
            }.get(key, [dt])
            if len(durations) != count or min(durations) <= 0 or abs(sum(durations)-dt) > 1e-6:
                raise ValueError("Check timing for "+key)
            for j, duration in enumerate(durations):
                cuts.extend(["file "+slide(i, j), f"duration {duration:.6f}"])
            script.extend([f"## {stamp(start)}–{stamp(end/rate)} · {title}", "",
                           f"**{takeaway}** {note}", "", words, ""])
    (SUB/"script.md").write_text("\n".join(script), encoding="utf-8")
    (RUNS/"cuts.txt").write_text("\n".join(cuts+[cuts[-2]])+"\n", encoding="ascii")
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-loglevel", "error",
                    "-y", "-f", "concat", "-i", str(RUNS/"cuts.txt"), "-i", str(RUNS/"voice.wav"),
                    "-vf", "fps=20,format=yuv420p", "-c:v", "libx264", "-threads", "4",
                    "-crf", "17", "-preset", "veryfast", "-c:a", "aac", "-b:a", "96k",
                    "-movflags", "+faststart", "-t", "120", str(SUB/"overview.mp4")], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reuse", action="store_true", help="Reuse existing figures and scratch PNG frames")
    parser.add_argument("--video", action="store_true", help="Also render the film from submission/voice.ps1 WAVs")
    opts = parser.parse_args()
    RUNS.mkdir(exist_ok=True)
    if not opts.reuse:
        supplementary()
        animations()
    pdf()
    if opts.video:
        video()
