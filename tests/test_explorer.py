"""Check the standalone handout without a kernel, network or the original HDF5."""
import base64
import gzip
import json

import numpy as np

from afm.setup import ROOT, SHA


def test_embedded_planes_match_profiles_and_field_statistics():
    html = (ROOT / "submission" / "CoPc_Explorer.html").read_text(encoding="utf-8")
    assert "<script src=" not in html and "connect-src 'none'" in html
    tag = '<script id="copc" type="application/json">'
    data = json.loads(html.split(tag, 1)[1].split("</script>", 1)[0])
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
