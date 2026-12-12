# Full-study runbook and provenance

This page separates three things: what **runs from this clone**, what was **executed in the research checkout** (and is recorded, not repeated here), and what **anyone repeating the full work must obtain**. Only the first section runs from this repository alone.

## What runs from this clone

| Command | What it does | Needs |
|---|---|---|
| `python examples/synthetic_quickstart.py --out quickstart_out` | runs the real CACR selector on an invented scene, checks the result, writes a plot | numpy, matplotlib, pyarrow (see `requirements.txt`) |
| `python examples/build_synthetic_viewer.py` | rebuilds the interactive demo from the selector | same |
| `python examples/synthetic_crossing_entry.py` | runs the real crossing-entry feature, fitting and scoring code on **invented** scenes and prints a score table | numpy only |
| `python -m pytest -q` | tests for the examples and the vendored entry modules | `requirements-dev.txt` |

The crossing-entry example uses synthetic data. Its scores (see `examples/expected_output/crossing_entry_output.txt`) describe invented scenes and must not be read against the held-out Argoverse 2 results in [crossing-entry.md](crossing-entry.md). The example covers feature construction (`entry_features.py`), fitting (`entry_models.py`) and scoring (`entry_evaluate.py`). It does **not** cover the parts that need real data: zone detection from the map, spatial splitting, forecasting with the pretrained model, and label reading.

## What was executed in the research checkout

The three studies were run in a separate research checkout (a local Git repository; Ubuntu 22.04, CPU only):

| Study | Reported in | Status |
|---|---|---|
| Original CACR evaluation (1,134 scenes, stages S0 to S7 below) | [results.md](results.md) | executed at the pinned revision below |
| Broader CACR evaluation (7,983 scenes) | [cacr-follow-up.md](cacr-follow-up.md) | executed in the research checkout as a sequence of scripts: pool audit, structural check of the future records (S07, flags only), manifests, run configurations, forecasting, parity check against the original forecasts, frozen selection, recorded-ego reassessment. Selections were **frozen and checksummed before the recorded-ego reassessment**. S07 is distinct from the earlier focal-future reads on 322 tagged scenes, which the crossing-entry experiment made to build its labels; those scenes are reported with and without |
| Crossing-entry experiment (protocol v4) | [crossing-entry.md](crossing-entry.md) | executed through a staged pipeline (acquire, screen, forecast-dev, label-dev, fit, label-test, evaluate), each stage with its own authorization file. Frozen models and held-out predictions were checksummed before the held-out labels were opened |

None of these runs was repeated from this repository, and none can be run from it.

**What is public and what is not.** The full research code is **outside this public repository**, and it has not been verified as publicly available (an unauthenticated request for its configured remote returned "not found"). This repository contains only the CACR selector and its helpers and the three crossing-entry feature, fitting and scoring modules, byte-identical to the research code (see `VENDORED.md`).

**Committed and untracked parts of the research code.** When this update was prepared (research HEAD `e44e032`):

- **Committed:** the crossing-entry stage runner (`scripts/t004_entry_pipeline.py`) and the crossing-entry modules (`entry_acquire`, `entry_screen`, `entry_split`, `entry_zone`, `entry_forecast`, `entry_labels`, `entry_features`, `entry_models`, `entry_evaluate`), with their tests.
- **Untracked or modified in the working tree:** the supporting crossing-entry scripts (bulk acquisition, zone and targeted screens, preflight, audits, checkpointing), the route-ambiguity module, **all of the broader CACR evaluation scripts** (pool audit, S07 check, manifests, configurations, parity check, selection, recorded-ego evaluation) and their routing module, and a modified shared forecasting batch runner.

**Consequence for reproduction.** Reproducing the two newer runs requires the **matching research working-tree snapshot** (committed files plus these untracked and modified ones), **as well as** the frozen inputs listed below. The committed history alone is not enough. No arrangement for sharing the research code has been confirmed.

## What a full re-run needs

