# 💧 Team WTM - Water Pump Functionality Prediction

**ReDI School Data Circle 2026**

> A team data-science project investigating Tanzanian water-pump functionality using exploratory data analysis, geospatial analysis, and machine learning, with a focus on producing useful insights for maintenance prioritisation.

**Current status:** 🟡 Sprint 2 closeout: summary and presentation prepared for review; Sprint 3 dashboard preparation on develop.

---

## Project Overview

Reliable access to clean water depends not only on installing water infrastructure, but also on identifying pumps that are failing, require repair, or are no longer operational.

This project uses data from the **DrivenData "Pump it Up: Data Mining the Water Table"** challenge to investigate water-pump functionality across Tanzania.

The dataset originates from **Taarifa and the Tanzanian Ministry of Water**.

Our goal is not only to build an accurate classification model, but also to understand the factors associated with pump functionality and explore how data-driven insights may support maintenance planning and prioritisation.

---

## Problem Statement

Each water point belongs to one of three operational classes:

| Status | Meaning |
|---|---|
| `functional` | The pump is operational |
| `functional needs repair` | The pump operates but requires repair |
| `non functional` | The pump is not operational |

This is therefore a **supervised multiclass classification problem.**

The prediction workflow can be summarized as:

Input features (X) -> Machine-learning model -> Predicted pump status (status_group)

The input features include geographical, technical, management, water-resource, and temporal information about each water point.

---

## Project Objectives

The project has four main objectives:

1. Explore and assess the quality of the Tanzanian water-point dataset.
2. Identify factors associated with water-pump functionality.
3. Develop and compare machine-learning classification models.
4. Communicate useful findings that may support maintenance prioritisation.

Where feasible, the final results will also be presented through an interactive dashboard.

---

## Research Questions

Initial research questions include:

- Are older pumps more likely to require repair or become non-functional?
- Does pump or extraction type influence functionality?
- Are particular regions or basins associated with higher failure rates?
- How are water quantity and water quality related to pump status?
- Does management structure show an association with pump functionality?
- Does installer or funder information provide useful predictive information?
- Which features are most useful for distinguishing pumps that need repair from fully functional pumps?
- Can geographical and predictive information help identify areas where maintenance attention may be most valuable?

These questions may be refined as the exploratory analysis progresses.

---

## Data

The dataset contains more than 40 variables describing water points across Tanzania.

Features include:

- geographical coordinates;
- region and basin;
- construction year;
- installer and funder;
- water source;
- water quantity and quality;
- extraction method;
- pump type;
- management structure;
- payment information;
- population served;
- recording date.

### Data Source

The project is based on the DrivenData competition:

**Pump it Up: Data Mining the Water Table**

https://www.drivendata.org/competitions/7/pump-it-up-data-mining-the-water-table/

The original dataset is **not stored in this repository**.

You can obtain the data from the official source and place the files locally under:

```text
data/raw/
```

Processed datasets should be stored locally under:

```text
data/processed/
```

CSV, ZIP, Parquet, Excel, pickle, and similar data files are excluded from Git through `.gitignore`.

The repository's MIT licence applies to the project code only and does not relicense the original dataset.

---

# Team

| Role | Primary Responsibility |
|---|---|
| **PM-1** | Project coordination, integration, GitHub/project management, shared technical work |
| **PM-2** | Data quality, preprocessing, and supporting analysis |
| **PM-3** | Exploratory analysis, visualisation, and geospatial analysis |
| **PM-4** | Modelling, evaluation, model interpretation, and deployment support |

These responsibilities are not strictly fixed. All team members are expected to:

- understand the overall project;
- participate in code reviews;
- contribute to discussions and sprint reviews;
- document their work;
- support other team members where necessary;
- gain exposure to different parts of the data-science workflow.

---

# Project Plan

The project follows three main sprints.

## Sprint 1: Exploratory Data Analysis

**Weeks 1-3**

