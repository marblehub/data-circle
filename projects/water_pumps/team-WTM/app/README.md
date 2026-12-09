# PumpWatch dashboard (Issue #27)

How to open and read the Team WTM results dashboard.

*Author: Tayaphon Rodsai (PM-3)*

## What it is

**PumpWatch** is a Streamlit dashboard that presents the whole water pump
project: the problem, the data, the selected model, where it works, what it
relies on, and what the results mean for maintenance.

- It only **reads saved reports** from `reports/`. It does not train a model and
  does not need the raw data or the model file.
- Every report is **checked against the selected model**
  (`reports/sprint2/final_model.json`, run `sprint2-rf-419c9f7abddd`) before it
  is shown. A changed or wrong report is refused.
- All results are **associations** in the recorded data, not causes and not
  forecasts of future failures.

## How to open it

Run these commands from the `team-WTM` folder, one at a time.

**1. Get the branch** (until it is merged into `develop`):

```bash
git fetch origin
git switch feature/27-results-pages
```

If `git switch` refuses, commit or stash your own changes first.

**2. Install the packages** (only the first time, or after `uv.lock` changes):

```bash
uv sync
```

**3. Start the dashboard:**

```bash
uv run streamlit run app/dashboard.py
```

Wait 30–60 seconds. When you see `Local URL: http://localhost:8501`, the
browser opens by itself (or open that address yourself).

**4. Stop it:** press **Ctrl+C** in the terminal.

> **Note:** The two maps need an **internet connection** to draw the country
> outlines. Everything else works offline.

## What is in it

| Tab | What it shows |
|---|---|
| 🏠 **Overview** | Problem, goal, research questions, hypotheses H1–H6, data, modelling approach, three key messages |
| 📂 **The data** | Pumps per condition, a map of Tanzania by region, condition by group (quantity, extraction type, age, management) |
| 📊 **Model results** | 1. The final model on the holdout · 2. Which features make the model better (feature ladder) · 3. Regions: seen vs unseen, missed repairs, map · 4. More feature checks (H6, quantity) · 5. What the model relies on (permutation importance) · 6. Technical specifications |
| 📝 **Summary & recommendations** | Main results, H1–H6 with their evidence, limitations and recommendations |
| 📚 **Glossary** | Every technical term in plain English, with an example from our results |
| 👥 **About us** | The team members and their GitHub profiles |

The **sidebar** has a region picker. It changes the region spotlight in
*Model results → Regions*.

## Where the numbers come from

| Part | Source | Made by |
|---|---|---|
| Model comparison, holdout, scores per condition | `reports/sprint2/comparisons/`, `reports/sprint2/final/` | PM-4, Sprint 2 (#17) |
| Feature ladder, H6, regions, age | `reports/sprint2/feature_checks/pm3_*` | PM-3, Sprint 2 (#16) |
| Permutation importance | `reports/sprint2/feature_checks/pm3_importance_*` | PM-3, Sprint 3 (#27) |
| Data overview (counts, map) | `reports/sprint3/pm3_overview_*` | PM-3, Sprint 3 (#27) |

Code: layout in `app/dashboard.py`; reading and checking the reports in
`src/team_wtm/analysis/results.py`; glossary in `src/team_wtm/analysis/glossary.py`.

## Figures and downloads

- Every chart in the dashboard has a **camera button** (top right of the chart).
  It downloads a **PNG at 300 dpi**.
- Presentation figures (PNG, 300 dpi) are in `reports/figures/sprint3/`.

## Re-create the reports and figures

Only needed if the data or the selected model changes.

```bash
uv run team-wtm features importance                 # importance reports (needs data)
uv run python -m team_wtm.analysis.overview          # data overview (needs data)
uv run python -m team_wtm.analysis.results_figures   # presentation figures
uv run pytest -q                                     # check everything
```

## Known limits

- The hypothesis text (H1–H6) and the findings report are written by hand
  from the reports. If the model is retrained, they must be updated; the charts
  and numbers on the pages update automatically.
- Use the model to rank pumps for inspection **only if water quantity is known
  before the visit** (otherwise plan B: the model without quantity).
- The model does not transfer to regions it has never seen.
- A prediction page (upload pump records, get predictions) is Tari's #28. It
  can become a tab once the approved model file is available.

## Questions

Ask Taya (PM-3) on the team channel or comment on the #27 pull request.
