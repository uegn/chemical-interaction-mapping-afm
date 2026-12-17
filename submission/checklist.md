# Challenge 3.5 · Submission materials

[Official instructions](https://kaliningroup.github.io/mic_hackathon_3/submissions/) · [Project submission form](https://tally.so/r/rD64k2) · **December 17, 2026, 11:59 PM EST**

One form per team per challenge. Include all designs in the same entry. No pull request is required. This repository prepares the materials; it does not submit the form or accept terms.

## Project fields

- **Title:** Beyond the Raster: What can 300 readings resolve?
- **Problem number:** 3.5
- **Modality:** SPM/AFM. The instrument is simulated in TipVoxel. The online controller is a numerical acquisition policy, not an LLM.
- **Keywords:** FM-AFM, active acquisition, Gaussian processes, Sader–Jarvis inversion, chemical contrast, CoPc/Au(111)
- **Brief description** (365 characters, within the form’s 500-character limit):

> How many AFM readings can resolve an energy difference on one molecule? We reconstruct CoPc on gold with a dynamics-aware scan in 15 simulated seconds (300 readings). A fixed scan passed the map test on 24/24 fresh noise draws, yet reversed the center–ring ordering in a separate 12-run test. Regional sampling recovered the sign in 12/12 but missed the map target.

## Public links

| Field | Link |
|---|---|
| Code repository, including README | [github.com/uegn/chemical-interaction-mapping-afm](https://github.com/uegn/chemical-interaction-mapping-afm) |
| Video pitch | [Two-minute MP4](https://uegn.github.io/chemical-interaction-mapping-afm/overview.mp4) · [Transcript](script.md) |
| Documentation / write-up | [Two-page PDF](https://uegn.github.io/chemical-interaction-mapping-afm/summary.pdf) |
| Interactive supplement | [Replay a scan](https://uegn.github.io/chemical-interaction-mapping-afm/) · [Regional comparison](https://uegn.github.io/chemical-interaction-mapping-afm/?view=decision) |

For a permanent version of the code link, use the repository URL followed by `/tree/` and the final commit SHA. The live explorer, PDF and MP4 links above track the public Pages deployment. Offline copies: [HTML](CoPc_Explorer.html), [PDF](summary.pdf) and [MP4](overview.mp4). The viewer has no server or Jupyter dependency. Its optional full-resolution mode verifies and reads the HDF5 file locally.

## Provenance and integrity

- **Timing.** The earliest commit in this repository is dated December 16, 2026. The recorded experiments and presentation work took place during December 16–17. Git history cannot establish whether contributors did additional preparation outside the repository before the event.
- **Assistance.** Under participant direction, OpenAI Codex contributed substantially to research design, implementation, running and checking simulations, the viewer, analysis, figures and writing. The film uses offline Microsoft Zira synthetic narration. Results are computed from data and simulator runs. The scan controller itself does not call an AI service.
- **Presentation reference.** The [Challenge 3.10 companion project](https://github.com/uegn/hackathon-project/tree/duyy) informed the README structure and the use of light/dark Plotly figures with the [IBM palette](https://www.color-hex.com/color-palette/1044488). The measurements and figures here are specific to 3.5.
- **External inputs.** [Dogan et al.](https://doi.org/10.5281/zenodo.25105350), CC BY-NC 4.0: adapted slices, profiles, and results. [TipVoxel](https://github.com/yunusedogan/TipVoxel/tree/7e7827567af4ac62e67e88ad788c1be5f5c39daa), PolyForm Noncommercial: simulator used unchanged. Neither original input is redistributed. See [methods, references and commands](../docs/benchmark.md#reproduce), [regional protocol](../docs/decision.md), and [comparison to Wang et al.](../docs/robustness.md). The explorer includes the Plotly.js license.

## Participant review before submitting

- [ ] Confirm team membership, lead/contact first, each member’s name, email, affiliation, role and any eligibility claims. Do not publish personal contact information in this repository.
- [ ] Add any pre-event work not captured by the timeline, and verify attribution and contributor permissions.
- [ ] Review the form’s integrity declaration, including primary development by the listed team, in light of the assistance described above. Only make attestations the team can confirm. Review the separate permission to share materials and names.
- [ ] Supply the final code, video and report links, then submit one entry for Challenge 3.5 through the organizer’s form.