Main activities:

- development-environment setup;
- dataset documentation;
- data-quality assessment;
- missing-value analysis;
- duplicate and invalid-value investigation;
- exploratory data analysis;
- target-class analysis;
- categorical-variable investigation;
- geospatial analysis;
- hypothesis definition;
- research-question refinement;
- initial feature engineering.

### Sprint 1: Deliverables

- hypotheses and research questions;
- data-quality findings;
- exploratory visualisations;
- documented analytical decisions;
- reproducible notebooks and scripts;
- 5-minute sprint presentation.

---

## Sprint 2: Model Development

The [Sprint 2 summary](reports/sprint2/sprint2_summary.md) combines the model
results, selected setup, delivery checks and limitations. See the
[presentation](reports/sprint2/presentations/README.md) and
[closeout/Sprint 3 handoff](reports/sprint2/closeout_and_sprint3_handoff.md).


The [shared evaluation plan](reports/sprint2/evaluation_plan.md) defines the
working splits, majority baseline and results format for issue #14.


**Weeks 4-6**

Main activities:

- preprocessing pipeline development;
- feature engineering;
- feature selection where appropriate;
- baseline modelling;
- model comparison;
- cross-validation;
- hyperparameter tuning where justified;
- model evaluation.

Potential models include:

- Logistic Regression;
- Random Forest;
- Gradient Boosting;
- other justified classification methods.

### Evaluation Metrics

Model performance will be assessed using:

- accuracy;
- precision;
- recall;
- F1-score;
- confusion matrix;
- class-specific performance.

Particular attention will be given to the `functional needs repair` class because identifying these pumps may be relevant for preventive maintenance.

### Sprint 2: Deliverables

- processed modelling dataset;
- reproducible preprocessing and modelling pipeline;
- model comparison;
- documented evaluation results;
- interpretation of model performance;
- 5-minute sprint presentation.

---

## Sprint 3: Insights and Deployment

**Weeks 7-9**

Main activities:

- model interpretation;
- feature-importance analysis;
- SHAP or related explainability methods where appropriate;
- investigation of nonlinear relationships and interactions;
- comparison of findings with initial hypotheses;
- geospatial presentation of results;
- analysis of model and data limitations;
- maintenance-oriented interpretation;
- optional Streamlit dashboard;
- final presentation.

### Sprint 3: Deliverables

- interpretation of model results;
- key findings and limitations;
- complete GitHub repository;
- optional interactive dashboard;
- final presentation.

---

# Repository Structure

```text
team-WTM/
├── app/
│   └── ...
│
├── data/
│   ├── raw/
│   │   └── data_dictionary.md
│   ├── processed/
│   │   └── processed_data_dictionary.md
│
├── notebooks/
│   └── ...
│
├── reports/
│   ├── cleaned_data_export.md
│   ├── figures/
│   │   └── additional_eda/
│   └── sprint1/
│       ├── README.md
│       ├── additional_eda.md
│       ├── additional_eda/
│       │   └── summary.json
│       ├── decisions.md
│       ├── data_quality_findings.md
│       ├── research_framework.md
│       └── presentations/
│           ├── README.md
│           └── wtm_sprint1.pptx
│
├── src/
│   └── team_wtm/
│       ├── data/           # loading, cleaning, record preparation and export
│       ├── modeling/       # columns, preprocessing, estimators, fitting and prediction
│       ├── evaluation/     # shared splits, baseline, comparisons and scores
│       ├── analysis/       # EDA, feature investigations and charts
│       ├── config.py       # central configuration
│       ├── cli.py          # terminal arguments and presentation
│       ├── artifacts.py    # model/report identity and checksums
│       ├── runtime.py      # workflow history
│       ├── logging_config.py
│       └── ...             # small compatibility modules for previous imports
│
├── tests/
│   ├── conftest.py
│   ├── unit/
│   └── integration/
│
├── .gitignore
├── .python-version
├── LICENSE
├── README.md
├── workflow.md
├── pyproject.toml
└── uv.lock
```

