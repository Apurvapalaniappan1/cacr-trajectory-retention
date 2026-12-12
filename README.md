# CACR: keeping conflict-relevant forecasts when only two of six can be kept

> **Status: draft for review.** This is thesis work in progress. Results come from one pretrained forecasting model and Argoverse 2 validation scenes, and say nothing about real-world safety. The 5 m rule used here is a centre-distance proximity proxy, not a collision or risk estimate.

## The thesis question

**How can conflict-relevant information in the multimodal forecasts of a surrounding vehicle be preserved when only a few trajectories can be kept?**

A forecaster that predicts six futures is only useful downstream if the right ones survive. When a planner or monitor can keep just two of the six, keeping the two most confident modes can silently throw away a lower-confidence mode that passes close to the ego vehicle. This project measures how much is lost that way, how much of it a simple rule can recover, and what that costs. A second, complementary experiment uses the same forecaster to ask a different question: how likely is a vehicle to enter a crossing zone in the next 3 s. Both parts use the same pinned pretrained model.

## Key findings

- **CACR, broader evaluation ([details](docs/cacr-follow-up.md)).** In a descriptive evaluation within Argoverse 2 on 7,983 additional scenes, CACR gained over confidence Top-2 in 64 of 5,648 primary scenes and 30 of 2,335 secondary scenes against the recorded ego path, with no losses. Recoverable selection loss fell from 313 to 249 modes in the primary stratum. About half of the swaps added a mode that was still flagged, but in 18 of the 82 such cases the dropped mode was also flagged, which makes them ties. The original study ([results](docs/results.md)) shows the same pattern: small gains, many of which do not persist when the reference changes.
- **Crossing-entry probability ([details](docs/crossing-entry.md)).** In a held-out comparison on 224 scenes, with intervals that resample 114 location groups, forecast-based entry probabilities scored a lower Brier score (raw mass 0.0526, mass-only calibration 0.0560) than observed motion alone (0.0939). There is no evidence of Brier improvement from adding three further features (0.0588; paired difference -0.0028, 95 % interval -0.0073 to +0.0013).
- Both parts use the same pinned forecaster, and neither claims real-world safety.

## The six-to-two retention problem

A multimodal motion forecaster predicts several possible futures for a nearby vehicle. The model used in this project outputs **six** trajectories (60 future positions each, 6 s at 10 Hz) and one **confidence** per trajectory. A downstream consumer, such as a planner or a monitor, often has a budget: it can keep only **K = 2** of the six.

The obvious choice is to keep the two most confident modes (**Top-2**). That discards the other four, including low-confidence modes that pass close to the ego vehicle. We call a mode **flagged** when its minimum centre-to-centre distance to an ego reference trajectory is strictly below 5 m at any sampled step inside a time window (it need not stay within 5 m throughout). Missing a flagged mode is the information loss this project studies, and it comes in two kinds:

- **Capacity loss (unavoidable).** More modes are flagged than the budget has slots. With K = 2, at most two flagged modes can be kept, however well they are chosen.
- **Recoverable selection loss.** A slot was spent on an unflagged mode while a flagged mode was dropped. A better selection rule could keep it.

The question is how much of the recoverable loss a simple rule can win back, at what cost in confidence, and whether the gain survives a change of reference.

## CACR in one paragraph

