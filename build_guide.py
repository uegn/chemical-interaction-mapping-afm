"""Render the experimental walkthrough from the offline explorer, without TipVoxel."""
import base64
import gzip

import numpy as np
from PIL import Image
import plotly.graph_objects as go

from build_explorer import OUTPUT, embedded
from src.afm.figures import COOL, Panel, export, theme_name
from src.afm.physics import weights
from src.afm.setup import Instrument, RUNS
from viewer.print_guide import print_guide


def closest(data):
    """Decode the byte-lane ordering used in build_explorer.pack."""
    channel = data["channels"][0]
    raw = gzip.decompress(base64.b64decode(channel["planes"]))
    stack = np.frombuffer(raw, "u1").reshape(4, -1).T.copy().view("<f4")
    return stack.reshape(-1, 200, 200)[data["heights"].index(0)]


def step_frame(raw, lesson, n, dark=False):
    s = lesson["steps"]["XY"]
    t = np.arange(1, len(s["drive_hz"])+1)*lesson["dt_ms"]
    target, drive = s["target_hz"], s["drive_hz"][:n]
    p = Panel(585, dark, width=1260)
    p.header("One lateral step at constant height", "TipVoxel diagnostic   /   z = 0 Å   /   No added noise   /   Reset at A, then 10 ms dwells at B")
    p.label(65, 124, "Stored Δf  ·  x and y in Å", 21, bold=True)
    p.image(65, 153, 335, raw, [-8, 2], COOL, field=True, unit=" Hz")
    a, b = s["start"], s["end"]
    p.curve([a[0], b[0]], [a[1], b[1]], "#ffffff", 2, "dot")
    p.points([a[0], b[0]], [a[1], b[1]], p.gold, 16, edge="#ffffff")
    for name, pos in zip(("A", "B"), (a, b)):
        p.add(go.Scatter(x=[pos[0]+1.15], y=[pos[1]], mode="text", text=[name],
                         textfont=dict(size=20, color="#ffffff", weight=700)))
    p.label(512, 124, "PLL drive shift", 21, p.blue, bold=True)
    p.label(1212, 124, f"At {t[n-1]:.0f} ms: {drive[-1]:.3f} Hz", 22, p.blue, "right", True)
    p.axes(516, 153, 692, 285, [-4, 254], [-5.45, -1.75], "Time after command (ms)", "Shift (Hz)")
    p.curve([0, t[-1]], [target]*2, p.gold, 2.5, "dash")
    p.curve([0, *t[:n]], [raw[100, 100], *drive], p.blue, 3, markers=7)
    p.points([t[n-1]], [drive[-1]], p.blue, 16, edge=p.bg)
    p.label(516, 519, f"A   Reset at (10, 10) Å: {raw[100,100]:.3f} Hz", 20)
    p.label(516, 553, f"B   Final reference at (2, 2) Å: {target:.3f} Hz", 20, p.gold, bold=True)
    return p


def fit_frame(raw, replay, field, seed, dark=False):
    xy = np.array(replay["points"])[field["indices"], :2]
    ix = np.rint(np.array(replay["axis"])*10).astype(int)
    reference = raw[np.ix_(ix, ix)]
    p = Panel(593, dark, width=1260)
    p.header(f"Closest plane after {field['seconds']:g} s   /   {len(xy)} of {field['n']} readings at z = 0 Å",
             f"Fixed scan   /   Seed {seed}   /   x and y in Å   /   Same frequency scale in all panels")
    for x, title in zip((62, 475, 888), ("A   Sampled sites", "B   Spatial fit", "C   Stored plane")):
        p.label(x, 127, title, 23, bold=True)
    p.axes(62, 157, 324, 324, [.35, 19.55], [.35, 19.55])
    for ax in (p.x, p.y):
        p.axis(ax, tickvals=[1, 5, 10, 15, 19])
    p.add(go.Scatter(x=xy[:, 0], y=xy[:, 1], mode="markers",
          marker=dict(color=field["corrected"], size=17, cmin=-8, cmax=2, colorscale=COOL,
                      line=dict(width=1, color=p.fg))))
    p.label(62, 532, "Dots: estimated equilibrium Δf", 19, p.dim)
    p.label(62, 559, "Blank: no sample at this height", 19, p.dim)
    for x, image in ((475, np.array(field["fitted"])), (888, reference)):
        p.image(x, 157, 324, image, [-8, 2], COOL, unit=" Hz")
    return p