1. **Argoverse 2 Motion Forecasting validation scenes** (`scenario_<id>.parquet` and `log_map_archive_<id>.json`), under CC BY-NC-SA 4.0: the 1,134 scenes of the original study, plus 9,021 additional candidates for the broader CACR evaluation and the crossing-entry experiment. Do not download the full dataset.
2. **The pinned checkpoint** `s3_full.pt` (sha256 below) and the upstream model code at the pinned commit.
3. **Frozen manifests**: scene lists, splits, exposure records and run configurations. They contain scenario identifiers and are **not published** here.
4. The research code at the pinned revisions, and for the two newer runs the matching working-tree snapshot described above.

Per-scene predictions, labels and scenario identifiers are likewise not published. The aggregate tables in `docs/data/` are the shareable evidence:

| Folder | Contents |
|---|---|
| [`docs/data/cacr-follow-up/`](data/cacr-follow-up/) | pool accounting, per-swap outcomes, full-stratum outcomes, confidence cost |
| [`docs/data/crossing-entry/`](data/crossing-entry/) | held-out scores, paired comparisons, sub-group scores, population counts |

The rest of this page is the runbook for the **original** CACR study. It is a record, not something to run from here.

## What was tested, and where

| Mark | Meaning |
|---|---|
| **[T]** | Tested from a fresh clone of this repository in a clean virtual environment (no research paths, no existing conda environment), 2026-12-04 |
| **[V]** | Verified by comparison with the research codebase at the pinned revision (file hashes) |
| **[R]** | Executed in the research checkout and recorded there; **not** re-run from this repository |
| **[N]** | Not executed, or not repeated |

| Item | Mark |
|---|---|
| Quick start: `python examples/synthetic_quickstart.py` runs, checks its result and writes the plot | [T] |
| Viewer builder: `python examples/build_synthetic_viewer.py` | [T] |
| Test suite in this repository (`python -m pytest -q`) | [T] (re-run for this update, 2026-12-12; see below) |
| Vendored selector files are byte-identical to the research codebase at the pinned revision (`VENDORED_SHA256.txt`) | [V] |
| Stages S0 to S7 below on the 1,134 characterization scenes | [R] |
| Reproducibility audit (50 checks) and the second-process `--verify` re-derivations of S4, S5 and S7 | [R] |
| Full research regression suite: 1,714 tests passed at the AM1 pre-commit state; not rerun for this handoff | [R] |
| Rerun of any stage from this repository, from a clean clone of the research codebase, or on another machine | [N] |
| Bitwise determinism of S1 inference across machines or environments | [N] |

## Pinned execution revision

| Item | Value |
|---|---|
| Execution revision (research codebase) | commit `03fdb2f6a55c5099781af18f3140a6778cb5b3bd` ("AM1: ER04 first-step validation accepts a bend inside the first step") |
| Characterization protocol freeze | `PH10-CHAR-PROTOCOL-FREEZE-01`, commit `e2f90c2897681b3e3f5d927201a7cdc30028a3f8` (the AM1 commit is this commit plus two changed files) |
| Later commits | two commits after AM1 change only the progress log, no source, script or test file |
| Frozen model | S3-full, checkpoint `s3_full.pt`, sha256 `691a2e8d7a6b06c33fff4cc619ad79bef95c70ef6f8df6011411d992fc6e0b89`, release v1.0 of the upstream repository |
| Upstream model code | https://github.com/ShriramJana/av2-trajectory-prediction at commit `42695f710a77087c9dcd4f94784e55d1b4b2acf0` (clean working tree) |
| Model configuration | `configs/s3_full.yaml`, sha256 `8c5ba15f677b0bcf2fd16544303cad77df64a61f480aafb076b43ba04e4f37bb` |
| Inference settings | CPU, batch size 1, seed 42 |
| Characterization processing set | 1,134 unique scenes, `ids_sha256` `2025688386f0360f492189b90ae3d94e9c07b4d516ef8c2bf7a72794a05b32e3`, processing manifest sha256 `efc38f70f357c0d71be56e019e253c46e0d3de994b1564797a7f79915ee733ac` |
| Failure policy | pause when more than 5 % of at least 20 attempted scenes fail; stage ledger threshold `max_failure_share = 0.05` |
| Selections checksum | `d41fc2b655f0330817505058d65862dc1beb9241877737b36c7ce4b05909b01d`, frozen read-only before any recorded-future access |

