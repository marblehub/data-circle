# Sprint 2 closeout and Sprint 3 handoff

PM-1, [issue #14](https://github.com/marblehub/data-circle/issues/14).
Prepared 28 November 2026. This is a review checklist; it does not change GitHub
issue, milestone or PR status.

## What remains of issue #14

The live issue has tasks 01-04 and 24 checked. Only the following are unchecked:

| Task | Deliverable now prepared | PM-1 action still needed |
| --- | --- | --- |
| 25: combine the sprint findings | [Sprint 2 summary](sprint2_summary.md) | Review and accept the summary, including repair errors, regional limits and the quantity assumption. Publish it and link it from the issue. |
| 26: prepare a five-minute presentation | [Editable six-slide deck](presentations/wtm_sprint2.pptx) and [speaker notes](presentations/sprint2_presentation.md) | Open the deck, check its appearance, rehearse it, record the actual time and trim it if needed. Publish it and link it from the issue. |

The deck allocates 300 seconds across six slides and has 586 spoken words,
about 4.5 minutes at 130 words per minute before pauses. This estimate is not a
timed rehearsal. Preparing the deck does not establish that it has been presented.
Task 26 asks for preparation; record delivery separately if the team presents it.

## Evidence already available

- Evaluation goal, splits and metrics: [evaluation plan](evaluation_plan.md).
- Majority baseline: [results](baseline/baseline_results.md).
- Model comparison and selection: [decision](comparisons/model_comparison.md).
- Combined column and regional findings: [PM-3 report](feature_checks/pm3_feature_location_checks.md).
- Final labelled evaluation: [holdout](final/holdout_result.json).
- Saved model identity: [manifest](final_model.json).
- Prediction delivery: [check](final/prediction_check.json).
- Team preparation, analysis and modeling issues
  [#15](https://github.com/marblehub/data-circle/issues/15),
  [#16](https://github.com/marblehub/data-circle/issues/16) and
  [#17](https://github.com/marblehub/data-circle/issues/17) are closed at this check.
- Task 24 is checked in issue #14. The refactor at `240efb5` was separately
  verified with 199 passing tests and unchanged predictions for 14,850 records.
  That result describes the tested revision, not a fresh run of later changes.

Additional model tuning, XGBoost, CatBoost and extra engineering are not required
by the remaining issue #14 tasks. Keep any such experiments separate from the
saved Sprint 2 model and report their own development evidence.

## PM-1 closeout checklist

- [ ] Review the summary and confirm that it describes the selected saved model.
- [ ] Confirm that the holdout, development and supplied-test results are clearly separated.
- [ ] Open the deck, rehearse it, and fill the rehearsal record in the speaking plan.
- [ ] Publish the summary/deck through the agreed branch and PR route.
- [ ] Link both deliverables from issue #14 and mark tasks 25 and 26 complete.
- [ ] Record any remaining limitations as Sprint 3 tasks with owners.
- [ ] Resolve the Sprint 2 milestone treatment of PR #24 as described below.
- [ ] Close issue #14 after its acceptance criteria are met.
- [ ] Recheck the milestone for remaining open items before closing it.
- [ ] Update the project board and begin the agreed Sprint 3 work.

No new holdout score is needed for these documentation deliverables. Preserve
the existing result; later model experiments must not tune against it.

## Issue closure and milestone closure are separate

At the GitHub check on 28 November 2026, the only open items assigned to the
Sprint 2 milestone were issue #14 and
[draft PR #24](https://github.com/marblehub/data-circle/pull/24).

PM-1 can complete issue #14's summary and presentation work while the refactor
is reviewed. To close the entire Sprint 2 milestone cleanly, choose and record
one of these outcomes for PR #24:

1. **Keep it in Sprint 2:** complete review and merge it, then close the milestone
   once issue #14 and all other items are complete.
2. **Explicitly defer it:** agree with the team that the refactor is a Sprint 3
   integration prerequisite, move it to that milestone, and record the reason.
   The approved Sprint 2 modeling/prediction work remains in `main` at
   `ad8b562`; the refactor lives on `develop`.

Do not mark a draft PR as completed merely to make the milestone appear empty.
GitHub state can change after this check; refresh the milestone before closure.

## Proposed Sprint 3 tasks

These are proposed tasks and owners for PM-1 to agree with the team, not new
GitHub issues or confirmed assignments.

| Priority | Task | Suggested owner | Completion evidence |
| --- | --- | --- | --- |
| First | Agree dashboard purpose and required inputs | PM-1 + PM-4 | A short use-case statement distinguishes displaying saved results, classifying uploaded survey records and prioritizing pre-visit inspections. State whether quantity is available in the chosen workflow. |
| First | Finish refactor integration if deferred | PM-1 with PM-2/3/4 review | PR #24 is accepted, the combined version is checked, and the source/usage guides match that revision. |
| First | Build a small results dashboard | PM-3 + PM-1 | Show the model comparison, scores for all three conditions and regional results from verified reports. Display model run ID, split type and group counts. |
| Next | Add prediction for uploaded records | PM-4 + PM-2 | Call the saved-model API, validate required columns, preserve IDs/order and offer a prediction download. Page rendering does not fit a model. |
| Next | Explain model behavior and limits | PM-3 + PM-4 | Present suitable interpretation and regional/age findings without causal claims. Keep small groups and poor unseen-region repair detection visible. |
| Next | Prepare deployment and repeatable operation | PM-1 + PM-4 | Deploy matching model/manifest/reports and external configuration, set writable logs/history, verify startup and representative inference, and document how to repeat the setup. |
| Optional follow-up | Evaluate additional columns or model tuning | PM-2 + PM-4 | Compare separately using development folds; document settings, gains and error tradeoffs. Any promoted model needs its own identity and appropriate evaluation plan. |
| Finish | Prepare final insights and presentation | Whole team, coordinated by PM-1 | A clear narrative combines useful findings, intended use, limitations and an application demonstration. |

Start with the saved-results page if the prediction use case or input availability
is still undecided. This gives the team a useful application while keeping the
deployment assumptions visible.

The [source guide](../../src/team_wtm/README.md) explains the reusable APIs,
model/report assets and configuration needed by Streamlit or another platform.

## Closing-comment template

Use this only after the review, publication and rehearsal above. Replace the
placeholders with actual links and timing; it is not an assertion that these
actions have already happened.

> Completed the remaining PM-1 deliverables for issue #14.
>
> - Sprint summary: [link to the published summary].
> - Presentation and speaker notes: [links to the published files].
> - Rehearsal: [date, presenter and actual elapsed time].
>
> The summary combines the baseline, model comparisons, selected model,
> reserved labelled evaluation, prediction delivery and main limitations.
> The existing holdout result is preserved.
>
> Tasks 25 and 26 are complete. Task 24 was already recorded as complete.
> Sprint 3 priorities and owners are recorded at [handoff link].
> PR #24 is [merged, or explicitly deferred with a link to the decision].
>
> Issue #14 is ready to close.