def height_panel(data, dark=False):
    channel = data["channels"][0]
    z = np.arange(1001)/100
    levels = np.array(data["heights"])/100
    p = Panel(492, dark, width=1260)
    p.header("What changes as the tip retracts?",
             "Stored Δf across 40,000 pixels at each height   /   First 10 Å of the 30 Å stack")
    p.label(97, 125, "Plane mean", 22, p.blue, bold=True)
    p.axes(97, 155, 476, 254, [0, 10], [-5.2, 0], "Relative height (Å)", "Mean Δf (Hz)")
    p.curve(z, channel["stats"][2][:len(z)], p.blue, 4)
    p.label(722, 125, "Lateral SD", 22, p.blue, bold=True)
    p.label(1206, 125, "Single-reading noise SD", 20, p.gold, "right", True)
    p.axes(722, 155, 482, 254, [0, 10], [-2.15, .45], "Relative height (Å)", "SD (Hz, log scale)")
    p.axis(p.y, type="log", tickvals=[.01, .03, .1, .3, 1, 2],
           ticktext=["0.01", "0.03", "0.1", "0.3", "1", "2"])
    p.curve(z, channel["stats"][3][:len(z)], p.blue, 4)
    p.curve(levels, channel["sigma"], p.gold, 2, "dot", markers=7)
    return p


def accumulation(data):
    """Integrate the same two stored columns to increasing upper bounds at fixed z=0."""
    channel = data["channels"][0]
    diff = np.array(channel["center"]) - channel["corner"]
    attrs = data["attrs"]
    probe = Instrument(attrs["spring_constant"], attrs["resonance_frequency"],
                       attrs["oscillation_amplitude"]/100)
    z = np.arange(len(diff))/100
    cuts = np.arange(10, len(z), 10)
    gap = np.array([1000*(weights(z[:i+1], [0], probe) @ diff[:i+1])[0] for i in cuts])
    a, _, b = data["evidence"]["spectra"]["dense"]["energy"]
    np.testing.assert_allclose(gap[-1], a[0]-b[0], atol=1e-8)
    return z, diff, z[cuts], gap


def energy_panel(data, dark=False):
    z, diff, cut, gap = accumulation(data)
    p = Panel(510, dark, width=1260)
    p.header("How much of the spectrum contributes to U at z = 0 Å?",
             "Two pixels, A minus B   /   A = (10, 10) Å   /   B = (2, 2) Å   /   Dense inversion")
    p.label(100, 128, "Frequency difference at each height", 22, p.blue, bold=True)
    p.axes(100, 159, 480, 263, [0, 5], [-3.2, 3.5], "Relative height (Å)", "Δf at A − Δf at B (Hz)")
    p.curve([0, 5], [0, 0], p.dim, 2, "dot")
    p.curve(z[:501], diff[:501], p.blue, 4)
    p.label(744, 128, "Cumulative energy difference", 22, p.gold, bold=True)
    p.axes(744, 159, 463, 263, [0, 30.5], [-100, 12], "Upper integration limit (Å)", "U at A − U at B (meV)")
    p.curve([0, 30], [0, 0], p.dim, 2, "dot")
    p.curve(cut, gap, p.gold, 4)
    for end in (5, 30):
        value = gap[cut == end][0]
        p.points([end], [value], p.gold, 12)
        p.label(744 + 463*end/30.5, 159 + 263*(12-value)/112 - 32, f"{value:.2f} meV",
                19, p.gold, "right" if end==30 else "left", True)
    return p


def render_theme(data, raw, dark):
    lesson = data["lesson"]
    frames = RUNS / "guide"
    frames.mkdir(parents=True, exist_ok=True)
    jobs = [(height_panel(data, dark), theme_name("height", dark)),
            (energy_panel(data, dark), theme_name("integral", dark))]
    sequences = {
        "tipvoxel": [step_frame(raw, lesson, i, dark)
                     for i in range(1, len(lesson["steps"]["XY"]["drive_hz"])+1)],
        "sparse": [fit_frame(raw, data["replay"], f, lesson["seed"], dark) for f in lesson["fields"]]
    }
    paths = {}
    for key, panels in sequences.items():
        stem = theme_name(key, dark).stem
        paths[key] = [frames/f"{stem}-{j}.png" for j in range(len(panels))]
        jobs.extend(zip(panels, paths[key], strict=True))
    export(jobs)
    for key, sequence in paths.items():
        images = []
        for path in sequence:
            with Image.open(path) as im:
                images.append(im.convert("RGB"))
        images[-1].save(theme_name(key, dark))
        durations = [1800]+[300]*(len(images)-2)+[2600] if key=="tipvoxel" else [2300, 2300, 3700]
        images[0].save(theme_name(key, dark, "gif"), save_all=True, append_images=images[1:],
                       duration=durations, loop=0, optimize=False)


def render():
    """Both README themes use the same data. The print guide reads the light PNGs."""
    data = embedded(OUTPUT)
    raw = closest(data)
    for dark in (False, True):
        render_theme(data, raw, dark)


if __name__ == "__main__":
    render()
    print_guide()
