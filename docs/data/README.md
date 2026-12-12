# Source tables

Aggregate tables behind the figures in `docs/results.md`, one folder per sample (`CHAR-R/`, `CHAR-E/`): `tables/` (analysis tables) and `figure_data/` (the data each figure plots). They were copied unchanged from the study's report outputs.

- **Filter on the `stratum` column before summing or comparing rows.** OP and ALT rows share files; REC results are in separate files; label-informed oracle ceilings are separate, labelled rows.
- `figure_data/f4_per_scene_costs.csv` is not included: it lists one row per scene with scene identifiers. The aggregate equivalents are in `tables/t5_confidence_cost.csv` and `tables/t5d_displacement_paired.csv`.
- Values are as produced by the study; column meanings are summarized in `docs/results.md`.
- Labels such as `PH07` and `PH08` inside some tables are the study's internal stage names (retention comparison and retrospective recorded-ego evaluation). `ER02-A`, `ER04` and `ER05` are the constant-velocity, map-following and recorded-ego references; `L01-C` and `L03-B` are the 5 m centre-distance and 1 m footprint-clearance labels (see `docs/results.md`).

## Tables for the broader CACR evaluation and the crossing-entry experiment

Two further folders hold aggregate tables written for the reports [`cacr-follow-up.md`](../cacr-follow-up.md) and [`crossing-entry.md`](../crossing-entry.md). They are computed from the studies' final summary files, with no scenario identifiers, per-scene predictions or labels. Values are copied as reported, rounded as shown.

- `cacr-follow-up/` : `pool_accounting.csv` (scenes at each eligibility step; CHAR primary and DEV secondary strata are never pooled), `recorded_ego_per_swap.csv` (outcomes per scene where CACR changed the selection, with and without the 322 scenes whose focal future the crossing-entry experiment had read) and `recorded_ego_full_stratum.csv` (outcomes over all assessed scenes, retained, recoverable and capacity loss, confidence cost). Intervals are 95 % Wilson intervals at the scene level.
- `crossing-entry/` : `heldout_scores.csv` (Brier, log loss, AUROC, average precision per model, 224 held-out scenes), `paired_contrasts.csv` (paired Brier differences with 95 % intervals over location groups), `strata_brier.csv` (Brier by sub-group; most sub-groups hold few entries and are descriptive) and `population_counts.csv`.

These folders follow the same licence note as the rest of `docs/data/`: derived from Argoverse 2 (CC BY-NC-SA 4.0), see `NOTICE.md`.
