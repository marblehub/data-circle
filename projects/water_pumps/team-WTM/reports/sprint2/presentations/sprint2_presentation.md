# Sprint 2 presentation and speaking plan

Team WTM | Issue #14, task 26 | Prepared 28 November 2026.
Redesigned 5 December 2026 for a clearer story, writing and visual explanation.

Files: [editable PowerPoint](wtm_sprint2.pptx) and [PDF review copy](wtm_sprint2.pdf).
Six slides; **300 seconds of planned speaking time**. Actual rehearsal and delivery
times have not been recorded. The notes below are also embedded in the PowerPoint.

## Narrative

The story moves from the small repair class to a fair model comparison, the
selected setup, its measured errors, the limits on its use, and the dashboard
handoff. Each slide makes one main claim. The notes carry the detail and
transitions so the slides can stay concise.

| Slide | Main claim | Planned time |
| --- | --- | ---: |
| 1 | Repair cases are the hardest to find | 35 seconds |
| 2 | Accuracy alone hides missed repairs | 50 seconds |
| 3 | Added columns lift macro F1 to 0.683 | 50 seconds |
| 4 | 415 repairs found. 448 missed. | 60 seconds |
| 5 | The score falls when a region is new | 60 seconds |
| 6 | Put results and predictions in one app | 45 seconds |

## Speaker notes

### Slide 1: Repair cases are the hardest to find

Planned time: 35 seconds.

Most records are either functional or non functional. The smaller class is functional needs repair: 4,317 of 59,400 records, about 7.3 percent. Our task was to distinguish these three recorded conditions. We used 47,520 records for development and kept 11,880 for a final check. That separation lets us compare models before evaluating the selected setup. We judged the models by all three conditions and by how many repair cases they could find.

Sources: baseline/baseline_summary.json; final/holdout_result.json; evaluation_plan.md.

### Slide 2: Accuracy alone hides missed repairs

Planned time: 50 seconds.

The majority baseline predicts functional for every record. It gets 54.3 percent right, but finds none of the actual repair cases. This comparison therefore shows accuracy alongside macro F1 and repair recall. Macro F1 gives each condition equal weight. On the same base columns, Random Forest performs better than Logistic Regression. Balanced weights raise Random Forest's repair recall from 21.9 to 51.0 percent, while accuracy falls from 75.6 to 71.0 percent. Finding more repairs comes with more false alarms. Next, we kept the model type fixed and tested added column groups.

Sources: comparisons/model_comparison_table.csv; evaluation_plan.md.

### Slide 3: Added columns lift macro F1 to 0.683

Planned time: 50 seconds.

Age, missing-value indicators and location lift macro F1 from 0.616 to 0.683 with the full 22 columns. Location gives the largest increase in this sequence. The small missing-indicator gain is uncertain relative to fold variation. On full columns, balanced and plain Random Forest score 0.683 and 0.678. Those results are close relative to their variation; the error tradeoff drives our choice. Balanced weights find about 108 more actual repairs per validation fold, with about 310 more false alarms. We selected that setup, then checked it on the reserved records.

Sources: feature_checks/pm3_ladder_comparison_table.csv; comparisons/quantity_comparison_table.csv.

### Slide 4: 415 repairs found. 448 missed.

Planned time: 60 seconds.

On the reserved records, macro F1 is 0.682 and accuracy is 78 percent. The two bars show what those headline scores leave unclear. Among 863 actual repair cases, the model finds 415 and misses 448. That is 48.1 percent recall. Looking from the prediction side, it calls 1,092 records needs repair. Of those, 415 are correct and 677 are false alarms: 38 percent precision. Functional and non functional pumps have F1 around 0.8; repair F1 is 0.425. These measured errors help the team weigh missed repairs against unnecessary checks. Geographic transfer needs a separate test.

Sources: final/holdout_result.json.

### Slide 5: The score falls when a region is new

Planned time: 60 seconds.

When entire validation regions are excluded from fitting, macro F1 falls from 0.683 to 0.489. Mean fold repair recall falls from 48.9 to 3.6 percent. These results do not support reliable repair detection in a new region. Quantity is another boundary. It is included in the supplied test file, but availability before future visits is unconfirmed. The quantity-free alternative scored 0.658 in development only; it is not the saved approved pipeline. Unknown age is also concentrated in a few regions, and small regional groups are uncertain. These are survey-condition results, not forecasts of future failures. The application needs to make those limits visible.

Sources: feature_checks/pm3_region_comparison_table.csv; comparisons/quantity_comparison_table.csv; feature_checks/pm3_feature_location_checks.md.

### Slide 6: Put results and predictions in one app

Planned time: 45 seconds.

After the final labelled check, the pipeline was fitted on all 59,400 labelled records. It delivered 14,850 supplied-test predictions and passed six delivery checks, including matching IDs and identical predictions after reload. Those checks establish format and consistency; the test targets are unknown. Sprint 3 can build on this work: show verified results and regional limits, validate uploaded records, and call the saved pipeline. Bring these parts into one application with the model identity and required inputs visible. Our next deliverable is a working dashboard whose results we can explain.

Sources: final/prediction_check.json; final_model.json; closeout_and_sprint3_handoff.md.

## Rehearsal record

- Presenter: to be recorded.
- Rehearsal date: to be recorded.
- Actual elapsed time: to be recorded.
- Revisions needed to stay within five minutes: to be recorded.
- Presentation delivery: not recorded by preparing these materials.
