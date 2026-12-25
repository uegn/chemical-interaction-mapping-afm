"""Printable companion to the offline walkthrough. Reuses the Plotly panels."""
from pathlib import Path

import reportlab
from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from src.afm.setup import RESULTS, ROOT

INK, BLUE, GRAY, LINE = map(HexColor, ("#132238", "#244cb4", "#445569", "#cdd8e7"))
WIDTH, HEIGHT = A4
PAD = 38
SPAN = WIDTH - 2*PAD


def print_guide():
    fonts = Path("C:/Windows/Fonts")
    regular, bold = fonts/"arial.ttf", fonts/"arialbd.ttf"
    if not (regular.exists() and bold.exists()):
        fonts = Path(reportlab.__file__).parent/"fonts"
        regular, bold = fonts/"Vera.ttf", fonts/"VeraBd.ttf"
    for name, path in [("Book", regular), ("Heavy", bold)]:
        pdfmetrics.registerFont(TTFont(name, str(path)))
    doc = Canvas(str(ROOT/"TipQUEST.pdf"), pagesize=A4, invariant=True)
    doc.setTitle("TipQUEST | Sparse nc-AFM spectroscopy of CoPc on Au(111)")
    doc.setAuthor("TipQUEST")
    y = 0

    def label(x, top, text, size=11, color=INK, strong=False, url=None):
        font = "Heavy" if strong else "Book"
        length = pdfmetrics.stringWidth(text, font, size)
        if x+length > WIDTH-PAD+.1 or top > HEIGHT-18:
            raise ValueError(f"Outside page: {text}")
        doc.setFont(font, size)
        doc.setFillColor(color)
        doc.drawString(x, HEIGHT-top, text)
        if url:
            doc.linkURL(url, (x, HEIGHT-top-2, x+length, HEIGHT-top+size))

    def page(number, section, heading):
        nonlocal y
        if number > 1:
            if y > 815:
                raise ValueError(f"Page {number-1} too long: {y:.0f}")
            doc.showPage()
        doc.bookmarkPage(section)
        doc.addOutlineEntry(heading, section)
        label(PAD, 33, "TipQUEST     /     "+section.upper(), 9.3, BLUE, True)
        label(WIDTH-183, 33, f"CoPc on Au(111)    •    {number:02} / 06", 9.2, GRAY, True)
        doc.setStrokeColor(LINE)
        for top in [45, 802]:
            doc.line(PAD, HEIGHT-top, WIDTH-PAD, HEIGHT-top)
        label(PAD, 819, "Dogan, Zahl, Altman & Schwarz (2026)  /  Zenodo 25105350  /  Adapted data", 8.7,
              GRAY, url="https://doi.org/10.5281/zenodo.25105350")
        label(WIDTH-114, 819, "CC BY-NC 4.0", 9, BLUE, True, "https://creativecommons.org/licenses/by-nc/4.0/")
        label(PAD, 80, heading, 21, INK, True)
        y = 105

    def para(words, *, small=False):
        nonlocal y
        size, lead = (9.8, 13.3) if small else (11.4, 15.7)
        for row in simpleSplit(words, "Book", size, SPAN):
            label(PAD, y, row, size, GRAY if small else INK)
            y += lead
        y += 9

    def sub(text):
        nonlocal y
        label(PAD, y+4, text, 13.5, BLUE, True)
        y += 25

    def figure(name):
        nonlocal y
        path = RESULTS/(name+".png")
        with Image.open(path) as img:
            height = SPAN*img.height/img.width
        doc.drawImage(str(path), PAD, HEIGHT-y+9-height, width=SPAN, height=height)
        y += height+12

    def table(starts, rows):
        nonlocal y
        for i, row in enumerate(rows):
            doc.line(PAD, HEIGHT-y+13, WIDTH-PAD, HEIGHT-y+13)
            for j, (x, value) in enumerate(zip(starts, row, strict=True)):
                length = pdfmetrics.stringWidth(value, "Heavy", 10)
                if j+1 < len(row) and x+length+5 > starts[j+1]:
                    raise ValueError("Table cell too wide: "+value)
                label(PAD+x, y, value, 10, BLUE if not i else INK, not i)
            y += 21
        y += 8

    page(1, "Experimental signals", "Which measurements can we leave out?")
    para("Two approach curves let us compare two sites. To choose the sites after acquisition, we need "
         "spectra across the field of view. How much of that grid can we omit and still recover the "
         "tip–sample interaction potential U(x, y, z)?")
    figure("dataset")
    para("Follow the marked pixel above cobalt phthalocyanine (CoPc) on Au(111). Over the first "
         "ångström, the current falls from 91 to 17 pA. The frequency shift reaches a minimum of "
         "−6.19 Hz at 0.89 Å. Only the frequency channel enters the energy inversion.")
    sub("Do all heights require the same lateral sampling?")
    figure("height")
    para("At 10 Å the spatial spread in Δf is 0.011 Hz, below the estimated noise of one reading "
         "(0.042 Hz). The mean is still nonzero. We can test whether a few sites constrain the "
         "background without assuming that the rest of the spectrum contributes nothing.")
    para("The two processed stacks each contain 200 × 200 pixels at 3,001 interpolated heights from "
         "0 to 30 Å. Zero is the closest stored plane, not contact. The height count is not a count "
         "of independent image acquisitions.", small=True)

    page(2, "Simulator", "What does TipVoxel return after a move?")
    para("The processed images supply the equilibrium signals. Our scan program sends one position "
         "and a dwell time. TipVoxel follows the oscillator and phase-locked loop (PLL) through that "
         "dwell and returns the drive shift at the end. The oscillator retains its previous state.")
    figure("tipvoxel")
    para("Start at A. Command B once and remain there. The XY position changes immediately in this "
         "model. The first reading at B still differs from its equilibrium shift by 1.814 Hz. "
         "Neither added noise nor lateral motion during the dwell accounts for the difference.")
    table([0, 100, 198, 297], [
        ("Time at B", "Drive (Hz)", "Error (Hz)", "Observation"),
        ("10 ms", "−3.223", "+1.814", "First endpoint at B"),
        ("60 ms", "−5.029", "+0.009", "Within 0.035 Hz briefly"),
        ("90 ms", "−5.081", "−0.044", "Overshoot"),
        ("110 ms", "−5.069", "−0.031", "Within tolerance through 250 ms")])
    sub("What changes in a vertical move?")
    para("The simulated z stage approaches the command with a 15 ms time constant. The equilibrium "
         "shift changes as the stage moves. In two vertical tests the drive stayed within 0.035 Hz "
         "of its final reference from 120 and 130 ms, respectively. These are example responses, "
         "not a calibration of the instrument that acquired the stack.")
    sub("What does the scan program see?")
    para("The stored image and dashed reference are visible here for diagnosis only. During a scan "
         "our code discards the free reset reading, adds noise and records drive, phase and current "
         "with the command and elapsed time. The planner never receives the true position or a full image.")
    label(PAD, y, "TipVoxel 1.1  /  model and assumptions", 9.8, BLUE, True,
          "https://github.com/yunusedogan/TipVoxel/blob/7e7827567af4ac62e67e88ad788c1be5f5c39daa/docs/Probe_Dynamics.md")
    label(300, y, "Wagner  /  cantilever dynamics", 9.8, BLUE, True, "https://arxiv.org/abs/1810.04237")

    page(3, "Acquisition", "How do 33 readings become an image?")
    para("At the first site of each plane we allow 135 ms for settling. At subsequent sites in that "
         "plane we wait only 35 ms. The table shows the first three commands of the fixed scan "
         "at z = 0 Å, with noise added (seed 101). This is a separate run from the step test.")
    table([0, 125, 199, 295, 395], [
        ("(x, y) in Å", "Dwell", "Drive (Hz)", "Phase (mrad)", "Fitted Δf (Hz)"),
        ("(9.95, 9.95)", "135 ms", "−2.075", "+1.18", "−2.075"),
        ("(4.70, 4.70)", "35 ms", "−4.474", "−142.72", "−4.836"),
        ("(15.20, 15.20)", "35 ms", "−4.283", "−27.86", "−4.191")])
    para("For the second command, what equilibrium shift would produce the observed drive and phase "
         "given the previous state? A linearized PLL fit gives −4.836 Hz. At the third site the "
         "correction changes sign. The final column is calculated, not measured independently.")
    figure("sparse")
    para("A Gaussian process estimates missing values from nearby readings. Compare the lower two "
         "lobes in B and C. The fit smooths out structure between the sampled sites. The 4,096 pixels "
         "in B are predictions on a grid, not a measure of spatial resolution.")
    sub("Where did the other 267 readings go?")
    para("One pass visits 15 heights, taking 11 readings at the closest plane and 89 elsewhere. "
         "The 15 long dwells and 85 short dwells sum to 5 s. Three passes take 15 simulated seconds. "
         "No extra time is charged for XY travel, flyback or computing the next location.")
    para("The six nearest planes extend to 3.2 Å. Farther out we estimate a mean at each height and "
         "add a decaying copy of the contrast at 2.3 Å. A cubic spline connects the 15 estimates "
         "at each lateral position.", small=True)

    page(4, "Inversion", "Why a single plane cannot give us U")
    para("The frequency shift reflects the force over an oscillation. We use the finite-amplitude "
         "Sader–Jarvis inversion to infer the conservative tip–sample potential. A comparison at "
         "one height uses the frequency shifts from that height out to the end of the spectrum.")
    figure("spectra")
    para("The upper panels contain the stored signals. The lower panels are estimates from Δf(z) "
         "using k = 2,080 N/m, resonance 28,520 Hz and amplitude 40 pm. We set Δf to zero above 30 Å "
         "and choose zero potential at infinite separation.", small=True)
    figure("integral")
    para("At z = 0 Å, Δf is higher at A than at B. The order reverses on retraction. The right panel "
         "holds z at zero and varies the upper integration limit only. Extending the integral from "
         "5 to 30 Å changes the inferred difference from −73.83 to −84.97 meV. A common tail would "
         "cancel exactly; lateral variation in the stored tail does not.")
    label(PAD, y, "Sader & Jarvis (2004)  /  inversion", 9.8, BLUE, True, "https://doi.org/10.1063/1.1667267")
    label(300, y, "Wang et al. (2024)  /  CoPc on Ag(111)", 9.8, BLUE, True, "https://doi.org/10.1021/acsnano.3c11219")

    page(5, "Whole-map comparison", "How close is the sparse energy map?")
    para("We compare each scan with the same inversion applied to the full processed stack. The "
         "difference measures the cost of sparse sampling and reconstruction. Neither estimate is "
         "an independent measurement of the true energy.")
    figure("cost")
    table([0, 171, 245, 337, 447], [
        ("At 15 s, six runs", "Readings", "Total (meV)", "Contrast (meV)", "Passes"),
        ("Settled raster", "100", "87.05", "91.50", "0/6"),
        ("Uniform sampling", "300", "56.79", "62.02", "0/6"),
        ("Fixed schedule", "300", "13.64", "12.433", "6/6"),
        ("Adaptive heights", "300", "13.64", "12.436", "6/6")])
    para("Total error is the root-mean-square error across 0, 1, 2, 4 and 8 Å. For contrast, we remove "
         "each plane’s mean and pool errors at 0, 1 and 2 Å. Our limits are 50 meV total and 12.5 meV "
         "contrast. Contrast must also beat a flat estimate (23.00 meV). These are study criteria.", small=True)
    sub("What does a 15 s result establish?")
    para("The fixed schedule first met both limits at the 15 s checkpoint. Neither baseline met them "
         "by 45 s. Reallocating sites between heights did not improve the 15 s result. At its own "
         "25 s stop the adaptive design failed in all six runs.")
    para("The fixed schedule passed 24/24 further runs with independent noise on this volume. When we "
         "instead increased noise for shorter dwells, it passed 0/2 at 15 s. A physical acquisition "
         "would require a measured noise-versus-dwell curve.")

    page(6, "Local comparison", "Can the energy difference change sign?")
    para("After the initial scans, we tested a smaller difference in 12 new paired noise runs. "
         "At z = 0 Å we subtract the mean energy in an annulus (1 < r ≤ 3 Å) from that in a central "
         "disk (r ≤ 1 Å). These are geometric regions, not the individual pixels on page 4.")
    figure("decision")
    para("The dense difference is +3.406 meV. The disk covers 32 of 4,096 scoring pixels. An error "
         "there can reverse the ordering with little effect on the overall error. Maps show one "
         "noise run; estimates below are means over the 12 runs.", small=True)
    table([0, 187, 298, 410], [
        ("Design at 15 s", "Disk − annulus", "Sign matches", "Map passes"),
        ("Fixed schedule", "−1.30 meV", "0/12", "12/12"),
        ("Scrambled Sobol", "−3.19 meV", "0/12", "0/12"),
        ("Concentric pattern", "+1.59 meV", "12/12", "0/12"),
        ("Active site selection", "+2.34 meV", "12/12", "0/12")])
    para("The regional designs redirect 72 readings. At 10 s, active selection recovered the sign "
         "10/12 times and the concentric pattern 0/12. At 15 s both did so every time. On repeat "
         "scans of this molecule, reusing previously selected sites also worked. These comparisons "
         "do not establish a general need for live feedback.")
    sub("Can we assign this energy to the last atom?")
    para("Subtracting the corner mean removes a common background. It leaves any laterally varying "
         "interaction between the metal tip and the molecule. The residual cannot identify the terminal "
         "interaction alone. A common subtraction also leaves the disk–annulus difference unchanged.")
    para("For the full controls, uncertainty estimates and provenance, see the accompanying study and "
         "TipQUEST.html. OpenAI Codex assisted with analysis, implementation, figures and writing.", small=True)
    if y > 815:
        raise ValueError(f"Page 6 too long: {y:.0f}")
    doc.showPage()
    doc.save()


if __name__ == "__main__":
    print_guide()