### `data/`

Contains local raw and processed datasets together with version-controlled documentation describing the data.

Actual datasets are not committed to GitHub.

### `notebooks/`

Contains exploratory Jupyter notebooks.

Notebook names should be descriptive and sequential, for example:

```text
01_target_distribution_pm2.ipynb
02_data_quality_pm2.ipynb
03_pump_age_analysis_pm3.ipynb
04_geospatial_analysis_pm3.ipynb
```

Exploratory notebooks should not become the permanent home of reusable project logic.

### `src/team_wtm/`

Contains reusable workflows grouped by responsibility. The CLI, notebooks and
dashboard call the same functions. See the [source and deployment guide](src/team_wtm/README.md)
for the module map, reading order and application examples.

Small modules at the package root preserve earlier imports and module commands.
They forward to the grouped implementation. Keep them when deploying: existing
saved pipelines also contain references to these earlier import paths.

### `reports/`

Contains:

- figures and interactive visualizations under `reports/figures/`;
- Sprint 1 findings, decisions and research questions under `reports/sprint1/`;
- the Sprint 1 deck under `reports/sprint1/presentations/`;
- final project outputs.

### `app/`

Reserved for the optional Streamlit application.

### `tests/`

Contains tests for reusable project code.

## Sprint 1 results and presentation

The [integrated findings](reports/sprint1/README.md) bring together the
quality audit, categorical EDA, geospatial analysis and additional checks.
The [research framework](reports/sprint1/research_framework.md) defines the
questions and H1-H6. The [decision log](reports/sprint1/decisions.md) distinguishes
implemented rules from Sprint 2 work.

The [presentation archive](reports/sprint1/presentations/README.md) preserves
`wtm_sprint1.pptx`, confirmed by the owner as presented, with embedded speaker
notes and supporting categorical figures.

The integration summary links to the original analysis reports and aggregate
results at pinned revisions, including work from separate PRs.

## Data Audit and Cleaning Workflow

[`notebooks/data_audit.ipynb`](notebooks/data_audit.ipynb) presents the audit and
explains cleaning decisions. It imports its reusable logic from
[`src/team_wtm/data/cleaning.py`](src/team_wtm/data/cleaning.py), which also provides a standalone
pipeline. Update shared rules in the script so both entry points stay consistent.

| Function | Responsibility |
|---|---|
| `load_data()` | Read the training CSVs and reject absent, missing or duplicate IDs. |
| `merge_data()` | Join on validated IDs; use an outer join by default to expose unmatched records. |
| `build_data_dictionary()` | Report column types, missing counts and unique non-missing values. |
| `check_data_quality()` | Report missing values, duplicate rows excluding IDs, and target counts including missing labels. |
| `inspect_columns()` | Report categorical cardinality and numeric summaries; exclude the recording date from categorical inspection. |
| `investigate_duplicates()` | Compare complete observations and feature matches, including groups with conflicting labels. |
| `check_suspicious_values()` | Count zero placeholders, suspicious coordinates, construction-year inconsistencies, malformed values and unexpected labels. |
| `inspect_categorical_variants()` | Identify candidate aliases differing only in case or whitespace without changing values. |
| `clean_data()` | Apply the documented cleaning rules while preserving the input by default. |
| `run_pipeline()` | Load, merge, audit, optionally inspect, clean and return the result. |

The default cleaning rules replace zero `population` and `construction_year`
values with missing values, parse `date_recorded` (invalid dates become `NaT`),
and drop `num_private` according to the current project decision. Other zeros,
including `gps_height`, are preserved. Pass `drop_columns=()` to `clean_data()`
to retain `num_private`, or supply `zero_to_missing` to change the placeholder
columns. Missing optional columns are ignored. No rows or labels are removed or
imputed, and related categorical features are retained for later investigation.

