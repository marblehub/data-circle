# Sprint 2 presentation

Team WTM, ReDI School Data Circle 2026.
Prepared 28 November 2026; redesigned 5 December 2026 for closeout review.
Presentation delivery has not been recorded.

- [Editable PowerPoint](wtm_sprint2.pptx): six slides with embedded speaker notes.
- [PDF review copy](wtm_sprint2.pdf): the same six slides exported by PowerPoint.
- [Speaking plan](sprint2_presentation.md): notes, transitions and rehearsal record.
- [Integrated summary](../sprint2_summary.md): detailed results and source links.
- [Closeout and Sprint 3 handoff](../closeout_and_sprint3_handoff.md): remaining checks.

## Story and visuals

| Slide | Purpose | Visual explanation |
| --- | --- | --- |
| 1 | Establish why repair detection matters in this dataset | Condition distribution and the 7.3% repair share. |
| 2 | Explain why accuracy alone is insufficient | Macro-F1 bars with aligned accuracy and repair-recall columns for all five candidates. |
| 3 | Connect column engineering to the selected setup | Column-group comparison and the extra repairs/false-alarm tradeoff. |
| 4 | Make the final evaluation concrete | Actual repair outcomes, predicted repair outcomes and F1 for all three conditions. |
| 5 | Define where use is limited | Seen/unseen-region comparisons with explicit scales, alongside the quantity requirement. |
| 6 | End with a practical Sprint 3 handoff | Results, validated prediction and one tested application, grounded in checked delivery. |

Arial, bold numeric values, high-contrast navy/orange colors, consistent alignment
and restrained grid lines keep the slides readable. Dark opening/closing slides
frame the story; the evidence slides use light backgrounds. The diagrams, bars
and text remain editable PowerPoint elements.

Slide 2 retains the requested accuracy column, including the baseline's **54.3%
accuracy and 0% repair recall**. Its trained candidates use the same 13 base
columns and development folds. The baseline uses no input columns.

## Timing

The slide allocations total five minutes. The 566 spoken words take about
4.4 minutes at 130 words per minute before pauses. Rehearse and record the
actual duration before marking the timing criterion complete. Preparing and
rendering the deck does not record a rehearsal or presentation delivery.

## Figures and interpretation

All numeric values come from the saved Sprint 2 reports. No model was fitted,
no holdout was rescored, and no accuracy is claimed for the unlabelled supplied
test records.

- The condition distribution combines the saved development confusion-matrix
  supports with the holdout supports, totaling 59,400 labelled records.
- Candidate metrics come from `comparisons/model_comparison_table.csv`.
- Column-group scores come from `feature_checks/pm3_ladder_comparison_table.csv`.
  The selected-model error tradeoff comes from the full-column quantity comparison.
- Holdout outcome bars use 415 found and 448 missed among 863 actual repairs,
  and 415 correct versus 677 false alarms among 1,092 predicted repairs.
- Regional comparisons show mean fold results from
  `feature_checks/pm3_region_comparison_table.csv`. Recall has a percentage scale;
  macro F1 has a 0-1 scale.
- Model identity and prediction delivery refer to run
  `sprint2-rf-419c9f7abddd` and the matching saved reports.

Plot axes start at zero. The outcome bars each cover their stated total, so
recall and precision have different denominators. When editing figures, preserve
both their numbers and the corresponding proportions. Keep the deck, notes and
[summary](../sprint2_summary.md) consistent.
