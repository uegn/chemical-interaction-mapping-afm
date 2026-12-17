"""Check the standalone handout without a kernel, network or the original HDF5."""
import base64
import gzip
import json

import numpy as np
import pytest

from afm.decision import region_weights
from afm.experiment import protocol
from afm.reference import grid
from afm.setup import RESULTS, ROOT, SHA


@pytest.fixture(scope="module")
def data():
    html = (ROOT / "submission" / "CoPc_Explorer.html").read_text(encoding="utf-8")
    assert "<script src=" not in html and "connect-src 'none'" in html
    for name in ("reader.js", "replay.js", "app.js", "style.css"):
        assert (ROOT / "viewer" / name).read_text(encoding="utf-8") in html
    tag = '<script id="copc" type="application/json">'
    return json.loads(html.split(tag, 1)[1].split("</script>", 1)[0])


def test_embedded_planes_match_profiles_and_field_statistics(data):
    assert data["hash"] == SHA
    heights = data["heights"]
    assert len(heights) == 38 and heights == sorted(set(heights))
    assert len(data["channels"]) == 2
    for ch in data["channels"]:
        lanes = np.frombuffer(gzip.decompress(base64.b64decode(ch["planes"])), dtype="u1")
        stack = lanes.reshape(4, -1).T.copy().view("<f4").reshape(38, 200, 200)
        assert len(ch["sigma"]) == len(heights)
        for i, key in [(100, "center"), (20, "corner")]:
            np.testing.assert_array_equal(stack[:, i, i], np.array(ch[key])[heights])
        fields = stack.reshape(len(heights), -1).astype(float)
        observed = [f(fields, axis=1) for f in (np.min, np.max, np.mean, np.std)]
        np.testing.assert_allclose(observed, np.array(ch["stats"])[:, heights], atol=1e-12)


def test_replay_fields_match_region_differences_and_scored_prefixes(data):
    """Decode the handout independently, including the modulo-65536 predictor."""
    replay = data["replay"]
    p = protocol()
    assert replay["seeds"] == p["held_out_seeds"]
    assert replay["heights"] == p["heights_A"]
    xy = grid(p)
    np.testing.assert_allclose(replay["axis"], xy[:64, 0])
    f = replay["fields"]
    lanes = np.frombuffer(gzip.decompress(base64.b64decode(f["binary"])), dtype="u1")
    encoded = lanes.reshape(2, -1).T.copy().view("<u2").reshape(-1, 64, 64)
    for axis in (1, 2):
        encoded = encoded.cumsum(axis=axis, dtype=np.uint16)
    planes = encoded.reshape(-1, 4096) * np.array(f["step"])[:, None] + np.array(f["offset"])[:, None]
    fields = planes.reshape(-1, 5, 4096)
    dense = fields[0]
    assert np.isfinite(fields).all()
    scans = fields[2:].reshape(9, 6, 3, 5, 4096)
    assert np.all(scans[:, :, 2] > 0)
    w = region_weights(xy)[[1, 2, 0, 3]].T
    np.testing.assert_allclose(dense @ w, replay["reference"], atol=.01)
    np.testing.assert_allclose(scans[:, :, 0] @ w, replay["deltas"], atol=.01)

    points = np.array(replay["points"])
    assert points.shape == (900, 4)
    assert np.shape(replay["observed"]) == (6, 900, 2)
    curve = data["study"]["groups"]["fixed"]["curve"]
    for i, row in enumerate(curve):
        assert points[:row["n"], 3].sum() == 1000 * row["seconds"]
        error = scans[i, :, 0] - dense
        contrast = error[:, :3] - error[:, :3].mean(axis=-1, keepdims=True)
        for key, delta in (("total", error), ("near_contrast", contrast)):
            rmse = np.sqrt(np.mean(delta**2, axis=(1, 2)))
            np.testing.assert_allclose(rmse, [s[key] for s in replay["scores"][i]], atol=.01)
            np.testing.assert_allclose(rmse.mean(), row[key], atol=.01)
        widths = 2 * 1.95996398454 * scans[i, :, 2].mean(axis=(0, 2))
        np.testing.assert_allclose(widths, row["width"], atol=.02)


def test_replay_sites_and_signals_match_archived_measurements(data):
    import csv
    with gzip.open(ROOT / "viewer" / "fixed_scan.csv.gz", "rt", encoding="ascii") as stream:
        rows = list(csv.DictReader(stream))
    replay = data["replay"]
    path = [[float(r[k]) for k in ("x_A", "y_A", "z_A", "dwell_s")] for r in rows]
    np.testing.assert_allclose(np.array(replay["points"])/[1, 1, 1, 1000], path, atol=1e-10)
    for seed, observed in zip(replay["seeds"], replay["observed"], strict=True):
        signals = [[float(r[f"drive_Hz_{seed}"]), 1000 * float(r[f"phase_rad_{seed}"])] for r in rows]
        np.testing.assert_allclose(observed, signals, atol=5.1e-6, rtol=0)


def test_explorer_uses_current_results(data):
    for key in ("decision", "balance", "robustness", "mismatch"):
        result = json.loads((RESULTS / f"{key}.json").read_text(encoding="utf-8"))
        if key not in ("decision", "balance"):
            result.pop("trials")
        assert result == data["study"][key]
    metrics = json.loads((RESULTS / "metrics.json").read_text(encoding="utf-8"))
    for method, group in data["study"]["groups"].items():
        assert group == metrics["groups"]["real/noisy/"+method]


def test_balance_threshold_sensitivity_uses_joint_trial_outcomes(data):
    study = data["study"]
    sweep = study["balance"]
    for k in sweep["protocol"]["slots"]:
        rows = [r for r in sweep["trials"] if r["slots"] == k]
        assert len(rows) == sweep["summary"][str(k)]["n"]
        for limit in (study["targets"]["near_contrast"], 12.75):
            passed = [r for r in rows if r["total"] <= study["targets"]["total"]
                      and r["near_contrast"] <= limit and r["near_contrast"] < study["flat"]]
            joint = sum(r["gaps"]["ring"]*sweep["reference_meV"]["ring"] > 0 for r in passed)
            if limit == study["targets"]["near_contrast"]:
                assert joint == sweep["summary"][str(k)]["joint"]
                assert len(passed) == sweep["summary"][str(k)]["passed"]
            elif sweep["summary"][str(k)]["local_reads"] == 36:
                assert joint == 12
