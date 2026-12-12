# Vendored research files

`src/thesis_safety/` holds nine files copied **unchanged** from the research codebase: six for the CACR selector, so the quick start and the viewer run the selector that produced the study results, and three for the crossing-entry experiment. Their SHA-256 hashes are in `VENDORED_SHA256.txt` (check with `sha256sum -c VENDORED_SHA256.txt`). The six CACR files are identical at the pinned execution revision `03fdb2f6a55c5099781af18f3140a6778cb5b3bd` and at the later commits. The three `entry_*.py` files are identical to the research checkout at commit `598fe02` ("Entry-probability study: protocol v4, config, decisions, pipeline and tests"), the commit that added them, and were byte-compared with the working tree on 2026-12-12.

| File | Role |
|---|---|
| `cacr.py` | the CACR selector (`select`, `CACRParameters`) |
| `ranking.py` | confidence checks, deterministic ranking (descending confidence, ascending mode index on ties), synchronized separation |
| `ego_reference.py` | observation-only constant-velocity ego reference |
| `frames.py` | rigid 2-D frames (ego frame, focal frame) |
| `scenario.py` | constants and an Argoverse 2 scenario loader (imports `pyarrow`; not used by the quick start) |
| `__init__.py` | package marker |
| `entry_features.py` | crossing-entry features from six forecast paths: raw entry mass (confidence of paths entering the zone within 3 s), entropy, spread, maximum confidence |
| `entry_models.py` | the compared models (observed motion B, raw mass M1, mass-only calibration M2, four-feature M3) and a small L2 logistic fit; numpy only |
| `entry_evaluate.py` | Brier score, log loss, AUROC, paired bootstrap over location groups, operational gates; numpy only |

Two docstrings point to documents that belong to the research codebase and are not part of this repository: `cacr.py` cites the algorithm specification (`CACR_Full_Algorithm.pdf`) and `ego_reference.py` cites the research progress log for an open methodological choice (the velocity window). They are left as they are so the files stay byte-identical.

Selector parameters (`CACRParameters`): horizon 3.0 s, velocity window 0.5 s, threshold 5.0 m (strict), confidence gate 0.1, M = 6 modes, K = 2 kept. The specification describes these as provisional experimental settings.
