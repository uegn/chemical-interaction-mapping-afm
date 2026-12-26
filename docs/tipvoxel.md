# What happens between a position command and a reading?

[Return to the study](../README.md) · [Offline explorer](../TipQUEST.html) → **2 · TipVoxel** · [Step-test records](../results/instrument.json)

In a constant-height image we usually assign one Δf value to each pixel. That convention hides a timing question. When the instrument reports a frequency, how much of the response still comes from the preceding pixel?

We can separate the two contributions in a software test because we know the equilibrium shift at the destination. On a microscope we would need a reference, for example a longer dwell at the same site under stable conditions.

## 1. What supplies the signal?

The [CoPc/Au(111) file](https://doi.org/10.5281/zenodo.25105350) contains two processed volumes: Δf and tunneling current. At a fixed position a direct lookup always returns the same clean values. The **Linked maps** view makes this lookup visible. It does not simulate a moving probe.

The [TipVoxel dynamics model](https://github.com/yunusedogan/TipVoxel/blob/7e7827567af4ac62e67e88ad788c1be5f5c39daa/docs/Probe_Dynamics.md) treats those volumes as equilibrium signals. It does not calculate a force from atomic coordinates. Nor does it generate the molecule, decide where to scan, or infer an energy.

| Stage | What happens during one dwell? |
|:--|:--|
| Scan program | Sends one requested position in Å and one dwell time in seconds. |
| Scanner model | XY changes immediately. The modeled vertical position relaxes toward the command. A specified drift velocity can shift the actual position. |
| Signal lookup | At the modeled position the file supplies equilibrium Δf and current. During a vertical move the equilibrium frequency can change throughout the dwell. |
| Oscillator and PLL | A driven, damped mode responds to the detuning between resonance and drive. Phase error drives a proportional–integral controller. Each dwell starts from the previous oscillator and controller state. |
| Readout | At the end of the dwell TipVoxel reports the drive shift, phase error, amplitude and current. Current follows the final position directly; there is no current-amplifier model. This is an endpoint, not a dwell average. |
| Our measurement code | Adds noise to drive, phase and current. It keeps those channels, the command, index and timing. It withholds amplitude, the actual position and diagnostic values. |
| Our reconstruction | Estimates equilibrium Δf from drive and phase, interpolates the sparse observations and inverts the resulting spectra. It never uses the stored current as a force signal. |

## 2. Move once, then keep reading

The [diagnostic script](../src/afm/characterize.py) first places the probe at equilibrium above A. It then repeats the command for B at 10 ms intervals. In the [Python API](https://github.com/yunusedogan/TipVoxel/blob/7e7827567af4ac62e67e88ad788c1be5f5c39daa/docs/Python_API.md) the sequence is equivalent to:

```python
# sim is an open TipVoxel session on the clean CoPc file, without drift.
sim.reset(10, 10, 0)                           # A, at equilibrium
first = sim.measure(2, 2, 0, 0.010)            # B, after 10 ms
second = sim.hold(0.010)                      # B, after 20 ms in total
print(first.frequency_shift_hz, second.frequency_shift_hz)
```

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../results/tipvoxel_dark.gif">
  <source media="(prefers-color-scheme: light)" srcset="../results/tipvoxel.gif">
  <img src="../results/tipvoxel.gif" alt="The XY command ends at the corner while the drive is still settling.">
</picture>

Read the blue curve against the dashed reference at B (−5.037735 Hz). The dotted line on the image joins the commanded sites; no intermediate XY readings were taken.

| Time at B | Drive shift | Drive minus reference | Interpretation |
|--:|--:|--:|:--|
| 10 ms | −3.223 Hz | +1.814 Hz | The drive still reflects A. |
| 20 ms | −4.015 Hz | +1.022 Hz | Same coordinates, different reading. |
| 60 ms | −5.029 Hz | +0.009 Hz | The error is briefly below 0.035 Hz. |
| 90 ms | −5.081 Hz | −0.044 Hz | The drive has overshot. |
| 110 ms | −5.069 Hz | −0.031 Hz | All remaining samples through 250 ms stay within the tolerance. |

The distinction between **first crossing** and **remaining within tolerance** explains why we report 110 ms instead of 60 ms. The threshold is a diagnostic choice, not a measured bandwidth. No noise was added in this test.

## 3. Change height instead of XY

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../results/dynamics_dark.png">
  <source media="(prefers-color-scheme: light)" srcset="../results/dynamics.png">
  <img src="../results/dynamics.png" alt="Three saved step tests: one lateral move and two changes of height.">
</picture>

In **2 · TipVoxel**, select **Raise z** or **Lower z**. The left plot shows the zero-drift model for the stage; the right shows the recorded PLL endpoints. For a step from 1 to 3 Å, the modeled height after 15 ms is about 2.26 Å:

$$
z_s(t) = z_{\rm cmd} + [z_s(0)-z_{\rm cmd}]\exp(-t/\tau_z),\qquad \tau_z=15\ \mathrm{ms}.
$$

Here, unlike the XY example, the difference from the final reference includes the motion of the stage. The equilibrium shift at the instantaneous position is not necessarily the final shift. The three tests took 110 ms (XY), 120 ms (up) and 130 ms (down) to remain within 0.035 Hz at the sampled times. They do not establish a settling bound for every possible move.

The file supplies the resonance frequency (28,520 Hz) and oscillation amplitude (40 pm). The stage time constant, *Q* = 3,000 and PLL gains (8 Hz/rad and 300 Hz/(rad·s)) are simulator settings. They were not fitted to the microscope that acquired the stack. See [Wagner](https://arxiv.org/abs/1810.04237) for the oscillator model.

## 4. Read the first three entries of a scan

Now leave the diagnostic. In **3 · Sparse sampling**, select **Reading 2**. These are the [archived observations](../viewer/fixed_scan.csv.gz) from a different sequence: the fixed scan, seed 101, with added noise. All three commands have *z* = 0 Å.

| Reading | (x, y) in Å | Dwell | Elapsed | Drive shift | Phase error | Estimated equilibrium Δf |
|--:|:--|--:|--:|--:|--:|--:|
| 1 | (9.95, 9.95) | 135 ms | 135 ms | −2.075 Hz | +1.18 mrad | −2.075 Hz |
| 2 | (4.70, 4.70) | 35 ms | 170 ms | −4.474 Hz | −142.72 mrad | −4.836 Hz |
| 3 | (15.20, 15.20) | 35 ms | 205 ms | −4.283 Hz | −27.86 mrad | −4.191 Hz |

For reading 1 we accept the drive after the long dwell. For reading 2 the PLL has had only 35 ms to respond. Starting from the measured drive and phase at the end of reading 1, we ask: **what constant equilibrium shift at site 2 would produce the new drive and phase?**

The [linearized PLL estimator](../src/afm/reconstruct.py) solves that question with a noise-weighted fit. It estimates −4.836 Hz, a correction of −0.362 Hz. The correction at the third site has the opposite sign. There is no single offset to subtract from an entire image. The method assumes near-lock dynamics and negligible motion in *z* during these short lateral dwells. The last column is a calculation, not a second measurement.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../results/sparse_dark.png">
  <source media="(prefers-color-scheme: light)" srcset="../results/sparse.png">
  <img src="../results/sparse.png" alt="Thirty-three estimates at the closest height, their spatial interpolation and the withheld image.">
</picture>

After the first 11 commands the scan changes height. It returns to the closest plane in each of two later passes. At 15 s the fit on this plane uses 33 values from the last column, not all 300 observations. The other 267 contribute to the spectra through the other 14 heights. Figure C is available only for comparison.

## 5. What would need checking at the microscope?

- **Time.** The [measurement layer](../src/afm/measure.py) discards the single free reset observation and charges every dwell. TipVoxel does not charge for XY motion or flyback. It omits scanner creep, tip changes and loss-of-lock detection. A simulated second is not necessarily a second of instrument time.
- **Noise.** TipVoxel’s dynamics path is clean. Our nominal model adds one independent Gaussian draw per channel per endpoint, using the file’s height-dependent noise profiles for current and drive and an assumed 2 mrad SD for phase. Changing the dwell does not change that SD in the primary test. In a separate test with noise scaled as the inverse square root of dwell, the fixed design failed the map criterion in both runs at 15 s. [Noise and drift tests](benchmark.md#noise-and-drift-sensitivity)
- **Benefit of correction.** For the adaptive height design, replaying the same 15 s observations without correction increased mean total / contrast errors from 13.64 / 12.44 to 14.60 / 12.53 meV. At 45 s the raw drive gave slightly lower total error. These comparisons hold the acquired observations fixed; they do not rerun site selection. [Reconstruction controls](benchmark.md#what-failed-and-why-it-matters)

**Continue:** [From a fitted plane to a spectrum and an interaction energy](../README.md#4-reconstruct-a-plane-then-a-spectrum).
