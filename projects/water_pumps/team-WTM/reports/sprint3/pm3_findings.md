# Sprint 3 findings: what the model results show

Team WTM, PM-3. Issue #27. Written 1 December 2026, updated 3 December 2026.

This is a short report on the selected Sprint 2 model. It covers useful patterns,
regional limits, and what they may mean for maintenance. The dashboard
(`app/dashboard.py`) and the figures in `reports/figures/sprint3/`
show the same numbers.

## Scope

| Item | Value |
| --- | --- |
| Model run | `sprint2-rf-419c9f7abddd` (`reports/sprint2/final_model.json`) |
| Model | Random Forest, balanced class weights |
| Column set | `full`, 22 columns |
| Development results | 5 folds on 47,520 records (9,504 per fold) |
| Final check | labelled holdout, 11,880 records, scored once |
| Unseen-region check | 5 region folds on the same 47,520 records: each validation region is left out of fitting |

All numbers come from reports linked in `final_model.json`, or from the
importance reports in `reports/sprint2/feature_checks/pm3_importance_*`, which
name the same run.

**How to read this report.** The label is the condition *recorded* at one visit
between 2002 and 2013. The results describe **associations** in that record.
They do not show what causes a pump to fail. They are not forecasts of future
failures.

## 1. How well the model works

| Condition | Precision | Recall | F1 |
| --- | ---: | ---: | ---: |
| Functional | 0.828 | 0.809 | 0.818 |
| Functional needs repair | 0.383 | 0.489 | 0.429 |
| Non functional | 0.809 | 0.793 | 0.801 |

Development folds, mean of 5. Macro F1 0.683 ± 0.005. The labelled holdout gives
almost the same result: macro F1 0.682, repair recall 0.481, repair precision
0.380 (863 repair records; 448 missed, 677 false repair alarms).

- Working and non-working pumps are separated quite well.
- **Pumps that need repair are hard.** About half are found. About 6 in 10
  repair predictions are wrong. This class is only about 7% of records.
- Balanced class weights were chosen to find more repairs. On the same 22
  columns, plain Random Forest finds 33.3% of repairs (precision 49.4%); the
  balanced model finds 48.9% (precision 38.3%). It finds more repairs but
  raises more false repair alarms.

## 2. Useful patterns

