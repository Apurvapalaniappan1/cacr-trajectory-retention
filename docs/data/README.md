# Source tables

Aggregate tables behind the figures in `docs/results.md`, one folder per sample (`CHAR-R/`, `CHAR-E/`): `tables/` (analysis tables) and `figure_data/` (the data each figure plots). They were copied unchanged from the study's report outputs.

- **Filter on the `stratum` column before summing or comparing rows.** OP and ALT rows share files; REC results are in separate files; label-informed oracle ceilings are separate, labelled rows.
- `figure_data/f4_per_scene_costs.csv` is not included: it lists one row per scene with scene identifiers. The aggregate equivalents are in `tables/t5_confidence_cost.csv` and `tables/t5d_displacement_paired.csv`.
- Values are as produced by the study; column meanings are summarized in `docs/results.md`.
- Labels such as `PH07` and `PH08` inside some tables are the study's internal stage names (retention comparison and retrospective recorded-ego evaluation). `ER02-A`, `ER04` and `ER05` are the constant-velocity, map-following and recorded-ego references; `L01-C` and `L03-B` are the 5 m centre-distance and 1 m footprint-clearance labels (see `docs/results.md`).
