# Brief: Challenge 3.5, Chemical Interaction Mapping of Surfaces with AFM

You are taking on challenge 3.5 of the 2026 ML for Microscopy hackathon (challenge authors: Eric Altman and Yunus Dogan, Yale). This brief gives you the task, what has already been checked about the simulator and the data, the rules that keep the result honest, and what to deliver.

Statements marked **verified** were checked on 2026-12-16 against TipVoxel v1.1.0 (commit `7e78275`) and the Zenodo file. Statements marked **derived** follow from the documented equations but were not measured. Everything else is a starting hypothesis for you to test.

## The task

From the challenge page:

> The challenge is to develop an imaging algorithm that reconstructs the quantitative tip-sample potential energy surface with as few measurements as possible and high statistical confidence. The algorithm should account for microscope dynamics and distinguish the different contributions to the interaction potential.
>
> Expected output: An imaging algorithm to reconstruct the tip-sample potential energy surface in the shortest possible time. The reconstruction should distinguish interactions at the tip apex from contributions of the bulk tip.

In practice: build an active-acquisition algorithm that drives a simulated FM-AFM/STM, choosing where to measure (x, y, z) and how long to dwell, and converts the readings into a potential energy U(x, y, z) in energy units, with uncertainty, split into a long-range part (bulk tip) and a short-range part (tip apex). Minimise total simulated acquisition time.

The challenge page specifies no numerical scoring rule, baseline or leaderboard. The benchmark below is our proposed way to demonstrate the trade-off between accuracy, time and measurement count, not an official scoring system.

## Execution strategy

Recommended Codex effort for the end-to-end run: **Extra High** (`xhigh`) if available, or **High** if time or usage is tight. This is a launch setting, not a condition for starting.

1. Read the simulator sources, verify the local dataset, run the headless tests and time representative calls. Measure settling with XY and Z steps. Use wall-clock timings to plan feasible runs; only simulated dwell counts as acquisition time.
2. Freeze the evaluation protocol below before optimising. Get a small, reproducible settle-and-read baseline working end to end on the real simulator, from commands through potential maps and scores. Check the inversion against a known analytic potential before trusting its output.
3. Keep a runnable checkpoint at each milestone. Add the other baselines, then improve the acquisition policy iteratively. Prioritise scientific correctness, then demonstrated speedup, then presentation. Reserve time for independent validation and submission materials before the deadline. If compute is tight, reduce exploratory variants first, not the fairness of the comparisons.

## Resources

