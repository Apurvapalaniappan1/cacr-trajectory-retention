# Broader CACR evaluation (follow-up on additional scenes)

This page answers the same question as the [original CACR results](results.md): when only two of six forecast trajectories can be kept, how often does confidence-only **Top-2** drop a mode that comes close to the ego vehicle, and how much of that does **CACR** recover? The original study used 1,134 scenes. This follow-up repeats the comparison, with the **unchanged** CACR rule, on a much larger pool of new scenes, to see whether the original picture holds.

All counts below come from the final recorded-ego report of the follow-up and its summary file; the aggregate tables are in [`docs/data/cacr-follow-up/`](data/cacr-follow-up/). The study is a descriptive evaluation within Argoverse 2. A flag is a **proximity proxy**, not a collision or risk estimate.

## The short version

- CACR **gains** over Top-2 in about **one scene in 90** (64 of 5,648 primary scenes, 30 of 2,335 in a second stratum), measured against the ego path that was actually recorded.
- No swap **lost** a flagged mode (0 of 230 swaps).
- CACR closes about **one fifth** of Top-2's recoverable selection loss (313 to 249 modes in the primary stratum). Capacity loss is untouched, by construction.
- About half of the swaps do not help: in 79 of 161 primary swaps neither mode was flagged against the recorded ego, so the swap cost confidence and bought nothing.

This agrees with the original study: CACR's gains are real but small, and many of its flags do not persist when the reference changes.

## Which scenes

9,021 additional Argoverse 2 validation scenes were downloaded as **candidates** for a separate crossing-entry experiment (see [crossing-entry.md](crossing-entry.md)). They are reused here, but CACR does not inherit that experiment's screen. CACR applied **its own eligibility rules** to every candidate, regardless of the crossing-entry screen:

| Step | All | CHAR (primary) | DEV (secondary) |
|---|---:|---:|---:|
| Candidates acquired | 9,021 | 6,423 | 2,598 |
| Rejected because the focal agent is not a vehicle | 1,038 | 775 | 263 |
| **CACR-eligible scenes** | **7,983** | **5,648** | **2,335** |
| of which inside the relaxed crossing-entry subset | 323 | 234 | 89 |
| of which **outside** that subset | **7,660** | 5,414 | 2,246 |
| Overlap with the original 1,134 scenes | 0 | 0 | 0 |

The 7,660 scenes are those **outside the relaxed crossing-entry subset**: they were not selected for crossing geometry, so the pool is not a crossing-scene sample.

**What was read from recorded futures, and when.** Three things are kept apart:

1. **Structural check (S07), before selection.** A dedicated validator looked at the recorded future records of the AV and focal tracks only to confirm that all 60 timesteps are present, unique and finite with consistent identity. It returned flags and counts, never coordinates or anything derived from their geometry, and only the pass/fail decision could affect which scenes were used. It removed none of the 7,983.
2. **Earlier focal-future reads on 322 tagged scenes.** For 322 of the 7,983 scenes (233 CHAR, 89 DEV) the crossing-entry experiment had earlier read the focal vehicle's recorded positions (timesteps 50 to 79) to build its label. CACR was not changed by this, but those scenes are not outcome-naive. They are tagged, kept, and reported with and without them (see the "322 excluded" rows in the tables).
3. **Recorded-ego reassessment, after selection.** The recorded AV path (timesteps 50 to 79) was read only after the selections were **frozen and checksummed**. The focal future was not read at this step.

**Naming.** The original samples are **CHAR-R** (1,000 scenes) and **CHAR-E** (500 scenes). The follow-up strata are called **CHAR** (5,648, primary) and **DEV** (2,335, secondary) here, and they are different scenes: none overlaps with the original 1,134. CHAR and DEV are reported separately and never pooled. DEV was designated development material, which is why it is a secondary stratum.

Source: [`pool_accounting.csv`](data/cacr-follow-up/pool_accounting.csv).

## What was compared