The notebook keeps `train_data` as the raw merged data and creates a separate
`cleaned_data` result. It displays merge coverage before removing the diagnostic
`_merge` column, audits duplicates and missing labels, and compares data types
and missing counts before and after cleaning. Investigate unmatched IDs before
modelling. The script and notebook return data in memory; neither saves a
processed dataset automatically.

The audit also investigates duplicate feature records with conflicting labels,
zero coordinates, frequent zero elevations, categorical placeholders and spelling
variants, and construction years after recording. Screening flags are reported
without adding automatic corrections to the default cleaner. The verified
counts, screening thresholds, and treatment or deferral decisions are in
[`reports/sprint1/data_quality_findings.md`](reports/sprint1/data_quality_findings.md).
The raw feature descriptions and target classes are in
[`data/raw/data_dictionary.md`](data/raw/data_dictionary.md).

From the project root, with the raw training CSVs under `data/raw/`:

```bash
uv run python -m team_wtm.cleaning
uv run jupyter lab notebooks/data_audit.ipynb
```

The expected filenames are `Training_set_values.csv` and
`Training_set_labels.csv`. To reproduce all notebook outputs from a fresh kernel:

```bash
uv run jupyter nbconvert --execute --to notebook --inplace --ExecutePreprocessor.timeout=300 notebooks/data_audit.ipynb
```

For a quieter programmatic inspection, import from `team_wtm.data.cleaning` and use
`run_pipeline(run_inspection=False)`. Notebook displays use `verbose=False` on
the audit functions to avoid duplicating their console output. The notebook can
run with either the project root or `notebooks/` as its working directory.

Run the regression checks with:

```bash
uv run pytest
uv run ruff check src/team_wtm/data/cleaning.py tests notebooks/data_audit.ipynb
```

---

# Environment Setup

The project uses **Python 3.12** and **uv** for Python environment and dependency management.

## Clone the Team Fork

```bash
git clone https://github.com/marblehub/data-circle.git
cd data-circle
```

For SSH:

```bash
git clone git@github.com:marblehub/data-circle.git
cd data-circle
```

Add the original ReDI repository as the upstream remote:

```bash
git remote add upstream https://github.com/ReDI-School/data-circle.git
```

Check the configuration:

```bash
git remote -v
```

Expected structure:

```text
origin    -> marblehub/data-circle
upstream  -> ReDI-School/data-circle
```

Enter the Team WTM project directory:

```bash
cd projects/water_pumps/team-WTM
```

---

## Install Dependencies

Install the project environment:

```bash
uv sync
```

Dependency versions are declared in `pyproject.toml` and locked in `uv.lock`.
To generate a requirements file for a tool that needs one, run

```bash
uv export --locked --all-groups --format requirements-txt --no-hashes --no-annotate -o /tmp/team-wtm-requirements.txt
```

Check the Python version:

```bash
uv run python --version
```

The project currently targets:

```text
Python 3.12
```

Run Python commands through the project environment using:

```bash
uv run python
```

Run Jupyter using:

```bash
uv run jupyter lab
```

### Run the model workflows

From the team-WTM directory:

```bash
uv run team-wtm --help
uv run team-wtm baseline
uv run team-wtm predict
uv run team-wtm predict --records pumps.csv --output predictions.csv
uv run team-wtm compare
uv run team-wtm compare quantity
uv run team-wtm compare location
uv run team-wtm scores
uv run team-wtm features ladder
uv run team-wtm features h6
uv run team-wtm features groups
uv run team-wtm features regions
uv run team-wtm features charts
uv run team-wtm export-cleaned
uv run team-wtm final-model
```

`predict` loads the saved pipeline. With no arguments it checks all supplied
test records against the submission template and saves predictions and a
totals report. With `--records`, the input CSV must include `id` and the
required pump columns. The output contains `id` and `status_group` in input
order. `--model`, `--output` and `--format` still work. The original
`python -m team_wtm.predict` and `python -m team_wtm.model_comparison`
commands use the same workflows.