- [Challenge 3.5](https://github.com/KalininGroup/2026_ML_for_Microscopy/blob/main/3.%20Active%20Experiment/3.5_Chemical%20Interaction%20Mapping%20of%20Surfaces%20with%20Atomic%20Force%20Microscopy/3.5_README.md) · [2026 submission agenda](https://kaliningroup.github.io/mic_hackathon_3/agenda/) · [Hackathon FAQ](https://kaliningroup.github.io/mic_hackathon_3/faq/)
- Simulator: https://github.com/yunusedogan/TipVoxel (PolyForm Noncommercial 1.0.0). Read `README.md`, `docs/Python_API.md`, `docs/Probe_Dynamics.md`, `TipVoxel_API.py` and `probe_dynamics.py` before designing anything. The last two are short and are the ground truth for how the simulator behaves.
- Dataset: https://doi.org/10.5281/zenodo.25105350 (CC BY-NC 4.0), one file, `CoPc_Current_FrequencyShift_clean.h5`, 286,240,479 bytes, SHA256 `441277179fea0e882d7c50afa135e35f4babb768d755e1be87d7068359a32398`. It holds tunnelling current and frequency shift for cobalt phthalocyanine on Au(111).
- Force inversion: Sader and Jarvis, https://doi.org/10.1063/1.1667267. Oscillator and PLL equations: Wagner, https://arxiv.org/abs/1810.04237.

## How the simulator behaves (verified from the source)

`TipVoxel_API.Simulator` is a stateful, headless session. `reset(x, y, z)` places the probe at equilibrium. `measure(x, y, z, dwell_s)` advances the state and returns one end-of-dwell reading: `current_na`, `frequency_shift_hz` (the PLL drive shift, not the equilibrium value), `amplitude_pm`, `phase_error_rad`, and the commanded position. `hold(dwell_s)` repeats the last command. Positions are in Å, times in seconds.

- XY commands take effect instantly. Z follows first-order settling with τ_z = 15 ms.
- The cantilever is one driven mode with Q = 3000 and f0 = 28,520 Hz, tracked by a PI phase-locked loop (Kp = 8 Hz/rad, Ki = 300 Hz/(rad·s)). Q, τ_z and the gains are illustrative defaults set in the constructor.
- Current is the map value at the actual position, with no amplifier lag.
- Drift is a constant velocity set in the constructor, zero by default. The true drifted position appears only in the diagnostics.
- Cost is cumulative dwell (`elapsed_time_s`). There is no flyback or approach overhead. `reset()` costs nothing.
- Readings are noise-free. The dynamics path uses the clean volume, and the exported metadata says `noise_applied: false`.
- Commands, and drifted positions, outside the stored bounds raise an error.
- A `Simulator` instance is not thread-safe. Use one per worker process.

**Derived:** linearising the PLL equations around lock gives closed-loop poles near −40 ± 17i s⁻¹, a time constant of about 25 ms. Together with Z settling, an equilibrium-quality Δf reading needs roughly 100 to 150 ms after a move. At 100 ms per point the full 200 × 200 × 3001 grid would take about 139 days of simulated time. Confirm the settling behaviour with a step test before relying on these numbers.

Each reading exposes amplitude, phase error and drive shift, so the oscillator and PLL state can be recovered from it (the integral term is drive shift minus Kp × phase). That means there are two ways to account for dynamics: wait for settling, or model the transient and estimate the equilibrium Δf from short dwells. The second is where time can be saved.

## What the data looks like (verified)

- Array order is `[y, x, z]`, 200 × 200 × 3001, float32. X and Y span 0 to 19.9 Å at 0.1 Å spacing. Z spans 0 to 30 Å at 0.01 Å spacing. Z is relative to the closest measured plane, not an absolute tip-sample distance.
- Root attributes include `spring_constant` = 2080 N/m, `resonance_frequency` = 28520 Hz, `oscillation_amplitude` = 40 pm and `bias_voltage` = 1 mV. `Simulator.get_metadata()` does not expose the spring constant, so read it from the HDF5 root attributes. With it, the potential can be reported in eV.
- Δf ranges from −7.24 to +1.91 Hz. Its lateral mean is −4.1 Hz at z = 0, reaches a minimum of −4.77 Hz at z = 0.8 Å, and is −3.2 Hz at 2 Å, −1.27 Hz at 5 Å, −0.42 Hz at 10 Å and −0.08 Hz at 20 Å.
- The lateral standard deviation of Δf is 1.8 Hz at z = 0, 0.49 Hz at 2 Å, 0.18 Hz at 3 Å, 0.046 Hz at 5 Å and 0.011 Hz at 10 Å.
- At z = 30 Å, Δf equals −0.01 Hz at every (x, y). The upper range has been processed to a common value, so do not read physics into the shape of the tail near 30 Å.
- Current is nonzero only below z ≈ 3 Å and is exactly zero from 3 Å up. Its maximum is 0.098 nA.
- The file carries empirical noise profiles in `/Noise/<channel>/zMeasured` and `sigmaMeasured` (38 points each). Δf noise is 0.035 to 0.048 Hz. Current noise is 1 × 10⁻⁴ to 5 × 10⁻⁴ nA.

**Hypothesis to test:** above about 5 Å the lateral variation of Δf is comparable to or smaller than single-reading noise. A shared background curve there might free up lateral sampling time below 5 Å. Check whether that approximation biases the reconstructed potential. The statistics here motivate the design; do not use them as free calibration data or hard-code a reference curve.

## Rules that keep the result honest

The simulator makes several shortcuts available that a real microscope does not. A result that uses them answers a different question, so enforce these in code, in a thin measurement layer that the acquisition algorithm must go through.

1. Call `reset()` once per run at a declared start position. Discard its free equilibrium reading. Do not carry observations between independent runs.
2. Expose only the measurement layer's versions of `measure()` and `hold()` readings plus declared scalar instrument attributes (spring constant, f0, amplitude, bias, bounds). Keep `CleanDataReader`, diagnostics and direct reads of the signal volumes in evaluation only. The layer may read noise profiles. Do not leak clean values through history or redundant channels: omit absolute resonance or recompute it from noisy Δf.
3. Report both clean (m = 0) and noisy (m = 1) results. For the primary noisy benchmark, add independent Gaussian draws per channel and end-of-dwell reading: S = S_clean + m·σ(z)·ξ. Interpolate the file's σ profiles with PCHIP, holding endpoint values outside calibration; document the z used. Independent repeats are our assumption, not TipVoxel's coordinate-seeded Point Query behaviour. If using amplitude or phase, specify and justify noise for those channels too.
4. Enforce the same justified positive minimum dwell for moves and holds across all methods. TipVoxel does not model detection bandwidth. Repeat the noisy comparison with a dwell-dependent model, e.g. σ(z,t) = σ(z)·√(t_ref/t) for a declared reference dwell. Label this a sensitivity test, not a measured law. Report whether any speedup depends on taking many very short readings.
5. Do not modify the simulator. Pin its commit and record it. A validated surrogate is fine for development, but all reported acquisition benchmarks must use `TipVoxel_API.Simulator`.
6. Count every move-and-measure and hold, including calibration, scouting, averaging and drift checks. Report cumulative simulated seconds and measurement count. Never use a dense reference, test scores or true drift to select the next command or stop a run.

## Physics starting points

- Convert Δf(z) to force and potential with the Sader-Jarvis inversion, which handles the finite amplitude. The small-amplitude relation Δf ≈ −(f0 / 2k)·dF/dz is a useful cross-check.
- The inversion integrates from z to infinity, but the data stops at 30 Å. A laterally uniform tail can shift absolute U by an amount that depends on height while leaving same-height lateral contrast unchanged. State the energy reference and tail assumption, use the same convention for all methods, and quantify sensitivity to an alternative.
- For the apex-versus-bulk split, the usual physical picture is that the bulk tip contributes long-range van der Waals and electrostatic forces that vary slowly and are nearly site-independent, while the apex contributes short-range forces that decay within a few Å and carry the lateral contrast. Two common routes are fitting a long-range model with an unknown z offset (for example sphere-plane van der Waals) and subtracting a reference curve taken over bare substrate. They give different answers. Pick one, justify it, and report how much the choice matters.
- Current responds instantly in XY and decays quickly with z, so it is a cheap scout for where the molecule is and a possible reference for drift. It is available only below about 3 Å.
- Test robustness with nonzero drift, since the algorithm cannot see the true position.

## Acquisition design

Investigate physics-informed active learning: for example, fit a shared long-range background, represent short-range variations with a low-rank spatial-height model, and use current scouting to guide refinement. Consider choosing each location and dwell by expected reduction in potential uncertainty per simulated second. Compare transient-aware estimation with waiting for settling. These are candidates, not mandatory architectures. Choose the simplest approach supported by measurements.

Implement a stopping rule based on information available during acquisition, with a fixed budget cap. Test whether the claimed accuracy was actually reached at that stop. Distinguish this from the first time an offline evaluator sees the target crossed.

## Ground truth and evaluation

The dataset contains no force or potential maps, so there are two kinds of truth and you need both.

- **Dense reference on the real data.** Apply your inversion to the full clean Δf volume. Comparing the sparse reconstruction with this reference measures sampling efficiency. It says nothing about whether the inversion or the split is right.
- **Synthetic ground truth.** Build an HDF5 file in TipVoxel's format (see "HDF5 data format" in its README, plus the resonance and amplitude root attributes) from a known analytic potential with separate short-range and long-range terms. Compute Δf with the exact finite-amplitude FM-AFM expression, run the same simulator on it through `data_path`, and score the recovered U, short-range part and long-range part against the known ones.

### Freeze the benchmark before tuning

Commit a small evaluation configuration with the scoring grid, heights, weights, common time and count budgets, drift cases, noise assumptions, development and held-out seeds, and numerical success thresholds. Justify the thresholds independently of observed speedups. Use held-out runs for the final comparison, not for tuning or interval calibration.

- Report total U RMSE in meV and, separately, lateral-contrast RMSE in meV at several fixed heights, including the near-surface region. For contrast, subtract each map's own lateral mean at that height before comparing. A good fit to the background alone must not qualify as success.
- On synthetic data also score apex and bulk RMSE separately against their known values. On real data describe the split as model-dependent, not uniquely identified ground truth.
- Across independent noise seeds report empirical coverage **and width** of nominal 95% intervals by height, plus run-to-run variability and the number of seeds. State which uncertainties the intervals include. Distinguish agreement with the dense reference from coverage of known synthetic truth.
- Plot error versus simulated seconds and versus measurement count. Report time and count to meet the predeclared total-energy and contrast targets together. If a method never meets them, report “not reached” at its tested budget, not an extrapolated speedup.

### Matched comparisons

Run three baselines under the same measurement rules, starting conditions and evaluation protocol:

1. A settle-and-read raster with dwell justified by the step tests.
2. Uniform subsampling with interpolation.
3. A fixed, non-adaptive physics-informed sparse design using the adaptive method's reconstruction and transient estimator. Fix its locations and dwell schedule before observing the sample.

Compare at matched time and separately at matched count. Use the third baseline to isolate adaptivity. For other claimed gains, disable one feature at a time (e.g. current guidance or transient correction) and show the effect at matched cost. Report losses as well as wins.

## Deliverables

- A Python package under `src/` with the measurement layer, the inversion, the acquisition algorithm and the evaluation, plus scripts that reproduce every reported number from a clean checkout.
- Tests that cover analytic inversion, one reset, hidden clean values, minimum dwell, reproducible noise and complete time/count accounting for moves and holds.
- A `README.md` that states the method, the assumptions (noise model, tail, split, spring constant), the headline result (time to reach a stated accuracy, against the baselines), and figures: error versus time, maps of total, short-range and long-range U at a few heights, uncertainty maps, and where the algorithm chose to measure.
- Small result files (metrics as JSON, figures as PNG) committed under `results/`. Scratch output goes in `runs/`, which is git-ignored.

### Hackathon submission materials

The 2026 agenda lists **17 December 2026, 11:59 PM EST** as the submission deadline. It calls for a 1–2 page summary (Google Docs preferred), a roughly two-minute video and a GitHub or shared-drive code link. Prepare the following in `submission/`:

- A 1–2 page summary explaining the problem, method, matched comparisons, uncertainty and limitations. Use measured results and cite the dataset, simulator and physics sources.
- Presentation-ready figures and a timed two-minute narration script identifying what to show at each step. Reuse the reproducible figures. A script is not a finished video; flag recording or rendering as outstanding if no video exists.
- A short checklist with the code link if available, reproduction instructions, data access and remaining submission steps. Make the code and results ready for open sharing per the FAQ; link to the separately licensed inputs rather than bundling them. Do not submit to organisers on the user's behalf.

## Environment and conventions

- The repository is `C:\Users\phatm\chemical-interaction-mapping-afm` on Windows 11, with Git Bash and PowerShell. If you are running somewhere else, use the repository root you were given.
- **Local dataset ready:** `C:\Users\phatm\chemical-interaction-mapping-afm-data\CoPc_Current_FrequencyShift_clean.h5` (size and SHA256 verified on 2026-12-16). Reuse it read-only via `data_path`; do not download another copy. Default to the sibling `chemical-interaction-mapping-afm-data` directory and allow a path override for other machines. For clean checkouts, document how to obtain missing inputs and verify the SHA256 above. Do not overwrite a mismatched file.
- Keep the dataset and the pinned TipVoxel clone outside the repository in that data directory. Both have noncommercial licences. Never commit either. Keep everything out of OneDrive.
- Only Python 3.14 is installed. TipVoxel recommends 3.9 to 3.13. Create `.venv` in the repository. h5py 3.16, NumPy 2.5.5 and SciPy 1.18.1 install on 3.14 and open the file (verified). Run TipVoxel's headless tests (`test_tipvoxel_api.py`, `test_probe_dynamics.py`) to confirm the simulator works on this Python.
- There is no GPU. The machine has 8 logical cores and 31 GB of RAM.
- Commit as you go with plain messages. Push only if a remote named `origin` already exists. Do not create repositories or change remotes.
- Stay within this brief. If you see a worthwhile extension, propose it in your report instead of building it.

## What to report back

Lead with the measured outcome against all three baselines, including any targets missed. If the adaptive method loses, investigate why. Never invent results or imply an unmeasured speedup. Distinguish verified claims from inferences, explain failed approaches and rejected hypotheses, and list any unresolved questions for the organisers (e.g. scoring or what counts as apex versus bulk). State what is ready to submit and what remains. Work through to the end without checking in, and record every assumption in the README. Stop early only if you hit something that only the user can decide.