The frozen run templates (15 configuration files, one per processing stage and variant) and the freeze record are part of the research records and are not in this repository.

## The AM1 correction

The first run of stage S2 (ego reference construction) rejected 73 scene-variant pairs (18 unique scenes) because a validator check required the first step of the map-following reference to equal the straight-line step length, which is false on a bend. Amendment **AM1** (commit `03fdb2f`) replaced that check with the valid one-sided bound. It changes two files: `src/thesis_safety/t004/reference_batch.py` and `tests/test_t004_reference_batch.py`.

- The 6,731 pairs that had already been built are byte-identical in the corrected run.
- The original S2 runs and ledger are preserved; the corrected run (`S2_AM1`) and an amended ledger cover S1 to S7.
- The reproduction must use the AM1 revision. Using the freeze commit alone reproduces the 73 rejections.

## Environment (as run)

Ubuntu 22.04, Intel Core i5-10300H, about 8 GB RAM, no GPU used for the study runs. Python 3.12.16 in a conda environment. Resolved versions that matter: numpy 2.5.5, pandas 3.1.1, pyarrow 26.0.1, matplotlib 3.11.2, PyYAML 6.0.4, pytest 9.2.0 and the CPU-only build of PyTorch 2.15.0+cpu. The full lists are `requirements-step1-2.txt` and `requirements-step3.txt` in the research codebase; PyTorch was installed from the CPU wheel index:

```bash
pip install --no-deps torch==2.15.0+cpu --index-url https://download.pytorch.org/whl/cpu
```

The environment for this repository's examples is separate and much smaller (`requirements.txt`); the tested versions are in `requirements-tested-py310.txt` and `requirements-tested-py312.txt`.

## Inputs you must obtain

1. **Argoverse 2 Motion Forecasting, validation split**, the files `scenario_<id>.parquet` and `log_map_archive_<id>.json` for each of the 1,134 characterization scenes, under the dataset's CC BY-NC-SA 4.0 terms. The study used only these scenes; do not download the full dataset for this purpose. The list of scene identifiers (the processing manifest) is not included in this draft.
2. **Model weights**: `s3_full.pt` from the v1.0 release of the upstream repository, and the upstream code at the commit above. The upstream code is MIT-licensed; the weights are shared for research and educational use under non-commercial terms.
3. **The research codebase** at the pinned revision, the 15 frozen run templates and the freeze record.

## Stage commands

