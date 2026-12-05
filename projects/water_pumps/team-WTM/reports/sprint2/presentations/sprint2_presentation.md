# Sprint 2 presentation and speaking plan

Team WTM | Issue #14, task 26 | Draft for PM-1 review, 28 November 2026.
Updated 5 December 2026 after presentation review.

Editable deck: [wtm_sprint2.pptx](wtm_sprint2.pptx). Six slides; planned total
**300 seconds (five minutes)**. These are allocated times, not a recorded rehearsal.
Speaker notes are also embedded in the PowerPoint. Rehearse once and record the
actual duration before marking the five-minute acceptance criterion complete.

Slide 2 shows macro F1, accuracy and repair recall from the same five development
folds. The baseline uses no input columns; the four trained candidates use the
same 13 base columns. Arial, larger text, bold numeric values and orange accents
are used throughout the deck.

| Slide | Topic | Planned time |
| --- | --- | ---: |
| 1 | Sprint 2: model results and checked delivery | 40 seconds |
| 2 | Accuracy alone can hide missed repairs | 50 seconds |
| 3 | Location adds the largest score gain | 45 seconds |
| 4 | Repair detection remains the weak point | 65 seconds |
| 5 | New regions and quantity limit its use | 55 seconds |
| 6 | Sprint 3: build and verify the dashboard | 45 seconds |

## Speaker notes

### Slide 1: Sprint 2: model results and checked delivery

Planned time: 40 seconds.

Our goal is to classify the pump condition recorded in the survey: functional, functional needs repair, or non functional. We have 59,400 labelled records for development and final fitting, and 14,850 separate records for predictions. Those separate records have no known answers. Sprint 2 delivered shared preparation, fair model comparisons, regional checks and a saved pipeline with checked predictions. The key distinction is that we are classifying recorded condition. We are not forecasting when a pump will fail or proving which visits should happen first.

Sources: evaluation_plan.md; final_model.json; final/prediction_check.json.

### Slide 2: Accuracy alone can hide missed repairs

Planned time: 50 seconds.

The baseline always predicts functional. Its accuracy is 54.3 percent, but it finds no repairs, so accuracy alone would give a misleading impression. We use macro F1 to give all three conditions equal weight. Logistic Regression and Random Forest both improve on the baseline. Random Forest performs best in this initial comparison. Balanced class weights improve repair detection, with more false repair alarms as the cost. Matching records stay in the same split, and learned preprocessing is fitted only on each fold's fitting records. The reserved holdout was kept out of these choices.

Sources: comparisons/model_comparison_table.csv; evaluation_plan.md.

### Slide 3: Location adds the largest score gain

Planned time: 45 seconds.

We then added column groups to the same balanced Random Forest. Macro F1 rises from 0.616 with the base columns to 0.631 with age, 0.638 with missing-value indicators, and 0.683 with location included. Location gives the largest increase in this sequence. The missing-indicator increase is small relative to variation between folds, so we should not overstate it. Removing quantity and quantity group together lowers the score to 0.658. The combined columns also outperform quantity or waterpoint type alone. These are predictive associations, not explanations of why pumps fail.

Sources: feature_checks/pm3_ladder_comparison_table.csv; comparisons/quantity_comparison_table.csv.

### Slide 4: Repair detection remains the weak point

Planned time: 65 seconds.

We selected balanced Random Forest with the full columns because it finds more actual repairs than plain Random Forest. The two macro F1 scores are close relative to fold variation; the tradeoff, rather than a proven significant difference, drives the choice. Balanced weights find about 108 more repairs per validation fold but raise about 310 more false alarms. On the reserved 11,880 records, macro F1 is 0.682 and accuracy is 78 percent. The model finds 415 of 863 repairs, misses 448 and raises 677 false repair alarms. Functional and non functional pumps have F1 around 0.8; repair F1 is only 0.425. The costs of those errors still need agreement.

Sources: final/holdout_result.json; comparisons/quantity_comparison_table.csv.

### Slide 5: New regions and quantity limit its use

Planned time: 55 seconds.

The strongest warning is regional transfer. When validation regions are completely excluded from fitting, macro F1 falls from 0.683 to 0.489, and mean fold repair recall falls to 3.6 percent. We should not promise reliable repair detection in a new region. Quantity is a second limit. It is present in the supplied prediction records, but we have not confirmed it is available before future inspection visits. Separately, all 14,850 supplied predictions passed six delivery checks. That verifies their format and model consistency, not their accuracy. Age missingness and small regional groups also limit interpretation.

Sources: feature_checks/pm3_region_comparison_table.csv; final/prediction_check.json.

### Slide 6: Sprint 3: build and verify the dashboard

Planned time: 45 seconds.

Sprint 3 should start by agreeing whether the dashboard explains saved results, predicts uploaded records, or supports decisions before visits. That choice determines required inputs, especially quantity. We can then build result and regional views from verified reports and use the saved prediction API for uploaded records. Show the model identity and limits alongside the scores. Keep new feature engineering and tuning separate from the approved Sprint 2 result. To close Sprint 2, PM-1 needs to review the summary, rehearse this presentation and resolve the milestone status of the open refactor PR. The presentation has planned timings, not a recorded rehearsal.

Sources: sprint2_summary.md; closeout_and_sprint3_handoff.md; src/team_wtm/README.md.

## Rehearsal record

- Presenter: to be recorded.
- Rehearsal date: to be recorded.
- Actual elapsed time: to be recorded.
- Revisions needed to stay within five minutes: to be recorded.
- Presentation delivery: not recorded by preparing these materials.
