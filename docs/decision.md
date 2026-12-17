# Does a good map get a small energy difference right?

**Not necessarily.** On the same CoPc volume, the fixed scan passed the whole-map
test on 12/12 new noise draws but reversed the center–ring ordering on all 12.
Moving 72 of the 300 readings toward regional decisions recovered the ordering on
12/12, **but passed the map test on 0/12**. A fixed geometric stencil also
recovered the sign. Feedback reduced the observed magnitude error; these trials
do not show that feedback was necessary to get the sign right.

## What the test measures

The [exploratory result](../results/regions.json) on the original six runs
motivated the choice of region and design. We then [froze the regional comparison](../decision_protocol.json)
in commit `1baf620` before testing four methods on paired noise seeds 2001–2012.
This is a new noise sample, **not** an unseen molecule or an independent
measurement of chemical energy. The comparator is the project's dense inversion
of the processed clean frequency-shift volume, not direct energy ground truth.

At the closest measured plane (relative *z* = 0 Å), the gap is the **arithmetic
mean** of total potential in a disk minus that in an annulus. On the 64 × 64
grid, the disk contains 32 pixels within 1 Å of (9.95, 9.95) Å; the annulus
contains 284 pixels at radii greater than 1 and at most 3 Å. The dense value is
**+3.406 meV**: the center has higher potential. A spatially constant offset
cancels. The masks are geometric proxies, not assignments to atoms or bonds.
A zero estimate does not count as sign agreement.

The separate [whole-map test](../protocol.json) requires all three conditions:
total RMSE ≤ 50 meV across *z* = 0, 1, 2, 4, 8 Å; plane-demeaned contrast RMSE
≤ 12.5 meV across 0, 1, 2 Å; and contrast error below that of a flat prediction.
Pixels and listed heights carry equal weight. These are engineering thresholds,
not an official scoring rule. A small disk can contribute little to pooled RMSE.

## Matched 15-second comparison

Each row summarizes 12 complete sessions, not 12 pixels. Energies and errors
are in meV; ± denotes sample SD across noise draws. The final columns give
mean pooled RMSEs and the count passing the whole-map test.

| Method | Center − ring | Bias | MAE | Right sign | Total | Contrast | Map passes |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed | −1.297 ± 0.646 | −4.702 | 4.702 | 0/12 | 19.714 | 12.417 | 12/12 |
| Sobol | −3.185 ± 0.624 | −6.591 | 6.591 | 0/12 | 19.176 | 12.652 | 0/12 |
| Targeted stencil | +1.585 ± 0.551 | −1.820 | 1.820 | 12/12 | 20.797 | 13.795 | 0/12 |
| Active | +2.337 ± 0.807 | −1.069 | 1.069 | 12/12 | 20.674 | 13.553 | 0/12 |

The prespecified paired change in absolute error, **active minus fixed**, was
**−3.633 meV** (95% paired *t* interval −4.138 to −3.129). The exact two-sided
95% binomial intervals for 12/12 and 0/12 are 73.5–100% and 0–26.5%.
Even active's 95% interval for its **mean estimate** (+1.824 to +2.849 meV)
misses the dense value: reproducible sign is not unbiased energy estimation.

### What changes between scans

All methods use the [same metered session](../src/afm/measure.py), unchanged
TipVoxel, nominal noisy scenario and [reconstruction](../src/afm/reconstruct.py).
One unobserved reset starts each session. Each of three packets visits the same
15 heights in order. Per plane, the first dwell is 135 ms and the remaining
dwells are 35 ms: 45 long and 255 short readings, exactly **15 simulated seconds**.
There is no early stop, uncounted scout, or charge for XY travel or compute in
this simulator. At matched reading index the arms share noise draws, not
necessarily XY sites or instrument states.

- **Fixed** uses the original greedy reduction of integrated spatial variance
  on a 19 × 19 candidate grid. **Sobol** uses an independently scrambled
  low-discrepancy sequence per plane (seed 31337 + plane index).
- **Targeted** replaces the last four positions at each of the six closest
  planes (0, 0.5, 1, 1.6, 2.3, 3.2 Å) in each packet. The other positions
  retain the fixed sequence's prefix. Its 12 extra sites per plane interlace
  four positions each at radii √0.5, √3 and √7 Å.
- **Active** shares the targeted first packet. After 100 and 200 paid readings
  it estimates center–ring and center–corners gaps from the current map.
  Corners have both coordinate offsets ≥ 7.5 Å in absolute value. It chooses
  the next local sites greedily from concentric circles and corner positions,
  conditioning on earlier locations, the planned general sites for that plane
  and any new local sites already chosen. Only previous packets supply signal
  values. Of 72 reserved readings, **24 are initial stencil sites and 48 are
  feedback-selected**. There were 11 distinct full XY schedules across the 12
  active runs, versus one apiece for the other designs.

The [active score](../src/afm/decision.py) ranks each candidate by the sum, over
the two gaps, of its expected reduction in gap variance divided by the current
squared gap plus the plane's gap variance and a small numerical floor. It uses
ordinary kriging with an unknown intercept, a Matérn-3/2 spatial kernel, the
observed plane's estimated signal power and the linear energy sensitivity of
that height. This favors uncertain, small differences. It is a design
heuristic, **not** a calibrated probability of correct ordering. No dense
values or scores enter site selection or estimation.