For the approved model, report definitions, and a dashboard loading example,
see the [Sprint 2 results index](reports/sprint2/README.md). Reports are grouped
under `baseline/`, `comparisons/`, `feature_checks/` and `final/`.
The approved manifest stays at the report root. The model travels
with its manifest. Use `--model-report FILE` when supplying a manifest
at a different location.

For a notebook or dashboard, pass a DataFrame of pump records directly to
`predict_records(records, load_model())` from `team_wtm.modeling.predict`. It returns
the predictions in memory. For a batch file, `run_prediction(...)` saves the
output and returns its row count and any completion checks. A caller can
inspect `all_checks_passed` when those checks are requested.
`run_comparison("models")` from `team_wtm.evaluation.comparison` runs the experiment,
writes its reports, and returns the ranked table. To display past results,
read the saved comparison table.

Edit [configs/project.toml](configs/project.toml) to set input/output paths,
the split seed and fold count, the candidate list for `compare models`, and
the Logistic Regression and Random Forest settings. It also controls regional
folds, the minimum repair count for group reporting, EDA paths and minimum
cell counts, categorical frequency, the final model/column set and log level.
Each command reads the
file at startup. Paths are relative to `project_root`, which is resolved from
the TOML file. Raw filenames are relative to `raw_dir`. Command-line path
overrides are relative to your current directory.

For a separate experiment, copy the TOML file and set `TEAM_WTM_CONFIG` to
its path. For a wheel installation, deploy this file with the project data and
point `TEAM_WTM_CONFIG` to it. Set `project_root` to the intended project directory. Choose a fresh
`report_dir` and `split_plan` when changing training inputs or settings.
Run `uv run python -m team_wtm.baseline` to create the matching split plan
and baseline results, then run the comparison commands in the order above.
The quantity and location checks use the two Random Forest variants from the
preceding comparisons. The approved Sprint 2 model and its holdout result
belong to the original settings.


---

### Workflow history and logs

Each baseline, comparison, feature check, score report, prediction batch and
cleaned export creates a unique directory under `paths.workflow_runs_dir`,
which defaults to `artifacts/workflows/`.

```text
artifacts/workflows/<timestamp-and-run-id>/
├── run.json
├── config_snapshot.json
├── run.log
└── reports/
```

`run.json` records the workflow name, timestamps, status, installed library
versions, source-code hashes, input paths/hashes and output identities. Aggregate
reports are copied into the run directory. Prediction runs retain their
completion checks and output checksum in `run.json`. An earlier run remains
available after the next invocation replaces the current report tables.

`run.log` records process messages, aggregate results and exceptions. `logging.level` sets its minimum
severity. Reusable Python workflows are quiet by default; supply an
`on_progress` callback for a dashboard progress display. The CLI displays progress.

Successful final fits also create deployable model bundles under
`paths.runs_dir`. Their model run ID is linked from the workflow record.
Workflow records describe invocations, including failures; model bundles contain
the saved pipeline and its reviewed evidence.

Workflows publishing the shared report directory hold `.workflow.lock` there.
An overlapping publisher receives an error recorded in its own run directory.
Use separate report directories for independent experiments. After a forcibly
terminated process, confirm it has stopped before removing a leftover lock.
A forcibly terminated invocation can retain a `running` status in its record.

For Python callers, the reusable workflow functions are

- `evaluation.baseline.run_baseline_workflow()`, returning the baseline summary.
- `evaluation.comparison.run_comparison(experiment)`, returning the comparison table.
- `modeling.training.run_final_model()`, returning the model manifest and holdout scores.
- `analysis.feature_checks.run_feature_checks(experiment)`, returning tables or chart paths.
- `evaluation.per_condition.run_per_class_report()`, returning the per-condition table.
- `modeling.predict.run_prediction(...)`, returning prediction totals and requested checks.
- `data.export.export_cleaned_dataset(...)`, returning snapshot metadata.