The stages run in order, one at a time, each with its own authorization in the original study. Every runner accepts `--dry-run` (verifies configuration, manifests and checksums, builds nothing). The command forms below follow the usage documented in each script (the `--run` repetition for the ledger was checked against the script's usage text); the exact invocations were not archived, only their logs, and S0 to S7 were not rerun for this handoff. Use `python -B` (and `-I` where the script documents it) from the research repository root.

| Stage | Command (form) | Output | Expected |
|---|---|---|---|
| S0 gate | verify the freeze record and every checksum in it; `scripts/t004_stage_ledger.py create --ledger L --partition CHAR --ids-sha256 <ids_sha256> --mf09-sha256 <manifest sha256> --max-failure-share 0.05`; dry-run S1 | stage ledger | ledger created; dry-run reads no recorded future |
| S1 forecasts | `scripts/t004_forecast_batch.py --run-config <S1 config> [--dry-run]` | `outputs/t004/characterization/forecasts/<run>/` | 1,134 planned, 0 failed; one `.npz` per scene |
| S2 references (six variants, AM1 code) | `scripts/t004_reference_batch.py --run-config <S2 config> [--dry-run]`, once for each of the six reference runs | `.../references/<run>/` | 1,134 per variant, 0 failed |
| S3 geometry (four runs) | `scripts/t004_measurement_batch.py --run-config <S3 config> [--dry-run]`, once for each of the four geometry runs | `.../geometry/<run>/` | 1,134 per run, 0 failed |
| S4 measurement table | `scripts/t004_measurement_table.py --run-config <S4 config> [--dry-run \| --verify]` | `.../measurements/<run>/` | table manifest checksum recorded in the ledger |
| S5 retention | `scripts/t004_retention.py --run-config <S5 config> [--dry-run \| --verify]`, then `scripts/t004_stage_ledger.py freeze --selections <selections.jsonl>` | `.../retention/<run>/selections.jsonl` | selections checksum above; file read-only |
| S6 retrospective | `scripts/t004_retrospective.py --run-config <S6 config> [--dry-run \| --verify]` (reads recorded futures only after every gate and the selections freeze) | `.../retrospective/<run>/` | 1,134 evaluations, 0 unavailable recorded-ego windows |
| S7 reports | `scripts/t004_report.py --run-config <S7 config> [--dry-run \| --verify]`, **one invocation** that writes both sample folders | `.../reports/<run>/CHAR-R/`, `CHAR-E/` | tables, figure data and figures for 1,000 and 500 scenes |

Each stage gets **one** ledger entry: `scripts/t004_stage_ledger.py append --ledger L --root R --stage S<n> --run <dir>`, with `--run` repeated for every run of that stage (`--run D1 --run D2 ...`: all six reference runs for S2, all four geometry runs for S3). S7 is a single run, so one `--run`. The ledger is hash-chained. A later stage refuses to start unless its predecessors are in the ledger.

## Verification steps

1. `scripts/t004_stage_ledger.py verify --ledger L --root R` passes for S1 to S7, with every chain link intact.
2. `--verify` re-derives S4, S5 and S7 byte for byte in a second process. S6 `--verify` re-reads recorded futures and passed once at S6 completion.
3. The selections checksum is identical in nine places (file, manifests, summaries, ledger, pre-access record, S6 copy) and the file was frozen read-only and recorded before S6 began.
4. The source files hashed in the freeze (173) match the working tree, except the two AM1 files, which differ as recorded.
5. The published-against-saved reconciliation of 14,436 table cells repeats with 0 mismatches.
6. Regression suite: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q` (1,714 passed at the AM1 pre-commit state).

## Totals to expect

1,134 unique scenes; CHAR-R 1,000 and CHAR-E 500, with 366 in both; 0 failures in S1, in each corrected S2 run and in each S3 run; one recorded-future read per scene in S6, after the selections freeze. The headline counts on the [results page](results.md) are the check on S7.

## What this repository adds to the reproduction

The vendored files in `src/thesis_safety/` are the CACR selector and its helpers exactly as used in S5. You can check a result for any single scene without the full pipeline: give `select()` the six ego-frame trajectories, the six confidences and the 50 observed ego positions, and compare with the frozen selection for that scene.

## Checks made for this update (2026-12-12)

| Check | Result |
|---|---|
| Copy of this clone (no `.git`), clean virtual environments from `requirements-tested-py310.txt` (Python 3.10.12) and `requirements-tested-py312.txt` (Python 3.12.16): `python examples/synthetic_quickstart.py --out quickstart_out` | ran; output identical to `examples/expected_output/quickstart_output.txt` on both |
| Same environments: `python examples/synthetic_crossing_entry.py` | ran; output identical to `examples/expected_output/crossing_entry_output.txt` on both. Also ran in a virtual environment holding numpy only |
| Same environments: `python -m pytest -q` | 9 passed on both (4 existing tests, 5 new) |
| `sha256sum -c VENDORED_SHA256.txt` | all nine vendored files OK |
| Headline numbers on the follow-up and crossing-entry pages | compared with the study's final summary files (recorded-ego summary, held-out evaluation file, pool audit); all matched |
| Relative links and images in `README.md`, `NOTICE.md`, `VENDORED.md` and `docs/*.md` | all targets exist |

A later documentation pass re-checked all relative links (all targets exist) and whitespace (`git diff --check`, and the same check on the new files, clean), and opened the hosted demo link in a headless Firefox: it loaded at **3.0 s** with **All six forecasts** selected.

Not repeated: the Argoverse 2 pipelines and any model inference. The offline download was checked only for HTTP 200.
