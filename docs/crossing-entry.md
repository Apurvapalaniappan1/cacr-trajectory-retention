# Learned crossing-entry probability

This experiment asks a different question of the **same pinned forecaster** used for CACR. It is not about which two of six trajectories to keep. It asks: **how likely is the focal vehicle to enter a crossing zone within the next 3 s?** The output is **one crossing-entry probability per scene**. It is kept separate from CACR's two-trajectory decision, and the two do not feed each other.

All results are on held-out scenes, descriptive of this scene pool, and say nothing about real-world safety. Aggregate tables are in [`docs/data/crossing-entry/`](data/crossing-entry/).

## Why this complements CACR

Both parts ask what a six-mode forecast can tell a downstream user. CACR asks which two modes to keep when the budget is tight. This experiment asks what the forecast says about one event, when the whole set can be used. Together they probe whether the confidence the forecaster attaches to its modes carries conflict-relevant information, and how well that information survives when it is reduced to a small output.

## Definitions

- **Crossing zone.** A circle of **3 m** radius at the point where the map routes of the ego vehicle (the AV) and the focal vehicle cross. It is defined from the static map and the observed history only. Relaxed matching of the vehicles to map routes is the primary setting; stricter matching is a sensitivity check (58 of the 224 held-out scenes keep the same zone under it).
- **Event ("entry").** The focal vehicle's **recorded** position is inside the zone within **3 s** after the last observed step. This is the label and is read only after the models are frozen.
- **Raw entry mass.** The sum of the confidence the forecaster assigns to those of its six predicted paths that enter the zone within the same 3 s window. It is a number between 0 and 1 that comes straight from the forecast. It is not fitted to anything.
- **Brier score.** The mean squared difference between the predicted probability and the outcome (0 or 1). **Lower is better.** A forecast that always says the base rate scores 0.2162 here.

## What was done

1. **Feasibility pilot (13 scenes).** The pilot checked whether we could extract forecast features and recorded crossing-entry labels. With a 0.5 cutoff chosen after the outcomes were known, raw forecast entry mass agreed with 13 of 13 outcomes. A simple distance-and-speed rule agreed with 12 of 13. These counts describe the pilot. All 13 scenes were excluded from the held-out set.
2. **Candidate pool and screening.** 9,021 further validation scenes were downloaded and screened with observed data only. After screening, 126 scenes formed the **development** set and 224 the **held-out** set, split by map location so that no location is in both. Development scenes within 100 m of a held-out zone were removed, and any scene opened earlier in other work was excluded from the held-out set.
3. **Development.** Forecasts and labels were produced for the 126 development scenes (44 entries, 82 non-entries). **The development labels were used to fit the models**, with grouped cross-validation by location, and nothing was tuned. The models and the held-out predictions were then **frozen with checksums, and only after that were the held-out labels opened**.
4. **Held-out evaluation.** The 224 held-out scenes (70 entries, 154 non-entries, 114 location groups) were labelled once and scored from the frozen predictions.

## The four compared models

| Model | Input | Fitted? |
|---|---|---|
| Observed motion | distance to the zone, approach speed, time to zone | yes |
| Raw mass | raw entry mass from the forecasts | no |
| Mass-only calibration | the raw mass, passed through a logistic calibration | yes |
| Four-feature model | the mass plus entropy, spread of the paths and maximum confidence | yes |

Fits use L2 logistic regression with fixed settings.

## Held-out results

**Held-out Brier score (224 scenes; lower is better):**

| Model | Brier | Log loss | AUROC |
|---|---:|---:|---:|
| Observed motion | 0.0939 | 0.303 | 0.934 |
| Raw entry mass | **0.0526** | 0.257 | 0.979 |
| Mass-only calibration | 0.0560 | **0.195** | 0.979 |
| Four-feature model | 0.0588 | 0.204 | 0.971 |
| Constant prevalence | 0.2162 | 0.624 | 0.500 |

Source: [`heldout_scores.csv`](data/crossing-entry/heldout_scores.csv).

**Paired comparisons** (difference in Brier score per scene, 95 % interval from resampling whole location groups, 2,000 resamples):

| Comparison | Difference | 95 % interval | Reading |
|---|---:|---|---|
| Mass-only calibration minus four-feature (primary) | -0.0028 | -0.0073 to +0.0013 | positive would favour the four-feature model; the interval contains zero and the estimate is slightly negative, so **no evidence of a Brier improvement from the extra features** |
| Observed motion minus mass-only calibration | +0.0379 | +0.0188 to +0.0570 | positive favours the forecast mass; the whole interval is above zero |
| Raw mass minus mass-only calibration | -0.0034 | -0.0159 to +0.0092 | not distinguishable |

Source: [`paired_contrasts.csv`](data/crossing-entry/paired_contrasts.csv).

### How to read this

- **Forecasts help beyond observed motion.** The raw forecast mass scores roughly half the Brier score of a model built from observed distance and speed, and the paired interval for the calibrated version is above zero.
- **No evidence of Brier improvement from the extra features.** The four-feature model scored 0.0588 against 0.0560 for mass-only calibration. The primary interval (-0.0073 to +0.0013) includes zero, so this is no evidence of a Brier improvement from the extra features. The point estimate is slightly in favour of mass-only calibration.
- **Calibration helped log loss, not Brier.** Mass-only calibration improved **log loss** over raw mass (0.195 against 0.257) but not Brier (0.0560 against 0.0526, not distinguishable).
- **Caution on separation.** The strong separation is partly structural: in 162 of 224 scenes (72 %) the raw mass is exactly 0 or 1, meaning all six modes agree on whether the zone is entered. Sub-groups hold few entries (3 to 40), so the strata in [`strata_brier.csv`](data/crossing-entry/strata_brier.csv) are descriptive.
- **A simple rule, for reference.** A yes/no rule "enters if the straight-line time to the zone is at most 3 s" agrees with the outcome in 196 of 224 scenes (55 true yes, 141 true no, 13 false yes, 15 false no). This is descriptive only.

## Caveats

- **Screened population.** Scenes are those with a vehicle focal agent, complete observed input and exactly one crossing zone that the relaxed matching accepts. The result describes that kind of scene, not all driving.
- **Forecaster input provenance (unresolved).** The Argoverse 2 publication states that object positions are smoothed over time, without giving the window, and in some scenes the map holds lanes more than 100 m from the observed ego path. Whether either carries information from after the cutoff is not established, so observed inputs may carry some later information. The pinned input is used as released, and this applies to every result here.
- **Selection.** The focal vehicle and the 11 s window were chosen by the dataset using the whole window.
- **Dependence.** No recording identifier exists, so scenes from one drive in different locations cannot be detected.
- **Intervals.** Resampling is over 114 location groups; the intervals are descriptive and may be somewhat optimistic.

## Relation to CACR

This is a different output from CACR's. CACR keeps two trajectories and its value is measured by how many flagged modes survive. The crossing-entry model returns one probability and its value is measured by Brier score on an event. They share only the forecaster and the descriptive stance. The broader CACR evaluation reuses the same downloaded scenes, but under CACR's own eligibility rules rather than this experiment's screen ([cacr-follow-up.md](cacr-follow-up.md)).

## Reproducing the pipeline

The AV2 experiment was run in the research checkout and needs Argoverse 2 scenes, the pinned checkpoint and frozen manifests (see [reproduction.md](reproduction.md)). A small **synthetic** example, on invented scenes, runs the same feature, fitting and scoring code from this repository:

```bash
python examples/synthetic_crossing_entry.py
```

Its scores are for the invented scenes and say nothing about the results above.