### Secondary checks

- At 5 / 10 / 15 s, active got the sign right on 0 / 10 / 12 runs; the
  geometric stencil on 0 / 0 / 12. These are prefixes of the same trajectories.
- Changing the outer radius to 2.5 Å gave active 12/12, but 3.5 Å gave 7/12.
  All methods recovered the much larger center–corners sign (−84.043 meV).
  Active's center–corners MAE was **9.908** versus **2.410** for fixed.
- Reconstructing the same logs without PLL correction raised active's mean
  contrast RMSE from 13.553 to 13.903 meV but lowered its ring MAE from
  1.069 to 0.819 meV. This replays the measurements, **not** what the
  controller would have chosen without correction.

## Separate post-primary allocation sweep

After seeing that trade-off, we [specified a follow-up](../balance_protocol.json)
in commit `283f371` before collecting 60 more sessions (paired seeds
2201–2212). At each near plane in each packet we reserved *k* of the final
positions, hence 18*k* readings overall. The first packet takes the first *k*
stencil sites; later packets make *k* successive active choices, conditional on
each arm's own history. The endpoints are the unchanged fixed and active
policies. No other parameters, thresholds or cost changed.

**Joint** means both a correct sign and a map pass **in the same run**.
The intermediate allocations achieved neither a joint success nor a map pass
on any of these seeds. Even the smallest nonzero allocation had a best
contrast RMSE of 12.517 meV, narrowly above 12.5. Total error was below
50 meV in every run.

| Slots | Reserved reads | Mean gap | MAE | Right sign | Total | Contrast | Map passes | Joint |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0 | −1.199 | 4.605 | 1/12 | 21.505 | 12.407 | 12/12 | 1/12 |
| 1 | 18 | −0.242 | 3.648 | 5/12 | 21.612 | 12.605 | 0/12 | 0/12 |
| 2 | 36 | +1.983 | 1.630 | 12/12 | 21.674 | 12.647 | 0/12 | 0/12 |
| 3 | 54 | +1.367 | 2.070 | 11/12 | 21.865 | 12.935 | 0/12 | 0/12 |
| 4 | 72 | +2.063 | 1.415 | 12/12 | 22.247 | 13.544 | 0/12 | 0/12 |

At 36 reserved readings, the paired changes versus fixed were −2.975 meV in
absolute ring error (95% *t* interval −3.493 to −2.457) and +0.240 meV in
contrast RMSE (+0.211 to +0.268). More reserved readings did not monotonically
improve the sign or MAE. The joint 95% exact interval is 0.2–38.5% for fixed
and 0–26.5% **per** nonzero allocation. These small, descriptive comparisons
do not establish impossibility, an optimal allocation, or transfer to another
specimen. No multiplicity adjustment was made. The cohorts are not pooled,
and uncertainty over simulated noise excludes model and specimen uncertainty.

### How much does the 12.5 meV limit matter?

This is an **exploratory re-score after seeing the results**. Keep the original
50 meV total limit, the flat-map comparison and the same center–ring sign test.
Change only the near-contrast limit, and check all conditions together in each
of the 60 [saved trials](../results/balance.json). No scans are added.

| Contrast limit | 0 reserved | 18 | 36 | 54 | 72 |
|---|---:|---:|---:|---:|---:|
| **12.50 meV (original)** | 1/12 | 0/12 | 0/12 | 0/12 | 0/12 |
| 12.75 meV | 1/12 | 5/12 | 12/12 | 0/12 | 0/12 |
| 13.00 meV | 1/12 | 5/12 | 12/12 | 10/12 | 0/12 |
| 14.00 meV | 1/12 | 5/12 | 12/12 | 11/12 | 12/12 |

The increase in error is real for these runs. Whether that increase disqualifies
a map depends on the intended use. The [interactive chart](https://uegn.github.io/chemical-interaction-mapping-afm/?view=decision)
recomputes the counts; these alternatives do not replace the prespecified result.

## Reproduce

From the repository root, use the [project setup](../README.md) and pinned
external inputs. The runners verify the dataset hash and simulator checkout.

```sh
python run_decision.py --workers 5
python run_balance.py --workers 5
python -m pytest tests/test_decision.py -q
```

Both runners accept `--stage acquire` to generate the ignored per-session
logs and `--stage score` to validate and score existing matching logs offline.
The [regional results](../results/decision.json) and [sweep results](../results/balance.json)
include trial-level gaps, map errors, coordinate hashes, protocol copies and
paired summaries. One run of each study uses 14,400 and 18,000 readings,
respectively. Tests use fixtures and committed summaries, not the external
dataset.

To acquire a standalone map **without computing a reference or scores**:

```sh
python scan.py --method active --seed 2001 --seconds 15 --heights 0 1 2
python scan.py --method targeted --seed 2001 --seconds 15 --heights 0 1 2
```

Both regional methods accept 5, 10 or 15 s and export the matching prefix
to `runs/` as a JSON command/reading history plus NPZ arrays in eV. Output
heights select reconstruction planes, not acquisition heights. Use `fixed`
for the original whole-map objective; `adaptive` is the separate
plane-allocation and early-stopping policy, not this regional controller.
