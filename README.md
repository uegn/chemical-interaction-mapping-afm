# TipQUEST | Quantitative Exploration of Tip–Sample Interactions

TipQUEST continues *Beyond the Raster: What can 300 readings resolve?*, our project for the **2026 ML for Microscopy Hackathon, Challenge 3.5**. The [original submission](https://github.com/uegn/TipQUEST/tree/hackathon-2026) and [online scan replay](https://uegn.github.io/TipQUEST/) preserve the hackathon version. The new explorer and illustrated guide walk through the same experiments, from the instrument response to the energy maps.

**How much of a 3D nc-AFM scan do we need?** In 15 simulated seconds, a fixed scan passed our whole-map test in all 12 trials, yet reversed the energy ordering of two small regions every time. The answer depends on what we want to measure.

Suppose we want to compare the tip–sample interaction potential above the center of a cobalt phthalocyanine molecule (CoPc) on Au(111) with the potential above its surroundings. For two specified sites we could acquire two Δf(*z*) curves. What if we want to choose the sites **after** the experiment, anywhere in a 2 nm field of view?

A stack of constant-height images gives a spectrum at every pixel. Acquiring the stack takes time. We ask **where to measure, at which heights, and how long to wait after each move** if the quantity we want to retain is the interaction energy *U(x, y, z)*. We also ask which part of that energy we can attribute to the tip apex.

**[Read the six-page illustrated guide](TipQUEST.pdf)** or **[download the offline explorer](https://github.com/uegn/TipQUEST/raw/refs/heads/main/TipQUEST.html)** (18 MB) and open [TipQUEST.html](TipQUEST.html) in a browser. Follow views 1–6 to compare a simulated reading with the stored value, inspect a sparse fit and check the resulting energy maps. Once downloaded, the explorer needs no installation, external file or network connection. [Methods and reproduction](docs/benchmark.md) · [TipVoxel worked example](docs/tipvoxel.md) · [Regional tests](docs/decision.md)

## 1. Start with the two experimental channels

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/signals_dark.gif">
  <source media="(prefers-color-scheme: light)" srcset="results/signals.gif">
  <img src="results/signals.gif" alt="Constant-height frequency shift and tunneling current at increasing tip heights. Markers track the same site on the two maps and the corresponding frequency and current curves.">
</picture>

**Figure 1.** Follow the marked pixel at (10, 10) Å as the tip retracts. The color in each constant-height image represents a signal, not topographic height. On the right, the marker moves along the corresponding spectrum.

- **FM-AFM.** At this pixel the frequency shift starts at −1.98 Hz, reaches −6.19 Hz at 0.89 Å and then approaches zero.
- **STM.** Over the first ångström the tunneling current falls from 91 to 17 pA. It is stored as zero from 3 Å onward. That cutoff in the file does not establish a physical current threshold. We display current for comparison; it does not enter the energy estimate.

The [experimental stack](https://doi.org/10.5281/zenodo.25105350) has 200 × 200 pixels per channel, spaced 0.1 Å apart. The 3,001 relative heights from 0 to 30 Å are **processed and interpolated**. They do not represent 3,001 independent scans. Zero denotes the closest recorded plane, not contact. The plotted profiles are taken from the file without fitting.

### Where might fewer lateral samples suffice?

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/height_dark.png">
  <source media="(prefers-color-scheme: light)" srcset="results/height.png">
  <img src="results/height.png" alt="The mean shift remains negative as the lateral spread approaches single-reading noise.">
</picture>

**Figure 2.** Left: mean Δf across each plane. Right: standard deviation (SD) across pixels compared with the file’s noise estimates for a single reading. The right axis is logarithmic. Spatial variation and measurement noise are different quantities.

The lateral SD falls from 1.81 Hz at 0 Å to 0.046 Hz at 5 Å and 0.011 Hz at 10 Å. At 10 Å the single-reading noise SD is about 0.042 Hz. This suggests using fewer independent lateral estimates far from the surface. It does **not** tell us where we can truncate a spectrum. The mean shift is still appreciable, and small systematic lateral differences can accumulate in the energy integral.

## 2. What does TipVoxel do?

The full stack lets us repeat a scan on the same specimen in software. [TipVoxel 1.1](https://github.com/yunusedogan/TipVoxel/tree/7e7827567af4ac62e67e88ad788c1be5f5c39daa) uses that stack as its source of equilibrium Δf and current. Our scan program cannot open an image. It sends one command at a time: **go to (*x, y, z*), wait for a specified dwell, return one reading**.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/tipvoxel_dark.gif">
  <source media="(prefers-color-scheme: light)" srcset="results/tipvoxel.gif">
  <img src="results/tipvoxel.gif" alt="XY step from A to B with the simulated PLL drive approaching the equilibrium shift at B over 250 ms.">
</picture>

**Figure 3.** [Recorded data](results/instrument.json). At *z* = 0, start at A = (10, 10) Å and command B = (2, 2) Å. The dashed line is the equilibrium value at B, available here for diagnosis only. This test has no added noise.

<details>
<summary>View the complete 250 ms trace</summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/tipvoxel_dark.png">
  <source media="(prefers-color-scheme: light)" srcset="results/tipvoxel.png">
  <img src="results/tipvoxel.png" alt="The PLL drive settles toward the stored frequency shift at B after the lateral step from A.">
</picture>

</details>

The simulated lateral move is instantaneous. The phase-locked loop (PLL) still has the state it acquired at A. After 10 ms at B, the drive shift is **−3.223 Hz**, while the stored shift at B is **−5.038 Hz**. The discrepancy is a transient, even though the tip is already at B. In a vertical move the modeled *z* stage also takes time to settle.

The simulator returns the drive shift and phase at the **end** of each dwell. Our code adds noise, records the observations and estimates equilibrium Δf. A separate routine chooses the next position. TipVoxel does not select the path or calculate *U*. [Follow the command, the readout and the correction](docs/tipvoxel.md), including what the simulation omits.

## 3. How do we allocate 15 seconds?

In [three diagnostic moves](docs/tipvoxel.md#3-change-height-instead-of-xy), the drive took 110–130 ms to remain within 0.035 Hz of the final reference over the rest of the trace. The fixed scan allows **135 ms at the first site of each plane**. At subsequent sites in the same plane it waits **35 ms** and uses the previous and current drive and phase to correct for the PLL response.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/packet_dark.gif">
  <source media="(prefers-color-scheme: light)" srcset="results/packet.gif">
  <img src="results/packet.gif" alt="The first five seconds of the fixed scan. The left view shows visited XY sites at the current height. The right view shows completed dwells at 15 different heights.">
</picture>

**Figure 4.** One 5 s pass. Left: lateral positions at the current height. Right: dwell counts across 15 heights. The fixed design chooses sites in advance to reduce predicted uncertainty across each plane. Neither the target molecule’s outline nor the values seen during the scan determine this ordering.

| One pass                     |        Dwells |              Time |
| :--------------------------- | ------------: | ----------------: |
| First site at each height    |  15 × 135 ms |           2.025 s |
| Further sites at that height |   85 × 35 ms |           2.975 s |
| **Total**              | **100** | **5.000 s** |

Three passes give **300 individual XYZ readings in 15 simulated seconds**, not 300 spectra. The clock counts every dwell, with one discarded reset reading. It includes no extra cost for XY motion, flyback or computation. This is a comparison under a simulator clock, not a scan time demonstrated on an instrument.

## 4. Reconstruct a plane, then a spectrum

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/sparse_dark.gif">
  <source media="(prefers-color-scheme: light)" srcset="results/sparse.gif">
  <img src="results/sparse.gif" alt="Closest-plane sampled shifts, spatial fit and withheld stored plane at 5, 10 and 15 seconds.">
</picture>

**Figure 5.** One fixed scan, noise seed 101. The dots show estimated equilibrium shifts at **11, 22 and 33 sites** in successive frames. All three panels use the same Hz scale. Only the left panel provides inputs to the spatial fit. The stored plane on the right is sampled on the same 64 × 64 grid as the middle panel for comparison.

<details>
<summary>View the 15 s comparison</summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/sparse_dark.png">
  <source media="(prefers-color-scheme: light)" srcset="results/sparse.png">
  <img src="results/sparse.png" alt="The 33 closest-plane readings, their spatial fit and the withheld reference at 15 s.">
</picture>

</details>

Look at the two lower lobes in the stored plane. At 15 s the fit still merges much of their contrast. A 64 × 64 output array gives us 4,096 predicted values at this height. It does not give us 4,096 independent observations.

We use a Gaussian process with a Matérn kernel to interpolate the six closest planes. The model treats nearby positions as more alike. At larger heights we pool the readings to estimate the plane mean and add a decaying copy of the lateral contrast at 2.3 Å. This continuation is an assumption about unmeasured structure. At each lateral pixel, a natural cubic spline joins the 15 estimates along *z*. [Sampling counts and fit details](docs/benchmark.md#four-acquisition-policies)

## 5. Convert Δf(*z*) to energy

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/spectra_dark.png">
  <source media="(prefers-color-scheme: light)" srcset="results/spectra.png">
  <img src="results/spectra.png" alt="Frequency shift and STM current from three pixels, with normal force and interaction energy inferred from frequency shift. The center and annulus pixels differ strongly in current and have similar energy curves.">
</picture>

**Figure 6.** Each column of the original stack supplies a pair of spectra. The upper panels show stored Δf and current at three pixels. The lower panels show the inferred normal force and interaction potential. Negative force points toward the sample. The curves shown near the surface use information from the full 30 Å range.

For conservative interactions, the frequency shift depends on the force over a tip oscillation. We use the finite-amplitude [Sader–Jarvis inversion](https://doi.org/10.1063/1.1667267) with *k* = 2,080 N/m, *f*₀ = 28,520 Hz and *A* = 40 pm. The implementation integrates Δf directly for *U*, with Δf set to zero beyond 30 Å and *U*(∞) = 0. A laterally uniform tail changes absolute energy but cancels in differences at the same height. [Equation, units and tail check](docs/benchmark.md#energy-tail-and-component-convention)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/integral_dark.png">
  <source media="(prefers-color-scheme: light)" srcset="results/integral.png">
  <img src="results/integral.png" alt="A minus B frequency difference versus height and partial energy integral versus upper limit.">
</picture>

**Figure 7.** Return to pixels A and B in Figure 3. At closest approach, Δf at A exceeds Δf at B by 3.06 Hz. The order reverses as the tip retracts. On the right we keep the observation height at **0 Å** and change only how much of the two stored curves we integrate. With a 5 Å upper limit, *U* at A minus *U* at B is −73.83 meV. With 30 Å it is −84.97 meV. These are **two individual pixels**, not regional averages.

[Wang et al. (2024), Eq. 1](https://par.nsf.gov/servlets/purl/10543782#page=4) used the same energy kernel for CoPc on **Ag(111)**. Here the substrate is **Au(111)**. Our adaptation of their interpolation and tail treatment increased the total error on these sparse readings. [Matched interpolation tests](docs/robustness.md)

## 6. How well does the sparse scan reproduce the energy map?

We apply the same inversion to the complete processed Δf stack to obtain a **dense reference**. Agreement with this reference tests the effect of sparse acquisition and reconstruction. It cannot establish that the inversion yields the true interaction energy.

Our [map criterion](protocol.json) has two parts. Total root-mean-square error (RMSE) must be ≤ **50 meV** across 0, 1, 2, 4 and 8 Å. For lateral contrast we subtract each plane’s own mean; RMSE must be ≤ **12.5 meV** across 0, 1 and 2 Å and below the error of a flat map (23.00 meV). We pool pixels and heights with equal weights. These are study tolerances, not a per-pixel resolution.

| At 15 simulated seconds · 6 noise runs |      Readings | Total RMSE (meV) | Contrast RMSE (meV) |    Map passes |
| :-------------------------------------- | ------------: | ---------------: | ------------------: | ------------: |
| Settled raster                          |           100 |            87.05 |               91.50 |           0/6 |
| Uniform sampling + interpolation        |           300 |            56.79 |               62.02 |           0/6 |
| **Fixed heights and sites**       | **300** |  **13.64** |    **12.433** | **6/6** |
| Adaptive allocation between heights     |           300 |            13.64 |              12.436 |           6/6 |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/cost_dark.png">
  <source media="(prefers-color-scheme: light)" srcset="results/cost.png">
  <img src="results/cost.png" alt="Total and near-contrast errors versus simulated time and reading count for four methods; bars show one standard deviation over six runs.">
</picture>

**Figure 8.** Error against simulated time and reading count. Bars give one standard deviation over six noise runs. The settled raster uses longer dwells. Uniform sampling spreads its readings over ten equally spaced heights. The fixed design uses the same schedule in each run; the adaptive design reallocates sites between heights after each pass. Several settings differ between methods, so this comparison cannot isolate the effect of PLL correction.

**15 s was the first tested checkpoint at which the fixed design passed.** We did not determine the minimum time. Neither baseline passed by 45 s, when the raster also reached 300 readings. The adaptive height rule passed at 15 s but failed in all six runs at its own 25 s stopping point. For this map, the fixed budget was more reliable than that stopping rule.

In a [separate replication](results/replication.json), the fixed scan passed 24/24 times at 15 s (exact 95% interval: 85.8–100%). Mean total and contrast errors were 18.57 and 12.404 meV. These are new noise draws on one volume, not independent tips or molecules.

## 7. Does a map that passes preserve the ordering of two regions?

After inspecting the [first six runs](results/regions.json), we chose a smaller difference to test. At *z* = 0, take the mean *U* in a disk of radius 1 Å about (9.95, 9.95) Å and subtract the mean in the annulus 1 < *r* ≤ 3 Å. The disk covers only 32 of 4,096 pixels on the scoring grid. Errors there contribute little to a map-wide average.

**The definition of a site matters.** In the dense inversion, the pixel at (10, 10) Å lies **12.85 meV below** the pixel at (12, 10) Å. The disk average lies **3.406 meV above** the annulus average. Neither comparison identifies an atom or measures a bond energy.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/decision_dark.gif">
  <source media="(prefers-color-scheme: light)" srcset="results/decision.gif">
  <img src="results/decision.gif" alt="Energy contrast at 5, 10 and 15 seconds. The fixed and active estimates use the same budget. The dense center-minus-ring difference is +3.41 meV; at 15 seconds the fixed mean is −1.30 and the active mean is +2.34 meV.">
</picture>

**Figure 9.** Dots mark sampled sites at the closest plane. The circles define the two regions. Each sparse map shows one run; the differences are means over 12 paired runs. We [specified the comparison](decision_protocol.json) before drawing these new noise seeds. All four designs used the same height sequence, dwell times, reconstruction and budget. Only the XY positions changed.

<details>
<summary>View the final frame at 15 s</summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/decision_dark.png">
  <source media="(prefers-color-scheme: light)" srcset="results/decision.png">
  <img src="results/decision.png" alt="At 15 s the fixed scan reverses the center–ring ordering, while active selection recovers its sign.">
</picture>

</details>

| Design at 15 s           | Mean disk − annulus | Sign agrees with dense reference | Map passes |
| :----------------------- | -------------------: | -------------------------------: | ---------: |
| Fixed whole-map design   |           −1.30 meV |                             0/12 |      12/12 |
| Scrambled Sobol          |           −3.19 meV |                             0/12 |       0/12 |
| Fixed concentric pattern |            +1.59 meV |                            12/12 |       0/12 |
| Active site selection    |            +2.34 meV |                            12/12 |       0/12 |

The two regional designs recovered the sign at 15 s but missed the whole-map criterion. Mean absolute error in the difference was **1.07 meV** for active selection, 1.82 for the concentric pattern and 4.70 for the fixed whole-map design. Even the active estimate was biased low. [All four estimates and intervals](docs/decision.md#matched-15-second-comparison)

### Did we need feedback during the scan?

Both regional designs reserve 72 of 300 readings and share their first 100 readings. The geometric design continues along concentric circles. The active design uses measured drive and phase to update the estimated disk–annulus and disk–corner differences. It ranks candidate sites by the expected reduction in uncertainty in those differences.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/feedback_dark.gif">
  <source media="(prefers-color-scheme: light)" srcset="results/feedback.gif">
  <img src="results/feedback.gif" alt="After 100 and 200 readings, the active controller selects four sites on the closest plane. An amber star marks each selection and the bars rank competing sites.">
</picture>

**Figure 10.** The star marks the next *planned* site. Four choices per near-surface plane are made together; new observations enter only after the batch. Replaying all **576 choices** (48 per scan × 12 scans) from the available history reproduced every command. [Selection rule](docs/decision.md#what-changes-between-scans)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/timing_dark.png">
  <source media="(prefers-color-scheme: light)" srcset="results/timing.png">
  <img src="results/timing.png" alt="Original scans: active matches the sign 10 out of 12 times at 10 seconds, and geometric zero. Separate 10-second repeats: live active 11, reused active sites 12 and geometric zero out of 12.">
</picture>

**Figure 11.** At the secondary checkpoint of 10 s (200 readings), active sampling recovered the sign in **10/12** runs, compared with **0/12** for the concentric pattern. At 15 s both recovered it in 12/12.

A [repeat-scan control](docs/decision.md#can-a-repeat-scan-reuse-an-earlier-trajectory) used 12 fresh paired runs per design. At 10 s the geometric pattern matched the sign 0/12 times, live replanning 11/12, and reuse of earlier active coordinates 12/12. Each reused schedule cost an earlier 15 s scan to learn. All readings were new.

The paired difference in absolute error, live minus reused, was **−0.08 meV** (95% interval −0.46 to +0.30). We found no clear advantage to replanning on this molecule. That does not establish equivalence or transfer to another specimen.

<details>
<summary><b>How sensitive is the sign to where we draw the circles?</b></summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/sensitivity_dark.png">
  <source media="(prefers-color-scheme: light)" srcset="results/sensitivity.png">
  <img src="results/sensitivity.png" alt="The contrast in frequency shift changes sign with height. The energy integral converges to +3.41 meV on the scoring grid and +2.48 meV on the stored grid.">
</picture>

The centered dense difference falls from **+3.41 to +2.48 meV** on the finer stored grid. The active sign counts at 10 and 15 s are unchanged. But moving the masks 0.5 Å left puts the reference near zero and the two grids disagree on its sign. Enlarging the annulus to 3.5 Å on the original grid reduces 15 s active agreement to **7/12**. These checks change the analysis, not the acquisition. See **Physics → Shift both masks** in the local explorer.

</details>

### Could we reserve fewer readings and pass both tests?

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/balance_dark.png">
  <source media="(prefers-color-scheme: light)" srcset="results/balance.png">
  <img src="results/balance.png" alt="For 0, 18, 36, 54 and 72 reserved readings the sign was correct 1, 5, 12, 11 and 12 times out of 12; only the zero-reservation design passed the map test.">
</picture>

In a separate 60-scan follow-up, reserving 36 readings recovered the sign in 12/12 runs but raised mean contrast RMSE from 12.407 to 12.647 meV. No nonzero allocation passed both tests in the same run. The fixed scan did so once.

**The limit matters.** At 12.75 rather than 12.50 meV, the same scans with 36 reserved readings would pass both tests **12/12** instead of **0/12**. This is a post hoc sensitivity check. We kept the original score. [All estimates and intervals](docs/decision.md)

<details>
<summary><b>Does waiting longer fix the sign?</b> Replay the original six fixed scans</summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/scan_dark.gif">
  <source media="(prefers-color-scheme: light)" srcset="results/scan.gif">
  <img src="results/scan.gif" alt="From 5 to 45 seconds, the fixed estimate gradually recovers the closest-plane center-minus-ring sign, reaching agreement in five of six runs.">
</picture>

At 15 s the fixed scan recovered the larger center-to-corners difference in 6/6 runs, but the center-to-ring ordering in 0/6. By 45 s the latter improved to 5/6. Its mean estimate was still only +0.75 meV. See **Scan replay** in the local explorer.

</details>

## 8. Can we isolate the apex interaction?

We subtract the mean energy in four corner regions at each height as a **bulk-tip proxy**. The **local residual** still includes any laterally varying interaction between the metal tip and molecule. It cannot by itself isolate the terminal atom or molecule. The center–annulus difference is unaffected by subtracting a common offset. [Which physical contributions survive subtraction?](docs/robustness.md#which-part-belongs-to-the-apex)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="results/fixed_dark.png">
  <source media="(prefers-color-scheme: light)" srcset="results/fixed.png">
  <img src="results/fixed.png" alt="At zero, one and two ångströms, compare the dense inversion, estimated total, corner background, local residual and 95 percent interval half-width for total energy.">
</picture>

**Read the maps from left to right.** The dense reference and the sparse estimate show total energy. Subtract the third column (corner mean) from the second to obtain the fourth (residual). The last column shows uncertainty in the total, not in that separation.

On synthetic data we know both components. With a uniform background, the corner method gave **3.53 meV** apex RMSE. With an asymmetric molecule and structured background, a spatially varying model improved apex RMSE from **11.50 to 6.67 meV**. Assigning the broad metal–molecule interaction to the apex instead reversed the ranking on identical readings. [Compare the models](docs/robustness.md#a-controlled-change-of-component-definition) · [How the controls work](docs/robustness.md)

## 9. Which uncertainties remain?

- **Noise.** We draw independent noise per reading using the file’s height profiles and assume 2 mrad phase noise. If shorter dwell instead raises noise, fixed passes **0/2** at 15 s. With the tested hidden drift it passes **2/2**. [Instrument sensitivity](docs/benchmark.md#noise-and-drift-sensitivity)
- **Coverage.** Nominal 95% intervals for total *U* covered **93.9–97.3%** of reference pixels on average by height in the replication. Full widths were 48–102 meV. They do not certify a 3.4 meV difference or the apex split. See **Scan replay → U uncertainty**.
- **Far field.** Replacing weak lateral variation above and including 5 Å by the plane mean changed near-surface energy contrast by **12.20 meV RMS**. A signal below the noise of one reading can still matter after integration. [Why the stopping rule failed](docs/benchmark.md#what-failed-and-why-it-matters)

## What would we measure next?

For a broad map of this volume, the fixed schedule met the stated criteria without live feedback. For a few-meV difference between small regions, those criteria were insufficient. Before applying the schedule on an instrument, we would measure the response to lateral and vertical steps and the dependence of noise on dwell time. A second tip or molecule would be needed to test transfer. The present runs do not establish that the 15 s schedule will work under those conditions.

## Reproduce

- **Read without installing software:** open [TipQUEST.html](TipQUEST.html) in a browser. The preview contains 38 image pairs, full profiles at two pixels, three-site spectroscopy and field statistics at all 3,001 heights. Load the original HDF5 locally to inspect every location and height. No upload or Jupyter server is involved.
- **Inspect the original data:** [Jupyter notebook](CoPc_Explorer.ipynb) · [Setup, input hashes and acquisition commands](docs/benchmark.md#reproduce).
- **Check the numbers:** [Primary results](results/metrics.json) · [Regional trials](results/decision.json) · [Repeat-scan control](results/reuse.json) · [Allocation sweep](results/balance.json) · [Spectra, rankings and grid checks](results/evidence.json).

```sh
# With the pinned environment installed, no original HDF5 or simulator needed:
python build_explorer.py --from-archive
python build_guide.py  # Plotly export requires Chrome or Chromium
python -m pytest -q
python run_robustness.py --show 15

# With the verified HDF5 and TipVoxel, acquire without a dense reference:
python scan.py --method fixed --seconds 15 --heights 0 1 2 4 8
python scan.py --method active --seed 2001 --seconds 15 --heights 0 1 2 4 8
```

### Sources and provenance

Eric Altman and Yunus Dogan wrote the [Challenge 3.5 problem statement](<https://github.com/KalininGroup/2026_ML_for_Microscopy/blob/main/3.%20Active%20Experiment/3.5_Chemical%20Interaction%20Mapping%20of%20Surfaces%20with%20Atomic%20Force%20Microscopy/3.5_README.md>). We adapted the [CoPc/Au(111) data by Dogan, Zahl, Altman &amp; Schwarz (2026)](https://doi.org/10.5281/zenodo.25105350) under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) and used [TipVoxel 1.1](https://github.com/yunusedogan/TipVoxel/tree/7e7827567af4ac62e67e88ad788c1be5f5c39daa) unchanged under PolyForm Noncommercial 1.0.0. The original HDF5 and simulator are not bundled. OpenAI Codex assisted substantially with implementation, experiments, testing, figures and writing under participant direction. See the [original credits and disclosures](submission/checklist.md#provenance-and-integrity).

### Hackathon archive

The [December 17, 2026 snapshot](https://github.com/uegn/TipQUEST/tree/587b3325d233b1c0f48dcee51b31a51f4cdc06b2) contains the original code, results and README. The [submission materials](submission/) on this branch use updated links for the TipQUEST repository and Pages site: [two-minute film](submission/overview.mp4) · [transcript](submission/script.md) · [two-page report](submission/summary.pdf) · [original offline explorer](submission/CoPc_Explorer.html). The original [hosted film](https://uegn.github.io/TipQUEST/overview.mp4), [report](https://uegn.github.io/TipQUEST/summary.pdf) and [interactive replay](https://uegn.github.io/TipQUEST/) are separate from the TipQUEST download above.