**C**onfidence-**A**nchored **C**onflict **R**escue keeps the single most confident mode as an anchor, so the most likely future is never dropped. The second slot normally goes to the second most confident mode. If neither of the two most confident modes is flagged, and some lower-ranked mode is flagged and not too unlikely (confidence at least 0.1 times the anchor's), the second slot goes to the most confident such mode instead. The flag uses an observation-only reference: the ego vehicle continues at its recent constant velocity (estimated over the last 0.5 s) for the first 3 s, and a mode is flagged if its minimum centre distance to that reference is strictly below 5 m at any sampled step in that window. Recorded futures are never inputs. The implementation is [`src/thesis_safety/cacr.py`](src/thesis_safety/cacr.py).

## See CACR in action

An interactive viewer shows the idea on a **synthetic scene** (invented numbers, no real driving data) that is built to have the same structure as the real cases studied here.

![Preview of the interactive CACR viewer (static screenshot)](media/cacr-synthetic-preview.png)

**[Open the interactive CACR demo](https://apurvapalaniappan1.github.io/cacr-trajectory-retention/viewer/cacr_synthetic_demo.html#t=3.0&view=all)**

The demo opens at **3.0 s** with **All six forecasts** selected. Follow the steps below to see which trajectory CACR keeps.

[Download the demo for offline use](https://github.com/Apurvapalaniappan1/cacr-trajectory-retention/raw/main/viewer/cacr_synthetic_demo.html)

**Try this:**

1. Start with **All six forecasts**. Press **Play**, or drag the slider, and pause at **3.0 s**, the end of the CACR window. The dashed circle is the 5 m zone around the ego reference. Only mode 0 (green) is inside it.
2. Select **Top-2**. Modes 2 and 3 are kept, because they are the two most confident. Mode 0 remains visible as a pale green path, but Top‑2 does not keep it.
3. Select **CACR**. Watch **mode 2 stay** while **mode 0 replaces mode 3**. The selection card shows the price: 0.16 of the confidence mass is given up (Top-2 holds 0.51, CACR 0.35).

Keyboard shortcuts: Space (play/pause), left/right arrows (0.1 s steps), 1/2/3 (views). The viewer is rebuilt from the selector by [`examples/build_synthetic_viewer.py`](examples/build_synthetic_viewer.py).

## Quick start (synthetic example, runs the real selector)

The example runs the actual `select` function on the invented scene in [`examples/synthetic_scene.py`](examples/synthetic_scene.py), prints the result, checks it, and writes a plot. It needs Python 3.10 or newer and no data. It was tested from a fresh clone in clean virtual environments on Python 3.10 and 3.12 (versions in `requirements-tested-py310.txt` and `requirements-tested-py312.txt`).

```bash
git clone https://github.com/Apurvapalaniappan1/cacr-trajectory-retention.git
cd cacr-trajectory-retention
python3 -m venv .venv
. .venv/bin/activate            # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python examples/synthetic_quickstart.py --out quickstart_out
```

Expected output (also in [`examples/expected_output/quickstart_output.txt`](examples/expected_output/quickstart_output.txt)):

```text
SYNTHETIC EXAMPLE (invented numbers, no real data)
CACR parameters: horizon 3.0 s, window 0.5 s, delta 5.0 m (strict <), alpha 0.1, M=6, K=2

mode  confidence  rank  min distance (m)  closest at (s)  flagged  Top-2  CACR
  0      0.080      5          4.80            3.0        yes    -      keep
  1      0.170      4         10.52            3.0        no     -      -
  2      0.270      1          8.31            3.0        no     keep   keep
  3      0.240      2          6.77            3.0        no     keep   -
  4      0.060      6         11.95            3.0        no     -      -
  5      0.180      3          6.20            3.0        no     -      -

Top-2 (confidence only): [2, 3]
CACR                   : [2, 0]   rescued = True
mode 2 stays; mode 3 is replaced by mode 0
confidence mass given up: 0.1600 (Top-2 mass 0.5100 -> CACR mass 0.3500)

checks passed; plot written to quickstart_out/quickstart_plot.png
```

The plot is written to `quickstart_out/quickstart_plot.png`; a reference copy is [`examples/expected_output/quickstart_plot.png`](examples/expected_output/quickstart_plot.png). The text output is the check: pixel details of the plot can differ between matplotlib versions. To run the tests: `python -m pip install -r requirements-dev.txt && python -m pytest -q`.

`pyarrow` is listed only because the vendored selector imports a module that reads Argoverse 2 parquet files; the quick start never opens one.

## A second example: crossing-entry probability (synthetic)

The crossing-entry experiment (see below) has its own small synthetic example. It runs the real feature, fitting and scoring code on invented scenes and prints a score table. It uses numpy only.

```bash
python examples/synthetic_crossing_entry.py
```

The output is in [`examples/expected_output/crossing_entry_output.txt`](examples/expected_output/crossing_entry_output.txt). Its scores describe the invented scenes only, and must not be compared with the held-out results below.

## What the evidence shows

Three results answer one thesis story. The original CACR study and the broader CACR evaluation answer the same two-of-six retention question. The learned crossing-entry experiment uses the same frozen forecaster to answer a complementary probability question. None claims real-world safety.

### 1. Original CACR study: where the loss is, and what CACR recovers

The selector was first evaluated on saved forecasts from a frozen, pretrained model (VectorNet-style polyline transformer, about 0.92 million parameters) for **Argoverse 2 Motion Forecasting** validation scenes, in two separately reported samples: **CHAR-R** (1,000 scenes, representative of the eligible sampling frame) and **CHAR-E** (500 scenes, enriched, not representative). They overlap in 366 scenes and are never pooled.

- At K = 2 most of the flagged-mode loss is unavoidable capacity loss. In CHAR-R under the stricter alternative definition, 779 modes are flagged: 250 are retained by Top-2, 390 are capacity loss and 139 are recoverable selection loss.
- CACR's gain is small. Under the stricter definition macro recall goes from 0.267 (Top-2) to 0.273 (CACR); the larger gain under CACR's own flag is by construction.
- Against the recorded ego path CACR gains in 7 of 1,000 CHAR-R scenes (27 under its own operating reference) with no losses. Mean minADE at K = 2 is slightly worse (1.840 m Top-2, 1.846 m CACR).

All original plots and tables, the glossary and the case studies are on the [results page](docs/results.md).

### 2. Broader CACR evaluation: a new, larger pool

To check whether the original picture holds beyond the original 1,134 scenes, the unchanged CACR rule was run on **7,983 additional Argoverse 2 validation scenes** that passed CACR's own eligibility rules (5,648 in a primary CHAR stratum and 2,335 in a separate DEV stratum). Against the recorded ego path:

- CACR gains over Top-2 in **64 of 5,648** primary CHAR scenes (1.1 %) and **30 of 2,335** DEV scenes (1.3 %), with **no losses** in either.
- Recoverable selection loss falls from 313 to 249 modes in CHAR (about one fifth), at an average confidence cost of about 0.12 per swap.
- About half of CACR's swaps (82 of 161 in CHAR) add a mode that is still flagged against the recorded ego; once the dropped mode is also flagged, 64 are net gains.

Details, definitions and denominators: [`docs/cacr-follow-up.md`](docs/cacr-follow-up.md).

### 3. Learned crossing-entry probability: a complementary question

Instead of choosing two trajectories, this experiment produces **one probability per scene** that the focal vehicle enters a 3 m, map-defined crossing zone within 3 s. The raw entry mass is the sum of confidence the forecaster assigns to predicted paths that enter the zone in that window. On 224 held-out scenes (lower Brier score is better):

| Model | Brier score |
|---|---:|
| Observed motion only (distance, speed, time to zone) | 0.0939 |
| Raw entry mass from the forecasts | 0.0526 |
| Mass-only calibration | 0.0560 |
| Four-feature model | 0.0588 |

The forecasts carry information beyond observed motion, and the extra features added no measurable Brier gain over mass-only calibration. Details, caveats and the paired comparison: [`docs/crossing-entry.md`](docs/crossing-entry.md).

### Reading these results

- CACR's gains are small and many do not persist when the reference changes. The broader evaluation agrees with the original study on this.
- The CACR evaluations are descriptive within the acquired Argoverse 2 scenes, with scene-level intervals. The crossing-entry comparison is a held-out one, with intervals over location groups. Thresholds (5 m, 3 s and 6 s horizons, 3 m zone) were fixed beforehand and not tuned.
- Because later method design is informed by the original CHAR results, CHAR is no longer independent confirmatory data for that method.
- Findings are scoped to the Argoverse 2 scenes that were acquired and screened, from one forecasting model.

## Full-study runbook and provenance

The two synthetic examples and the tests are the only things this repository runs. The full pipelines (frozen-model inference, geometry, retention, retrospective evaluation, the broader CACR evaluation and the crossing-entry experiment) were run in a separate research checkout and need Argoverse 2 scenes, the pinned model checkpoint and frozen manifests. [`docs/reproduction.md`](docs/reproduction.md) states exactly what runs from this clone, what was executed in the research checkout, what each needs, and which checks were repeated.

## Repository layout

```text
src/thesis_safety/     vendored research code, byte-identical to the research checkout (see VENDORED.md): CACR selector and helpers,
                       and the crossing-entry feature, fitting and scoring modules (entry_*.py, numpy only)
examples/              synthetic scene, CACR quick start, viewer builder, synthetic crossing-entry example, expected output
viewer/                viewer template and the generated synthetic-scene viewer (single HTML file)
media/                 preview image for the demo
docs/results.md        original CACR evaluation: all result figures, glossary, source-table inventory, case studies
docs/cacr-follow-up.md broader CACR evaluation on 7,983 additional scenes
docs/crossing-entry.md learned crossing-entry probability experiment
docs/data/             aggregate source tables behind the figures and reports (CSV)
docs/reproduction.md   what runs here, what ran in the research checkout, and what each needs
tests/                 tests for the examples
LICENSE                MIT licence for this repository's own code only (scope in NOTICE.md)
NOTICE.md              attribution, licence scope and third-party terms
```

## Data, model and licensing

- **Argoverse 2 Motion Forecasting** is released by Argo AI under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) (non-commercial use, attribution, share-alike). This repository contains **no Argoverse 2 data**: no scenes, maps or trajectories. The figures and tables here are aggregate statistics computed from them; no scenario identifiers, per-scene predictions or labels are included. Please read `NOTICE.md`.
- The forecasting model and weights come from a third-party repository (code under the MIT licence; the weights are shared for research and educational use under non-commercial terms). Neither is included here.
- **This repository's own code** (`examples/`, `tests/`, `viewer/`, the vendored research code in `src/thesis_safety/`) is under the [MIT License](LICENSE), © 2026 Apurva Palaniappan. **MIT does not apply to the whole repository.** It does not cover the dataset-derived figures and tables (`docs/assets/results/`, `docs/data/`), which keep the Argoverse 2 CC BY-NC-SA 4.0 terms and attribution, or any upstream material. The README and `docs/*.md` text are not covered by this grant; no separate licence for the prose has been chosen yet. See `NOTICE.md`.
