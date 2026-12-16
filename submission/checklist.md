# Submission checklist · Challenge 3.5

**Chemical contrast in 300 readings** — a fixed-budget FM-AFM scan for CoPc on Au(111).

The [organizers’ agenda](https://kaliningroup.github.io/mic_hackathon_3/agenda/) lists **December 17, 2026, 11:59 PM EST** and says the submission procedure will be updated. Check that page for the final channel. Nothing has been submitted to the organizers.

## Prepared

- [Interactive CoPc explorer](CoPc_Explorer.html) · **Download and double-click the HTML file** in a current browser. Cloud previews may block scripts. The file works offline without Python or Jupyter. Click either map to compare signals at one site, or open **Scan results** to inspect performance.
  - The file includes 38 pairs of 200 × 200 images, the two preset profiles and field statistics at all 3,001 heights, and both noise curves. Other sites use 38 heights in the preview.
  - Optional: choose **Load full HDF5** and select the [original Zenodo file](https://doi.org/10.5281/zenodo.25105350) for all 3,001 heights at any site. The viewer verifies the file and reads it locally without uploading it.
- [Two-page summary](summary.pdf) with matched results, uncertainty and limitations. The agenda prefers Google Docs; the PDF preserves the figure layout.
- [Two-minute video](overview.mp4) with offline synthetic narration and [timed transcript](script.md).
- [Code and analysis](../README.md), [primary protocol](../protocol.json), [metrics](../results/metrics.json), [fresh-seed validation](../results/replication.json) and [figures](../results/).
- Code location: [existing GitHub repository](https://github.com/uegn/chemical-interaction-mapping-afm). **A signed-out check returned HTTP 404.** Do not rely on this link alone for reviewers. A standalone ZIP of code, results, viewer and media is prepared for the shared-drive option; it excludes the local brief, original HDF5 file, simulator, scratch logs and virtual environment.

## Reproduction

Follow [the environment and input instructions](../README.md#reproduce). Obtain [the CoPc file](https://doi.org/10.5281/zenodo.25105350) and [TipVoxel at the pinned commit](https://github.com/yunusedogan/TipVoxel/tree/7e7827567af4ac62e67e88ad788c1be5f5c39daa) separately under their own noncommercial terms. The runner verifies both inputs. From the project root with the pinned environment active:

```text
python -m pytest -q
python scan.py
python run.py all --workers 6
python present.py
```

The scanner needs no dense evaluation reference. The full benchmark regenerates it, the synthetic volume, raw trajectories, scores and figures. The existing MP4 can be viewed without rendering it again.

To rebuild just the HTML from the original CoPc file and the included results, run the following from the project root. This is not needed to view the file. The [exporter](../build_explorer.py) implements the [notebook](../CoPc_Explorer.ipynb) controls in browser JavaScript rather than relying on a running kernel.

```text
python -m pip install -r requirements-notebook.txt
python build_explorer.py
```

## Before sending

- [ ] Add the correct participant names, affiliation, team and contact details to the submission. No identity was inferred from the machine account.
- [ ] Provide the ZIP in a judge-accessible drive folder or arrange access to the repository. Check links while signed out. Confirm sharing and code licensing with contributors; do not repackage the upstream inputs. See the [hackathon FAQ](https://kaliningroup.github.io/mic_hackathon_3/faq/).
- [ ] Send the summary, video and working code link through the announced channel. Report **15 simulated seconds on this volume**; do not describe it as an automatic-stop success, a universal minimum or validation of the real apex–bulk split.
