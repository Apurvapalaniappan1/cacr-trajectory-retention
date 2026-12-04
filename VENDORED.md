# Vendored selector files

`src/thesis_safety/` holds six files copied **unchanged** from the research codebase, so the quick start and the viewer run the selector that produced the study results. Their SHA-256 hashes are in `VENDORED_SHA256.txt` (check with `sha256sum -c VENDORED_SHA256.txt`). The files are identical at the pinned execution revision `03fdb2f6a55c5099781af18f3140a6778cb5b3bd` and at the later commits.

| File | Role |
|---|---|
| `cacr.py` | the CACR selector (`select`, `CACRParameters`) |
| `ranking.py` | confidence checks, deterministic ranking (descending confidence, ascending mode index on ties), synchronized separation |
| `ego_reference.py` | observation-only constant-velocity ego reference |
| `frames.py` | rigid 2-D frames (ego frame, focal frame) |
| `scenario.py` | constants and an Argoverse 2 scenario loader (imports `pyarrow`; not used by the quick start) |
| `__init__.py` | package marker |

Two docstrings point to documents that belong to the research codebase and are not part of this repository: `cacr.py` cites the algorithm specification (`CACR_Full_Algorithm.pdf`) and `ego_reference.py` cites the research progress log for an open methodological choice (the velocity window). They are left as they are so the files stay byte-identical.

Selector parameters (`CACRParameters`): horizon 3.0 s, velocity window 0.5 s, threshold 5.0 m (strict), confidence gate 0.1, M = 6 modes, K = 2 kept. The specification describes these as provisional experimental settings.