Unchanged original CACR (anchor on the most confident mode; second slot to the best flagged lower-ranked mode with confidence at least 0.1 times the anchor's) against confidence Top-2, at K = 2. The operating flag is the observation-only constant-velocity reference over 3 s, strict distance below 5 m. Each selection was **frozen and checksummed before the recorded-ego reassessment**, and the same frozen selections are used for every comparison. The recorded-ego window was available for all 7,983 scenes.

**When CACR can swap.** CACR keeps the most confident mode, and it changes the second slot only if **neither of the two most confident modes is flagged** under its operating reference and a lower-ranked flagged mode passes the confidence gate. If either Top-2 mode is already flagged, CACR equals Top-2 in that scene. Swaps are therefore rare (161 of 5,648 scenes in CHAR).

**The 5 m proximity proxy.** A mode is flagged when its centre-to-centre distance to a reference path is strictly below 5 m at any sampled step in the window. The recorded-ego assessment uses the ego path that was actually driven (timesteps 50 to 79, 30 steps) as the reference. This is a proximity measure along one realised path. It says nothing about collisions, and the recorded ego is not a safe counterfactual.

## Results against the recorded ego

### Per swap (denominator = scenes where CACR changed the selection)

| | CHAR (primary) | DEV (secondary) |
|---|---:|---:|
| Swaps | 161 | 69 |
| Added mode still flagged against the recorded ego ("persists") | 82 (50.9 %, 95 % interval 43.3 to 58.5) | 38 (55.1 %, 43.4 to 66.2) |
| Of those, the dropped runner-up was also flagged (net tie) | 18 | 8 |
| **Net gain** (added flagged, dropped not) | **64** (39.8 %, 32.5 to 47.5) | **30** (43.5 %, 32.4 to 55.2) |
| Neither mode flagged (net tie) | 79 | 31 |
| **Net loss** (added not flagged, dropped flagged) | **0** (upper bound 2.3 %) | **0** (upper bound 5.3 %) |

### Why 82 persistent rescues but 64 net gains

These are different counts and both are correct.

- **82** counts swaps where the mode CACR *added* is still flagged against the recorded ego: the rescue "persisted".
- But Top-2 gave up a mode too, the runner-up CACR *dropped*. In 18 of those 82 swaps the dropped mode was **also** flagged, so both modes were flagged: CACR traded one flagged mode for another, and the 18 are **ties**, not gains.
- **64** counts only swaps where the added mode is flagged and the dropped mode is not: CACR kept strictly more flagged modes than Top-2. 82 - 18 = 64.

The same arithmetic holds in DEV: 38 persist, 8 are ties, 30 are net gains.

### Across all scenes (denominator = every assessed scene)

Scenes where CACR changes nothing are ties and stay in the denominator.

| | CHAR (primary) | DEV (secondary) |
|---|---:|---:|
| Scenes assessed | 5,648 | 2,335 |
| Net gain / tie / loss | **64** / 5,584 / **0** | **30** / 2,305 / **0** |
| Net gain rate | 1.1 % (0.9 to 1.4) | 1.3 % (0.9 to 1.8) |
| Swaps made, as a share of scenes | 2.9 % | 3.0 % |
| Scenes with any recorded-ego flag | 783 (13.9 %) | 336 (14.4 %) |
| Flagged modes kept, Top-2 to CACR | 1,138 to 1,202 | 497 to 527 |
| **Recoverable selection loss, modes, Top-2 to CACR** | **313 to 249** | **132 to 102** |
| Capacity loss (unavoidable), modes | 2,123 | 932 |
| Scenes whose flag set differs between operating reference and recorded ego | 362 | 133 |

Recoverable loss falls by 64 modes in CHAR, the same 64 as the net gains. Capacity loss is the same for both selectors because no selection of two can keep more than two flagged modes.

### Confidence cost and observed losses

- **Confidence cost.** Every swap gives up some confidence mass, because the added mode is less confident than the dropped one. Over the 161 CHAR swaps the total is 19.19 (mean 0.12 per swap); over the 69 DEV swaps 7.66 (mean 0.11 per swap). Per scene, including the scenes with no swap, it is about 0.003.
- **Observed losses.** None. No swap replaced a flagged mode with an unflagged one in either stratum (0 of 230). The upper 95 % bound on the per-swap loss rate is 2.3 % (CHAR) and 5.3 % (DEV).

Sources: [`recorded_ego_per_swap.csv`](data/cacr-follow-up/recorded_ego_per_swap.csv) and [`recorded_ego_full_stratum.csv`](data/cacr-follow-up/recorded_ego_full_stratum.csv). The tables also give the same quantities with 322 scenes excluded, whose recorded focal future had been read by the crossing-entry experiment. The conclusions are unchanged (CHAR: 62 net gains in 5,415 scenes; DEV: 29 in 2,246).

## Limits and scope

- **Scope.** The findings describe the **Argoverse 2 scenes that were acquired and screened** here, forecast by one pretrained model. They are not estimates for driving in general, and the pool is not a random draw of the dataset.
- **One reference per question.** Estimates are conditional on the extrapolated-reference operating flag and on the recorded ego as an alternative reference.
- **Dependence between scenes.** No recording identifier exists, so scenes from the same drive cannot be ruled out. The intervals are Wilson intervals at the scene level and are likely somewhat optimistic.
- **Stationary ego.** In the 322 scenes already read by the crossing-entry experiment the AV is mostly stationary, so they say little about moving-ego behaviour.
- **Descriptive, not inferential.** The rule, the 5 m threshold and the horizons were fixed beforehand and not tuned. CHAR from the original study is not used to confirm any later CACR change.
- **No claim about safety.** Nothing here shows reduced collision risk.
