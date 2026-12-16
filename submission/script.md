# Chemical contrast in 300 readings

Two-minute film • Offline synthetic narration (Microsoft Zira).

## 0:00–0:19 · Can 300 readings recover chemical contrast?

Show: Closest-plane reference and fixed scan on the same colour scale.

Can we recover chemical contrast without measuring every pixel? On a simulated scan of cobalt phthalocyanine on gold, three hundred readings recovered the broad molecular pattern in fifteen simulated seconds. The dense reference is a reconstruction, not an independent energy measurement.

## 0:19–0:38 · Wait for height, not every pixel

Show: XY and Z step responses with the 0.035 Hz settling band.

The microscope remembers its last position. We tested lateral and vertical steps. The frequency tracker needed up to a hundred and thirty milliseconds to settle. We wait after height changes, then estimate the equilibrium signal from phase and frequency during shorter lateral moves.

## 0:38–0:55 · The physics model makes the difference

Show: Four-way error table at matched time and reading counts.

We integrate the frequency shift using the Sader and Jarvis method. At fifteen seconds, both physics based designs met our energy and contrast targets. Neither a settled raster nor uniform sampling met both targets within forty five seconds.

## 0:55–1:14 · Knowing when to stop is harder

Show: Zoom on the adaptive stop and fixed design against the contrast limit.

Did adaptation help? Not on this sample. The adaptive policy shifted readings between heights. At its automatic stop, all six runs narrowly missed the contrast target, even though they had passed earlier. A predicted error is not a guarantee.

## 1:14–1:30 · Can we separate apex and bulk?

Show: Independent synthetic apex, bulk and total errors.

The experimental data contain no separate tip components. We use the corners as a bulk reference. On a synthetic surface with known components, adaptation reduced apex error, but the bulk estimate was still sensitive to the inversion.

## 1:30–1:45 · A fresh test at a fixed budget

Show: Paired errors on 24 new seeds against the predeclared target.

We then tested a fixed fifteen second budget with twenty four new noise seeds. Both methods passed every time. This tests noise repeatability on one surface, not generalisation to other samples.

## 1:45–2:00 · A simple scan, with a clear limit

Show: Dense versus reconstructed contrast at 4 Å.

Our recommendation is the simpler fixed physics scan for this dataset. The main remaining limitation is weak contrast at larger heights. It looks negligible in frequency, but adds up when we integrate to energy.
