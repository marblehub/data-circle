# Sprint 2 summary: model development and delivery

Team WTM | PM-1, [issue #14](https://github.com/marblehub/data-circle/issues/14) |
Prepared for closeout review, 28 November 2026.

## Outcome and intended use

Sprint 2 produced a reusable preparation-and-model workflow, comparable model
results, regional checks, and a checked prediction file. The selected model is
a Random Forest with balanced class weights, 300 trees, seed 42, and the 22-column
`full` set. It classifies the pump condition recorded in a survey:
`functional`, `functional needs repair`, or `non functional`.

It is not a forecast of when a pump will fail. The supplied test records already
contain water quantity, so that column can be used for those predictions.
A dashboard intended to prioritize visits must first establish whether quantity
is known before those visits.

The approved modeling and prediction work is in
[main at ad8b562](https://github.com/marblehub/data-circle/commit/ad8b562d3d02957b4272b1efe5e1cd3c0a15c220).
The configuration, reporting, logging and source refactor is separately under
review in [draft PR #24](https://github.com/marblehub/data-circle/pull/24).
The tables below preserve the saved Sprint 2 results; they do not report new fits.

## Data and fair comparison

- 59,400 labelled training records: 47,520 for development and 11,880 reserved
  for the final labelled evaluation.
- Five development folds, seed 42, with records matching across all cleaned
  input columns kept in the same split. ID and target are excluded from grouping.
- Missing-value replacement, scaling and categorical encoding are learned only
  from the fitting records of each fold.
- Macro F1 gives each of the three pump conditions equal weight. Precision is
  the share of predictions for a condition that are correct. Recall is the
  share of actual records in that condition that the model finds. F1 combines
  precision and recall; it is not accuracy.
- Reported variation is the sample standard deviation across five folds.
  Mean fold counts are not totals for the whole development dataset.
- The reserved holdout was evaluated after selection. Its saved result is
  preserved and must not guide further model tuning.

See the [evaluation plan](evaluation_plan.md) and
[baseline explanation](baseline/baseline_results.md).

## Candidate models on the same 13 base columns

| Model | Development macro F1: mean +/- std | Accuracy | Repair recall |
| --- | ---: | ---: | ---: |
| Majority baseline | 0.235 +/- 0.000 | 54.3% | 0.0% |
| Logistic Regression | 0.488 +/- 0.002 | 72.1% | 0.1% |
| Logistic Regression, balanced | 0.521 +/- 0.003 | 58.5% | 58.8% |
| Random Forest | 0.613 +/- 0.005 | 75.6% | 21.9% |
| Random Forest, balanced | 0.616 +/- 0.008 | 71.0% | 51.0% |

The majority baseline ignores all input columns and always predicts functional.
The trained candidates use the same 13 base columns. The baseline gets about 54% accuracy
because that is the largest condition, but it finds no repairs. Logistic
Regression and Random Forest improve macro F1. Balanced class weights increase
repair detection while also producing more false repair alarms.

Source: [model comparison table](comparisons/model_comparison_table.csv).

## What the added columns contributed

The following uses the same balanced Random Forest and development folds:

| Column set | Development macro F1: mean +/- std |
| --- | ---: |
| Base columns | 0.616 +/- 0.008 |
| Add age | 0.631 +/- 0.008 |
| Add missing-value indicators | 0.638 +/- 0.008 |
| Add location: full column set | 0.683 +/- 0.005 |

Location provides the largest incremental gain in this sequence. The small
gain from missing-value indicators is smaller than one fold standard deviation,
so its benefit is uncertain. This is a descriptive comparison, not a formal
significance test or proof of a cause.

The combined full set scores 0.683, compared with 0.420 for
quantity alone and 0.315 for waterpoint type alone. Removing `quantity` and
`quantity_group` together reduces macro F1 to 0.658.
The quantity-free option has development evidence only; it is not the saved
approved pipeline or an independently evaluated holdout result.

Sources: [column-group comparison](feature_checks/pm3_ladder_comparison_table.csv),
[single-column checks](feature_checks/pm3_h6_comparison_table.csv),
[quantity comparison](comparisons/quantity_comparison_table.csv).

## Why balanced Random Forest was selected

On the full columns, balanced Random Forest scores 0.683 +/- 0.005 macro F1,
compared with 0.678 +/- 0.011 for plain Random Forest. Those mean scores are
close relative to the fold variation; they do not establish a statistically
significant advantage.

Balanced Random Forest finds about 108
more actual repairs per validation fold, but raises about
310 more false repair alarms.
Its repair recall is 48.9%, compared with
33.3% for plain Random Forest. Its repair precision
is lower: 38.3% versus 49.4%.

The documented choice favors finding more repairs. The relative financial or
operational costs of missed repairs and false alarms have not been quantified.
Plain Random Forest remains an alternative if avoiding wasted visits is judged
more important. See the [model decision](comparisons/model_comparison.md).

## Final reserved labelled evaluation

The selected setup was fitted on all 47,520 development records and evaluated
on the reserved 11,880 labelled records:

- Macro F1: **0.682**.
- Accuracy: **78.0%**.
- Actual repairs found: **415 of 863**.
- Actual repairs missed: **448**.
- False repair alarms: **677**.

| Pump condition | Precision | Recall | F1 | Actual records |
| --- | ---: | ---: | ---: | ---: |
| Functional | 83.0% | 80.8% | 0.819 | 6,452 |
| Functional needs repair | 38.0% | 48.1% | 0.425 | 863 |
| Non functional | 80.7% | 79.6% | 0.802 | 4,565 |

For a beginner: among 100 actual repair cases, the model finds about 48.
Among 100 records it calls needs repair, about 38 really belong to that condition.
It performs much better for functional and non functional pumps than for repairs.

These are holdout scores, distinct from the development mean and variation.
Sources: [saved holdout JSON](final/holdout_result.json) and
[development scores for every condition](comparisons/per_class_scores.csv).

## Saved pipeline and supplied-test delivery

After the labelled evaluation, the selected pipeline was fitted on all
59,400 labelled records and saved locally. Its manifest records
the model settings, package versions, input fingerprints and supporting results.

- Model run ID: `sprint2-rf-419c9f7abddd`.
- Supplied-test predictions: **14,850**, one per input ID.
- Six recorded checks pass: record count, ID order, output columns, allowed
  targets, no missing predictions and identical predictions after model reload.
- The supplied test records have no known target. Successful delivery does
  **not** establish accuracy on those records.
- Model binaries, datasets and individual prediction records remain outside Git.

Sources: [model manifest](final_model.json),
[delivery check](final/prediction_check.json) and
[prediction instructions](final/prediction_workflow.md).

## Limits that must travel into Sprint 3

1. **Transfer to a new region is weak.** Mean development macro F1 falls from
   0.683 to 0.489 when validation regions are
   excluded from fitting. Mean fold repair recall falls from
   48.9% to 3.6%.
   Across those unseen-region predictions, 163 of 3,454 repairs are found
   (4.7% pooled recall; distinct from the 3.6% mean fold recall).
   Do not present the main-split score as evidence of performance in new regions.
2. **Quantity availability needs a use-case decision.** It is present in the
   supplied test file. Availability before a future visit is unconfirmed.
   A quantity-free workflow needs its own saved model and validation before use.
3. **Unknown age is concentrated by region.** About 95% of unknown ages occur
   in six regions. Age availability and location effects cannot be separated
   cleanly with this analysis.
4. **Some groups are too small.** Regional reports flag groups with fewer
   than 30 actual repairs. Show their counts alongside scores.
5. **Repair detection is still limited.** The reserved evaluation misses more
   than half of actual repairs and produces many false repair alarms. The
   results support further investigation, not an autonomous visit schedule.
6. **Results are associations.** They do not establish why a pump fails.
   Additional tuning and model experiments on separate branches are outside
   this approved Sprint 2 result.

Source: [regional and column findings](feature_checks/pm3_feature_location_checks.md).

## Closeout and next sprint

The [six-slide presentation](presentations/wtm_sprint2.pptx) has a
[five-minute speaking plan](presentations/sprint2_presentation.md).
The [closeout and Sprint 3 handoff](closeout_and_sprint3_handoff.md) records the
remaining PM-1 checks, milestone handling and proposed dashboard priorities.
The draft PR remains a separate integration decision. Preparing these documents
does not itself record team acceptance, a timed rehearsal, issue closure or
presentation delivery.
