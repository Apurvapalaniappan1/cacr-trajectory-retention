# CACR: keeping conflict-relevant forecasts when only two of six can be kept

> **Status: draft for review.** This is thesis work in progress. Results are descriptive, come from one pretrained forecasting model and two overlapping validation samples, and say nothing about real-world safety. The 5 m rule used here is a centre-distance proximity proxy, not a collision or risk estimate.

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

<!-- VIDEO PLACEHOLDER. Replace this comment with the short walkthrough video once it has been uploaded and playback
     has been verified on GitHub (see media/README.md). Until then the preview image above links to the local viewer. -->

**[Download the interactive demo](https://github.com/Apurvapalaniappan1/cacr-trajectory-retention/raw/main/viewer/cacr_synthetic_demo.html)** (save the file, then open it in any browser; one self-contained file, no network needed). GitHub shows HTML files as source rather than running them, so do not open the file from the repository page. Alternatives: use **Code → Download ZIP** and open `viewer/cacr_synthetic_demo.html`, or the **Download raw file** button on that file's page. A hosted version (GitHub Pages) will replace this once it is set up.

**Try this:**

1. Start with **All six forecasts**. Press **Play**, or drag the slider, and pause at **3.0 s**, the end of the CACR window. The dashed circle is the 5 m zone around the ego reference. Only mode 0 (green) is inside it.
2. Select **Top-2**. Modes 2 and 3 are kept, because they are the two most confident. Mode 0 is shown only as a faint ghost.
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

## What the evidence shows

The selector was evaluated on saved forecasts from a frozen, pretrained model (VectorNet-style polyline transformer, about 0.92 million parameters) for **Argoverse 2 Motion Forecasting** validation scenes. Two samples are reported **separately**; they overlap in 366 scenes and are never pooled:

- **CHAR-R**: 1,000 scenes, representative of the eligible sampling frame (the validation scenes that met the structural eligibility rules of this study). Prevalence-style statements are limited to that frame.
- **CHAR-E**: 500 scenes, enriched for conflict-relevant scenes. It is **not** representative.

Three strata are never mixed. **OP** is CACR's own flag (3 s, constant-velocity reference), so CACR's gains there are **by construction**, not a finding. **ALT** re-assesses the same frozen selections under a different, stricter definition (6 s horizon, map-following reference where a unique route exists, true footprint clearance of at most 1 m). **REC** re-assesses them against the ego path that was actually recorded, retrospectively and never as an operational reference. The [results page](docs/results.md) has every figure, the glossary and the source tables.

### CHAR-R (1,000 scenes, representative of the eligible sampling frame)

![CHAR-R: flagged modes retained, and lost to capacity or to selection, by budget K](docs/assets/results/CHAR-R/f1_loss_by_k.png)

**Where the loss is (CHAR-R).** At K = 2, under the ALT definition, 779 modes are flagged: 250 are retained by Top-2, 390 are capacity loss (unavoidable) and 139 are recoverable selection loss. Under OP the split is 232 retained, 425 capacity loss and 62 recoverable out of 719. Most of the loss at K = 2 cannot be recovered by any selection; the recoverable part shrinks as K grows.

![CHAR-R: recall of flagged modes by budget K, with CACR and a non-deployable oracle](docs/assets/results/CHAR-R/f2_recall_vs_k.png)

**What CACR recovers (CHAR-R).** Macro recall of flagged modes at K = 2: under ALT, Top-2 0.267, CACR 0.273 (254 against 250 flagged modes retained), a count oracle that uses the labels 0.655. Under OP, Top-2 0.293, CACR 0.423 (by construction), oracle 0.529. The oracle is label-informed and not deployable.

![CHAR-R: scene outcomes of CACR against Top-2 under the operating reference and under the recorded ego](docs/assets/results/CHAR-R/f3_reference_vs_recorded.png)

**Does the gain persist? (CHAR-R).** Against Top-2, CACR gains in 27 of 1,000 scenes under its own operating reference (OP), with no losses. Under the recorded ego, 7 stay gains and 20 become ties: the flag defined on a constant-velocity reference often disappears when the reference changes.

### CHAR-E (500 scenes, enriched, not representative)

![CHAR-E: flagged modes retained, and lost to capacity or to selection, by budget K](docs/assets/results/CHAR-E/f1_loss_by_k.png)

**Where the loss is (CHAR-E).** At K = 2, under ALT, 844 modes are flagged: 269 retained, 442 capacity loss, 133 recoverable. Under OP: 314 retained, 584 capacity loss, 80 recoverable out of 978. The sample is enriched, so these counts are not prevalence estimates.

![CHAR-E: recall of flagged modes by budget K, with CACR and a non-deployable oracle](docs/assets/results/CHAR-E/f2_recall_vs_k.png)

**What CACR recovers (CHAR-E).** Macro recall at K = 2: under ALT, Top-2 0.280, CACR 0.288, oracle 0.621. Under OP, Top-2 0.289, CACR 0.404 (by construction), oracle 0.514.

![CHAR-E: scene outcomes of CACR against Top-2 under the operating reference and under the recorded ego](docs/assets/results/CHAR-E/f3_reference_vs_recorded.png)

**Does the gain persist? (CHAR-E).** CACR gains in 33 of 500 scenes under OP; under the recorded ego 11 stay gains and 22 become ties. One loss appears under the ALT definition on this sample (see the results page).

### Reading these results

- CACR's gains are small and many do not persist when the reference changes. Accuracy changes are slightly adverse on average (mean minADE at K = 2: Top-2 1.840 m, CACR 1.846 m on CHAR-R).
- The comparison is descriptive, not inferential, and the thresholds (5 m, 3 s and 6 s horizons) were fixed beforehand and not tuned.
- Because later method design is informed by these results, CHAR is no longer independent confirmatory data for that method.
- One real-scene walkthrough and two further case studies, including a 6 s variant that is **exploratory**, are described on the [results page](docs/results.md).

## Full-study runbook and provenance

The quick start above is runnable by itself and is all this repository runs. The full pipeline (frozen-model inference on the 1,134 characterization scenes, geometry, retention, retrospective evaluation and reports) lives in a separate research codebase and needs Argoverse 2 scenes and the model checkpoint. [`docs/reproduction.md`](docs/reproduction.md) records the pinned revision, the AM1 correction, the environment, the stage commands, the expected outputs and the verification steps, and marks what was tested from a clean clone and what was not.

## Repository layout

```text
src/thesis_safety/     vendored CACR selector and its helpers (byte-identical to the research code; see VENDORED.md)
examples/              synthetic scene, quick start, viewer builder, expected output
viewer/                viewer template and the generated synthetic-scene viewer (single HTML file)
media/                 preview image and the place for the walkthrough video
docs/results.md        all result figures, glossary, source-table inventory, case studies
docs/data/             aggregate source tables behind the figures (CSV)
docs/reproduction.md   full-study runbook and provenance
tests/                 tests for the quick start
LICENSE                MIT licence for this repository's own code only (scope in NOTICE.md)
NOTICE.md              attribution, licence scope and third-party terms
```

## Data, model and licensing

- **Argoverse 2 Motion Forecasting** is released by Argo AI under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) (non-commercial use, attribution, share-alike). This repository contains **no Argoverse 2 data**: no scenes, maps or trajectories. The figures and tables here are aggregate statistics computed from them. Please read `NOTICE.md`.
- The forecasting model and weights come from a third-party repository (code under the MIT licence; the weights are shared for research and educational use under non-commercial terms). Neither is included here.
- **This repository's own code** (`examples/`, `tests/`, `viewer/`, the vendored selector in `src/thesis_safety/`) is under the [MIT License](LICENSE), © 2026 Apurva Palaniappan. **MIT does not apply to the whole repository.** It does not cover the dataset-derived figures and tables (`docs/assets/results/`, `docs/data/`), which keep the Argoverse 2 CC BY-NC-SA 4.0 terms and attribution, or any upstream material. The README and `docs/*.md` text are not covered by this grant; no separate licence for the prose has been chosen yet. See `NOTICE.md`.