`predict_records(records, model)` remains the in-memory prediction function for
an interactive dashboard. Use the workflow wrapper when a saved batch and a
persistent invocation record are needed.

For a temporary supplied-test completion check, specify both output destinations.

```bash
uv run team-wtm predict --output /tmp/pump-predictions.csv --check-report /tmp/pump-check.json
```

Changing final-model or preprocessing settings triggers the existing holdout
reuse checks. Historical Sprint 2 results used a category-frequency threshold of
0.01. A different setup needs its own configured report directory and evaluation.

### Standard project logging

Application entry points call `logging_config.configure_logging()`. Named
`team_wtm` module loggers then write timestamped messages with severity,
module name, workflow name and run ID.

- The rotating project log is configured by `paths.log_file`, normally
  `artifacts/logs/project.log`.
- Each workflow also captures its module messages in
  `artifacts/workflows/<run-id>/run.log`.
- CLI process logs use stderr. Result tables and export JSON use stdout.
- `logging.level` controls severity. `logging.max_bytes` and
  `logging.backup_count` control project-log rotation.

For a notebook or dashboard, configure logging at application startup.

```python
import logging
from team_wtm.logging_config import configure_logging

configure_logging(console=False)
logger = logging.getLogger("team_wtm.dashboard")
logger.info("Preparing dashboard inputs")
```

Use `INFO` for process milestones and totals, `WARNING` for issues requiring
review, `ERROR` for failed checks, and `DEBUG` for detailed aggregate
diagnostics. Inside an exception handler, `logger.exception(...)` records
the traceback. Workflow failures already record their exception.

Module log messages inside a workflow receive that workflow's run ID.
Simultaneous thread-based workflows use separate log routing. Cleaning
diagnostics record counts and summaries. Inspection functions return their cardinality and numeric summaries for display.

### Shared preparation for Python callers

Use the preparation module from notebooks, scripts or a dashboard.

```python
from team_wtm.data.preparation import load_training_data, prepare_model_inputs
from team_wtm.modeling.preprocessing import build_pipeline

training = load_training_data()
columns, target, record_ids = prepare_model_inputs(training, option="full")
```

`load_training_data()` reads the configured training CSVs, validates IDs and
requires every ID to occur in both files. It sorts the joined records by ID,
matching the training commands. Explicit CSV paths can be passed to load another
dataset. The lower-level `cleaning.merge_data()` supports outer joins for audits.

`prepare_model_inputs()` applies the cleaning and column-engineering rules,
selects a named column set, and returns the columns, target and IDs with matching
row indexes. Pass `require_target=False` for supplied test records.
`build_pipeline(fitting_columns, estimator)` creates an unfitted preprocessing
and model pipeline. Fit it on fitting records inside each development fold.
The imputation, scaling and category encoding are learned during that fit.

The training commands and prediction workflow use these preparation functions.
Existing `model_comparison.load_training`, `add_model_columns`,
`categories_as_text` and `build_pipeline` imports remain available. This also
supports loading saved pipelines that refer to the earlier module path.


### Running the tests

The test suite groups individual component checks under `tests/unit/` and
connected workflow checks under `tests/integration/`. Shared fixtures live
in `tests/conftest.py`. See the [test guide](tests/README.md).

```bash
uv run pytest -q
uv run pytest tests/unit -q
uv run pytest tests/integration -q
```

# Git and GitHub Workflow

Follow the team workflow for issue-based branches, commits, pull requests,
peer review, squash merges and project-board updates. The full instructions
are maintained in the [team workflow guide](workflow.md).

# Upstream Synchronisation

The original ReDI School repository is configured as:

```text
upstream
```

while the Team WTM fork is:

```text
origin
```

PM-1 will normally coordinate synchronisation with the ReDI upstream repository.

Example:

```bash
git switch main
git fetch upstream
git merge upstream/main
git push origin main
```

