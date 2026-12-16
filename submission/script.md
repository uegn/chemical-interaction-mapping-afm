# Chemical contrast in 300 readings

Two-minute film • Offline synthetic narration (Microsoft Zira).

## 0:00–0:20 · One molecule, two microscope signals

Show: FM-AFM frequency shift and STM current at z = 0 Å, then stored slices to 3 Å. Dots track both signals at x = y = 10 Å. Fixed colour scales; current below 0.5 pA uses the darkest colour.

These images show the same molecule on gold. On the left, an atomic force microscope tracks a shift in vibration frequency. In the middle, a scanning tunneling microscope measures current. Each image is one slice of a three dimensional stack. Watch the current fade as the tip rises.

## 0:20–0:38 · Can 300 readings recover chemical contrast?

Show: Closest-plane energy contrast from the dense inversion and fixed scan on the same colour scale.

Neither signal measures energy directly. Can we use sparse frequency readings to map interaction energy and separate local changes at the apex from the rest of the tip's background? Three hundred readings captured the broad pattern in fifteen simulated seconds.

## 0:38–0:53 · Wait for height, not every pixel

Show: XY and Z step responses with the 0.035 Hz settling band.

How long should we wait at each point? The frequency tracker took up to a hundred and thirty milliseconds to settle. After changing height, we wait. During lateral scans, we correct for the lag.

## 0:53–1:06 · The physics model makes the difference

Show: Four-way error table at matched time and reading counts.

We convert frequency shifts to energy using the Sader and Jarvis method. Both physics based scans passed at fifteen seconds. Neither conventional scan passed by forty five seconds.

## 1:06–1:19 · Knowing when to stop is harder

Show: Zoom on the adaptive stop and fixed design against the contrast limit.

Did adaptation help? It shifted readings between heights. At its automatic stop, all six runs missed the contrast target, even though they had passed earlier.

## 1:19–1:33 · Can we separate apex and bulk?

Show: Independent synthetic apex, bulk and total errors.

We estimate the background from the corners and attribute the remainder to the apex. On a synthetic surface with known energies, adaptation improved the apex estimate but not the background at fifteen seconds.

## 1:33–1:47 · A fresh test at a fixed budget

Show: Paired errors on 24 new seeds against the predeclared target.

We repeated the fifteen second scan with twenty four new noise seeds. Both designs passed every time. This tests repeatability on one surface, not transfer to new samples.

## 1:47–2:00 · A simple scan, with a clear limit

Show: Dense versus reconstructed contrast at 4 Å.

We recommend the simpler fixed scan here. The main limitation is weak contrast at greater heights. It looks negligible in frequency but adds up when we integrate to energy.
