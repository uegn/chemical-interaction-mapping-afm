"""Data for two offline demonstrations. Neither is an acquisition policy."""
import json

import numpy as np

from src.afm.experiment import protocol
from src.afm.reconstruct import equilibrium, plane_gp
from src.afm.reference import grid
from src.afm.setup import COMMIT, RESULTS, SHA, Instrument
from viewer.replay import read_observations


def lesson(attrs):
    """Pair a noise-free diagnostic with a separate, noisy fixed scan."""
    step = json.loads((RESULTS / "instrument.json").read_text(encoding="utf-8"))
    if step["sha256"] != SHA or step["commit"] != COMMIT:
        raise ValueError("Step tests and scan must use the same data release and simulator")
    p = protocol()
    probe = Instrument(attrs["spring_constant"], attrs["resonance_frequency"],
                       attrs["oscillation_amplitude"] / 100)
    seed = p["held_out_seeds"][0]
    log, = read_observations([seed])
    fields = []
    for n in p["counts"]:
        # Correct in chronological order, before filtering to a single plane.
        shifts = equilibrium(log[:n], probe)
        mask = np.array([r.z == 0 for r in log[:n]])
        points = np.array([[r.x, r.y] for r in log[:n]])[mask]
        fitted, _, _ = plane_gp(points, shifts[mask], grid(p), 0)
        fields.append(dict(n=n, seconds=round(log[n-1].seconds, 3),
                           indices=np.flatnonzero(mask).tolist(),
                           corrected=shifts[mask].tolist(),
                           fitted=fitted.reshape(64, 64).round(6).tolist()))
    return dict(steps=step["steps"], dt_ms=1000 * step["step_dt_s"],
                seed=seed, fields=fields)