Grouped permutation importance (development folds, model refitted without each
fold's records, 5 shuffles per group and fold):

| Column group | Macro F1 drop | Repair recall drop |
| --- | ---: | ---: |
| Location (region, basin, coordinates) | 0.157 | 0.427 |
| Pump technology and water source | 0.150 | 0.266 |
| Water quantity | 0.119 | 0.139 |
| Management and payment | 0.081 | 0.226 |
| Pump age | 0.015 | 0.067 |
| Population and elevation | 0.014 | 0.075 |
| Water quality | 0.002 | 0.006 |
| Missing-value flags | −0.002 | 0.030 |

- **Location** is what the model relies on most, above all for repairs.
- **Pump technology** and **water quantity** matter for the overall score
  (macro F1) as well as for repairs.
- **Management and payment** matter more for repairs than for the overall score.
- **Pump age** adds little once the other groups are present. Sprint 1 still
  shows a large descriptive gap (71.5% working in the youngest group vs 31.4%
  in the oldest), so age is linked to condition but overlaps with other groups.
- **Combining groups helps.** Quantity alone reaches macro F1 0.420, waterpoint
  type alone 0.315, all groups 0.683.

A large drop means the *fitted model* uses the group. It does not mean the group
causes failures. Groups that share information (for example region and
coordinates, or age and region) can hide each other.

### Hypotheses H1–H6

| ID | Status | Main reason |
| --- | --- | --- |
| H1 age | Partly supported | Clear in Sprint 1; small model gain; age is mixed with region |
| H2 location | Supported, with limits | Strongest group; does not transfer to unseen regions |
| H3 water quantity | Supported, with limits | Clear link; quantity is recorded at the same visit |
| H4 technology | Supported | Second strongest group |
| H5 management, payment | Supported | Strong for repairs; direction unknown |
| H6 combined groups | Supported | 0.683 vs 0.420 for the best single field |

Full evidence and open questions are on the page "What does the model rely on?".

## 3. Regional limitations

**Within known regions** (development folds), repair detection differs a lot.
Each development record is validated once, so the counts below are totals over
the 5 folds.

- Higher repair recall: Shinyanga 0.70 (515 repair records), Kigoma 0.64 (464),
  Mwanza 0.63 (151).
- Low repair recall: Tabora 0.11 (35 repair records), Iringa 0.12 (89),
  Tanga 0.24 (55).
- Most missed repairs: Mbeya 192 of 420, Kigoma 168 of 464, Kilimanjaro 157 of
  258, Shinyanga 153 of 515.
- Too few repair records to judge (fewer than 30): Dar es Salaam (3) and
  Pwani (28). Their scores are shown but not interpreted.

**In regions the model has not seen**, repair detection almost stops:

| Split | Macro F1 | Repair recall | Repair precision |
| --- | ---: | ---: | ---: |
| Main folds (regions seen in fitting) | 0.683 | 0.489 | 0.383 |
| Region folds (validation region unseen) | 0.489 | 0.036 | 0.160 |

Repair recall 0.036 is the mean over the 5 region folds. Counted over all
records, the model finds 163 of 3,454 repairs (4.7%) when their region is
unseen, compared with 1,689 of 3,454 (48.9%) when it is seen.

In 17 of 21 regions, repair recall drops to 0–2% once the region is unseen;
only Mwanza (23%), Shinyanga (21%), Ruvuma (8%) and Tabora (3%) keep some. In
10 of the 19 regions with enough repair records, the model finds no repairs at
all. The model has learned region-specific patterns. It should not be used for
a region that is not in its training data.

**Known vs unknown age** (development folds, totals over 5 folds):

| Age | Records | Repair records | Macro F1 | Repair recall | Missed repairs |
| --- | ---: | ---: | ---: | ---: | ---: |
| Known | 30,914 | 2,007 | 0.686 | 0.446 | 1,112 |
| Unknown | 16,606 | 1,447 | 0.671 | 0.549 | 653 |

**Age and region are mixed.** 95% of records with unknown age are in six
regions (Shinyanga, Mbeya, Kagera, Mwanza, Dodoma, Tabora). In Dodoma, Kagera,
Mbeya and Tabora, age is unknown for every record. So the higher repair recall
for unknown age may reflect these regions rather than age itself; this analysis
cannot separate the two.

## 4. Maintenance implications

These are suggestions for discussion, based on associations only.

1. **Use the model to rank, not to decide.** Repair predictions are often wrong
   (precision 0.38), so a predicted repair should lead to a check, not a repair
   order.
   This needs water quantity to be known before the visit, because it is
   recorded at the same visit as the condition. Otherwise the team's plan B
   (the same model without quantity, macro F1 0.658) applies, which still needs
   its own saved model.
2. **Do not rely on it for repairs alone.** About half of real repair cases are
   missed. Regular visits are still needed.
3. **Only use it in regions it has seen.** For a new region, it finds almost no
   repairs. New data from that region is needed first.
4. **Low-recall regions need extra attention**, for example Tabora, Iringa and
   Tanga. A good overall score can hide poor repair detection: Iringa has the
   second-highest accuracy (0.894) but finds only 12% of its repairs.
5. **Better records would help.** Construction year is missing for whole
   regions, and water quantity is recorded at the same visit as the condition.
   Recording these before a failure would make the link clearer.

## 5. Limitations

- The label is one recorded condition per pump, not its history.
- The records are from 2002–2013 and may not describe pumps today.
- Importance is measured for one model type (Random Forest) and one column set.
- Shuffling one group keeps related groups unchanged, so shared information
  can make a group look less important.
- Water quantity may partly describe the same breakdown as the label.
- The numbers in this report and in the H1–H6 cards are written by hand from
  the reports. If the model is retrained, they must be updated; the dashboard
  charts and figures update from the reports.
- SHAP was not used. Grouped permutation importance answers the question for
  whole column groups, which is easier to explain.

## Reproduce

```
uv run team-wtm features importance
uv run python -m team_wtm.analysis.results_figures
uv run streamlit run app/dashboard.py
```