Other team members can then update normally using:

```bash
git switch main
git pull origin main
```

---

# Project Management

The project uses GitHub Issues, milestones, Pull Requests, and a simple project board.

## Milestones

Work is grouped into:

- **Sprint 1 — EDA**
- **Sprint 2 — Modelling**
- **Sprint 3 — Insights & Deployment**

## Suggested Issue Labels

```text
data
eda
geospatial
modeling
dashboard
documentation
bug
blocked
```

## Project Board

Suggested workflow:

```text
Backlog
   ↓
Ready
   ↓
In Progress
   ↓
Review
   ↓
Done
```

Each task (should normally) have:

- one primary owner;
- one sprint milestone;
- an appropriate label;
- clear acceptance criteria.

---

# Development Principles

Team WTM aims to:

- keep all analysis reproducible;
- protect the stability of `main`;
- make small and reviewable changes;
- use Issues to define work;
- use Pull Requests for integration;
- review one another's code and analysis;
- document important analytical decisions;
- avoid committing raw datasets or secrets;
- separate exploratory notebooks from reusable Python code;
- distinguish correlation from causation;
- evaluate models using more than accuracy alone;
- focus on actionable and defensible insights;
- keep the project understandable to someone outside the team.

---

# Project Direction

The project is framed around:

> **Using data and machine learning to understand Tanzanian water-pump functionality and explore how predictive and geographical information may support maintenance prioritisation.**

The intended progression is:

```text
Understand the data
        ↓
Identify functionality patterns
        ↓
Build predictive models
        ↓
Interpret predictions
        ↓
Identify maintenance-relevant insights
```

---

# Limitations

Model results will be interpreted carefully.

A feature being predictive does not necessarily mean it causes pump failure.

For example, if installer information is associated with pump status, this alone does not establish that an installer caused the observed failures. Differences may also reflect geography, pump age, technology, environmental conditions, or other unobserved factors.

The project therefore distinguishes between:

- prediction;
- statistical association;
- causal explanation.

---

# Local cleaned training snapshot

Generate a cleaned working copy and provenance metadata with:

```bash
uv run python -m team_wtm.export_cleaned
```

The local files are `data/processed/training_cleaned.parquet` and
`data/processed/training_cleaned.metadata.json`. Both are ignored by Git.
Use `--overwrite` to regenerate an existing snapshot.

The export retains all records, IDs and labels, reuses the shared cleaner,
and adds pump age and quality flags. See the
[export documentation](reports/cleaned_data_export.md) and
[processed data dictionary](data/processed/processed_data_dictionary.md).
Learned preprocessing remains part of the modelling pipeline.

# Additional Sprint 1 Analysis

The [additional EDA report](reports/sprint1/additional_eda.md) documents numeric
feature distributions and correlations, missingness by class and region, and
age comparisons within regions and extraction classes.

The [executed notebook](notebooks/04_additional_numeric_missingness_age_eda.ipynb)
uses the reusable [analysis module](src/team_wtm/additional_eda.py). From this
project directory, regenerate the aggregate figures and summaries with:

```bash
uv run python -m team_wtm.additional_eda
```

Original CSV files remain local. The aggregate JSON is saved to
`reports/sprint1/additional_eda/summary.json`; the seven PNG figures are saved
under `reports/figures/additional_eda/`. Use `--output-dir` to choose the summary
directory and `--figures-dir` to choose the figure directory independently.

---

# License

Project code is released under the [MIT License](LICENSE).

The underlying Tanzanian water-point dataset remains subject to the license and terms of its original providers.

---

# Acknowledgements

The project is based on the DrivenData **Pump it Up: Data Mining the Water Table** challenge.

Data originate from **Taarifa and the Tanzanian Ministry of Water**.

This project is being developed as part of the **ReDI School Data Circle 2026**.

Original ReDI School repository:

https://github.com/ReDI-School/data-circle
