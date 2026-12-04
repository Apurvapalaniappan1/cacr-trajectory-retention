# Results: CHAR-R and CHAR-E

All numbers below come from the aggregate tables in [`docs/data/`](data/) and the figures in [`docs/assets/results/`](assets/results/). Each caption states the **sample**, the **assessment** (which stratum and definition) and the **takeaway**. CHAR-R and CHAR-E are shown separately and are never pooled: they overlap in 366 of 1,134 unique scenes, so they are not independent.

## How to read the results

**Samples.** CHAR-R (1,000 scenes) is representative of the eligible sampling frame (the validation scenes that met this study's structural eligibility rules); prevalence-style statements are limited to that frame. CHAR-E (500 scenes) is enriched for conflict-relevant scenes and is not representative. Both come from the Argoverse 2 Motion Forecasting validation split. Findings are descriptive, not inferential.

**Flag rule.** A mode is flagged under the operating definition when its minimum centre distance to the reference is strictly below 5 m at any sampled step inside the window; it need not stay within 5 m throughout.

**Shared CSV files.** Some CSV files in `docs/data/` hold rows for more than one stratum (operating-flag and alternative-label rows side by side). Each row is identified by its stratum or label column; filter on it before summing or comparing, and never add rows across strata.

**Strata (never mixed in one table).**

| Stratum | Meaning | Caution |
|---|---|---|
| **OP** | CACR's own operating flag: constant-velocity ego reference (ER02-A), 3 s window, centre distance < 5 m (label L01-C) | CACR's gains here are **by construction**, not a finding |
| **ALT** | The same frozen selections re-assessed under the lead alternative definition: map-following ego reference where a unique route exists, otherwise constant velocity (ER04), 6 s window, true footprint clearance at most 1 m (label L03-B) | Applies the same selections; nothing is re-selected |
| **REC** | The same selections re-assessed against the ego path that was actually recorded (ER05), window 0.1 to 3.0 s, centre distance < 5 m | Retrospective only, never an operational reference; one realised path, not a counterfactual |

**Loss decomposition at budget K.** For a set of flagged modes of size n in a scene: *capacity loss* = max(n - K, 0), the part no selector can keep; *recoverable selection loss* = min(n, K) minus the flagged modes retained, the part a better selection could keep. Shares use the flagged modes of the same definition.

**Recall.** The headline metric is **macro recall**: the mean over scenes with at least one flagged mode of (flagged modes retained / flagged modes). Pooled recall (retained over flagged, summed over those scenes) is supporting. **Coverage** is the share of scenes with a flagged mode that retain at least one. The **count oracle** knows the labels and is shown only as a ceiling; it is not deployable.

**Intervals.** Percentile bootstrap resampling whole scenes (10,000 resamples, seed 42, 95 %), withheld when a cell has fewer than 10 units. Exploratory and descriptive.

**Flags are proximity proxies.** A flag means a distance threshold was crossed against an assumed ego reference. It is not a collision, near-miss or risk estimate.

## CHAR-R (1,000 scenes, representative of the eligible sampling frame)

![CHAR-R f1](assets/results/CHAR-R/f1_loss_by_k.png)

**F1. Flagged modes retained, lost to capacity and lost to selection, by budget K (CHAR-R).** Left: ALT lead definition. Right: OP (by construction). At K = 2 the ALT stratum has 779 flagged modes: 250 retained by Top-2, 390 capacity loss and 139 recoverable selection loss. OP has 719: 232 retained, 425 capacity loss, 62 recoverable. *Takeaway:* at K = 2 most of the loss is unavoidable capacity loss, and the recoverable share shrinks quickly as K grows. Source: [`figure_data/f1_loss_by_k.csv`](data/CHAR-R/figure_data/f1_loss_by_k.csv).

![CHAR-R f2](assets/results/CHAR-R/f2_recall_vs_k.png)

**F2. Macro recall of flagged modes by budget K, with CACR (K = 2) and the count oracle (CHAR-R).** At K = 2, ALT: Top-2 0.267, CACR 0.273 (254 against 250 flagged modes retained), oracle 0.655. OP: Top-2 0.293, CACR 0.423 (by construction), oracle 0.529. *Takeaway:* under the stricter ALT definition CACR recovers little of the gap to the oracle; its larger gain under OP reflects that OP is its own flag. Source: [`f2_recall_vs_k.csv`](data/CHAR-R/figure_data/f2_recall_vs_k.csv).

![CHAR-R f3](assets/results/CHAR-R/f3_reference_vs_recorded.png)

**F3. CACR against Top-2 per scene, under the operating reference and under the recorded ego (CHAR-R).** Paired scenes: 1,000. OP: 27 gains, 973 ties, 0 losses. REC: 7 gains, 993 ties, 0 losses. Of the 27 OP gains, 7 remain gains and 20 become ties under the recorded ego. *Takeaway:* most of CACR's operating-reference gains do not persist when the ego path is the recorded one. Source: [`f3_reference_vs_recorded.csv`](data/CHAR-R/figure_data/f3_reference_vs_recorded.csv).

![CHAR-R f4](assets/results/CHAR-R/f4_per_scene_costs.png)

**F4. Per-scene cost of CACR relative to Top-2 (CHAR-R).** Left: probability mass given up (OP flag), zero for the 973 scenes where the set is unchanged. Right: change in minFDE against the recorded focal future (CACR minus Top-2, metres). Across the sample the confidence cost sums to 2.82 (mean 0.0028 per scene, maximum 0.239). *Takeaway:* when CACR changes the set it gives up a visible amount of confidence, and the accuracy effect is mixed, with large swings in both directions. The per-scene source file is not included (it lists scene identifiers); the aggregate statistics are in [`t5_confidence_cost.csv`](data/CHAR-R/tables/t5_confidence_cost.csv).

![CHAR-R f5](assets/results/CHAR-R/f5_displacement_by_k.png)

**F5. Mean minADE and minFDE by budget K, with CACR at K = 2 (CHAR-R, recorded focal future, native 6 s).** minADE: Top-2 1.840 m, CACR 1.846 m, full set (K = 6) 0.966 m. minFDE: Top-2 4.459 m, CACR 4.464 m, full set 2.013 m. CACR against Top-2 on minADE: 4 scenes improved, 16 worsened, 980 unchanged. *Takeaway:* CACR is not selected for accuracy and does not improve it; the cost is small on average. Source: [`f5_displacement_by_k.csv`](data/CHAR-R/figure_data/f5_displacement_by_k.csv).

## CHAR-E (500 scenes, enriched, not representative)

![CHAR-E f1](assets/results/CHAR-E/f1_loss_by_k.png)

**F1. Loss decomposition by budget K (CHAR-E).** At K = 2, ALT: 844 flagged modes, 269 retained, 442 capacity loss, 133 recoverable. OP: 978 flagged, 314 retained, 584 capacity loss, 80 recoverable. *Takeaway:* the same pattern as CHAR-R with more flagged modes per scene, as expected for an enriched sample; counts are not prevalence estimates. Source: [`f1_loss_by_k.csv`](data/CHAR-E/figure_data/f1_loss_by_k.csv).

![CHAR-E f2](assets/results/CHAR-E/f2_recall_vs_k.png)

**F2. Macro recall by budget K (CHAR-E).** At K = 2, ALT: Top-2 0.280, CACR 0.288, oracle 0.621. OP: Top-2 0.289, CACR 0.404 (by construction), oracle 0.514. *Takeaway:* small gain under ALT, larger under OP only because OP is CACR's own flag. Source: [`f2_recall_vs_k.csv`](data/CHAR-E/figure_data/f2_recall_vs_k.csv).

![CHAR-E f3](assets/results/CHAR-E/f3_reference_vs_recorded.png)

**F3. CACR against Top-2 per scene, operating reference and recorded ego (CHAR-E).** Paired scenes: 500. OP: 33 gains, 467 ties, 0 losses. REC: 11 gains, 489 ties, 0 losses; of the 33 OP gains, 11 remain gains and 22 become ties. Under the ALT lead definition (not plotted here) CACR gains in 5 scenes, ties in 494 and loses in 1. *Takeaway:* as in CHAR-R, about two thirds of the operating-reference gains do not persist under the recorded ego. Source: [`f3_reference_vs_recorded.csv`](data/CHAR-E/figure_data/f3_reference_vs_recorded.csv).

![CHAR-E f4](assets/results/CHAR-E/f4_per_scene_costs.png)

**F4. Per-scene cost of CACR relative to Top-2 (CHAR-E).** Same layout as CHAR-R. Confidence cost sums to 4.22 (mean 0.0084 per scene, maximum 0.258). *Takeaway:* higher cost per scene than CHAR-R, consistent with more scenes where CACR changes the set. The per-scene source file is withheld.

![CHAR-E f5](assets/results/CHAR-E/f5_displacement_by_k.png)

**F5. Mean minADE and minFDE by budget K (CHAR-E).** minADE: Top-2 1.859 m, CACR 1.876 m, full set 0.921 m. minFDE: Top-2 4.462 m, CACR 4.488 m, full set 1.918 m. CACR against Top-2 on minADE: 3 improved, 19 worsened, 478 unchanged. *Takeaway:* as in CHAR-R, a small adverse accuracy effect. Source: [`f5_displacement_by_k.csv`](data/CHAR-E/figure_data/f5_displacement_by_k.csv).

## Source tables

Aggregate tables per sample are in `docs/data/CHAR-R/tables/` and `docs/data/CHAR-E/tables/` (same file names). **Filter on the `stratum` column before summing or comparing rows:** OP and ALT rows share files, REC results are in separate files, and the label-informed oracle ceilings are separate, labelled rows.

| File | Content |
|---|---|
| `t1_population_alt_op.csv` | scenes, label availability, flagged scenes and modes, per definition and subset |
| `t1_population_rec_exposure.csv` | recorded-ego window availability and exposure split |
| `t2_loss_by_k_alt_op.csv` | retained, capacity loss and selection loss by K for every definition |
| `t3_coverage_recall_k2_alt_op.csv` | coverage and recall at K = 2 for Top-K, CACR and the oracle |
| `t3r_coverage_recall_k2_recorded.csv` | the same under the recorded ego |
| `t4_paired_alt_op.csv` | paired CACR-against-Top-2 outcomes (gain, tie, loss, modes gained and lost) |
| `t4r_reference_vs_recorded.csv` | outcome transitions from the operating reference to the recorded ego |
| `t5_confidence_cost.csv` | probability mass given up by CACR |
| `t5d_displacement_by_k.csv`, `t5d_displacement_paired.csv` | minADE and minFDE by K and paired changes |
| `t7_sensitivity_status.csv` | which sensitivity analyses were run or deferred |
| `t8_intervals.csv` | bootstrap intervals for the headline quantities |
| `t9_sensitivity_k2.csv`, `t9b_sensitivity_loss_by_k.csv` | sensitivity to alternative extrapolated references (ER01, ER02-B) and to small and large vehicle footprints |
| `b1_flag_rate_by_confidence_rank.csv`, `b2_confidence_flag_association.csv`, `b3_probability_by_flag.csv` | how flag rate relates to confidence rank |

The ranking-sensitivity analyses planned for this study were deferred and no result exists for them.

## Case studies

Three single scenes illustrate the mechanics. They were chosen by fixed rules (the lower median of the qualifying scenes, not the most striking), so they show typical behaviour, and one case each says nothing about how common a pattern is. The case-study figures show forecasts and ego-frame tracks derived from Argoverse 2 scenes and are **not included in this draft** pending a decision on publishing dataset-derived figures. The captions are given here.

**Case 1, CHAR-R: a rescue that survives reassessment.** Top-2 holds modes [2, 3]. CACR replaces mode 3 by mode 0, whose reference distance is 4.30 m inside the 3 s window while mode 3 stays at 6.28 m. Against the recorded ego the added mode is still below 5 m (4.30 m) and the dropped one is not (6.28 m), so the swap is a net gain under both references.

**Case 2, CHAR-R: a rescue whose flag does not persist.** CACR adds a mode because its reference distance is just under the threshold (4.81 m), but the recorded ego passes 6.35 m away, so the mode is no longer flagged. The dropped mode was not flagged either, so the outcome is a tie. A flag defined on a constant-velocity reference can disappear when the reference changes.

**Case 3, development set (79 scenes), exploratory: the 6 s horizon reverses a useful 3 s rescue.** With the 3 s flag, only one mode is flagged and CACR swaps it in, a gain under the recorded ego (2.07 m against 5.61 m). With a 6 s operating flag, the two modes already in Top-2 are flagged (one reaches 0.65 m at 6 s), so CACR exits early and keeps Top-2, and the rescue disappears. **This is exploratory.** The 6 s variant was examined after the characterization results were known, so the comparison is informed by them, and the 79 development scenes are not fresh confirmatory data. Nothing here is evidence that either horizon is better.

In the synthetic viewer in this repository the same mechanics can be explored on invented numbers (see the README).

## Limits

- The ego reference is an assumption (constant velocity, map-following where a unique route exists, or the single recorded path). The recorded ego is one realised path, not a safe-reference counterfactual. The analysis covers one focal vehicle against the AV and ignores other agents.
- The 5 m threshold and the 3 s and 6 s horizons were fixed beforehand and not calibrated; results depend on them.
- Strict ER04 applies only to scenes where a unique map route exists; the other scenes fall back to the constant-velocity reference and are reported separately in the tables.
- CACR's gains are small, many do not persist under the recorded ego, and accuracy changes are slightly adverse on average. These are descriptive findings on two overlapping samples, not evidence of a deployable benefit.
- The report text the CSVs came from carried a stale scope sentence ("DEV only"), corrected by a recorded erratum: these tables cover the characterization partition only (CHAR-R 1,000 scenes, CHAR-E 500 scenes, 1,134 unique, 366 shared). No scene from the held-out confirmation or reserve partitions appears anywhere.
