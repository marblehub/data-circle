# Prediction workflow (Issue #17)

Code: `src/team_wtm/modeling/predict.py` · Tests: `tests/unit/test_predict.py` and `tests/integration/test_prediction_workflow.py` ·
Check report: `reports/sprint2/final/prediction_check.json`

This workflow predicts the pump status of new records using the saved
final model. It **only predicts**. It never fits or retrains the model, and it
never reads or scores the labelled holdout. It does not use Streamlit, so the
command line, notebooks and the app can all call the same functions.

## What it uses

| Item | Value | Where it comes from |
|---|---|---|
| Model file | `models/final_pipeline.joblib` (~104 MB, git-ignored) | `final_model.MODEL_PATH` |
| Model | `random_forest_balanced` | `../final_model.json → settings.model` |
| Features | `full` (22 columns) | `../final_model.json → settings.features` |
| Cleaning + feature columns | `clean_data` → `add_feature_columns` | `model_comparison.add_model_columns` |
| Feature selection | `select_features(..., "full")` | `features.py` |
| Column order | `model.feature_names_in_` | saved pipeline |

Prediction calls the same shared functions as training,
so the records are prepared exactly the same way. For deployment, supply the trusted binary whose checksum matches the manifest.
Running `python -m team_wtm.final_model` fits and publishes a new run.

## Steps

1. **Load the model** (`load_model`). Verifies the approved binary checksum, estimator parameters and ordered columns against its manifest. Warns if pandas, numpy, scikit-learn or
   joblib differ from the versions saved in `final_model.json`.

2. **Check the records** (`validate_upload_records`). The uploaded file must contain the following 20 columns:

   - `id`
   - `population`
   - `construction_year`
   - `date_recorded`
   - `longitude`
   - `latitude`
   - `gps_height`
   - `extraction_type_class`
   - `waterpoint_type_group`
   - `source_type`
   - `management_group`
   - `payment_type`
   - `scheme_management`
   - `permit`
   - `public_meeting`
   - `water_quality`
   - `quantity`
   - `quantity_group`
   - `region`
   - `basin`

   The validator refuses records that:
   - are not a pandas DataFrame,
   - are empty,
   - contain the target column `status_group`,
   - are missing the required `id` column,
   - contain missing or duplicate record IDs,
   - are missing any required upload column,
   - contain non-numeric values in `population`, `construction_year`, `longitude`, `latitude` or `gps_height`.

   **Missing columns and missing values are treated differently.** All required columns must be present, but missing cell values in other fields are permitted. These values are handled by the shared data-preparation and modelling pipeline where supported. Records are not removed during preparation.

   Numeric values supplied as text are accepted if they can be converted to numbers. Invalid date strings are allowed through validation and are coerced to missing dates during shared data preparation.

3. **Build the features** (`prepare_features`). Cleans the records, adds the
   feature columns, selects the 22 `full` columns and puts them in the order
   the model was trained with. Custom pipelines can use another registered feature option, and
   `check_feature_columns` refuses missing, extra or wrongly ordered columns.
4. **Predict** (`predict_records`). Calls `model.predict` only. Returns one
   row per record with columns `id, status_group`, in the original record
   order (`validate_predictions` checks this).
5. **Save** (`save_predictions`) as CSV or JSON.

Allowed labels: `functional`, `functional needs repair`, `non functional`.

## Usage

Run from the `team-WTM` folder (Windows path to Python shown; on macOS/Linux
use `.venv/bin/python` or `uv run python`).

```powershell
# Completion check on the DrivenData test records (default run)
.venv\Scripts\python.exe -m team_wtm.predict

# Your own records (CSV without status_group)
.venv\Scripts\python.exe -m team_wtm.predict --records path\to\records.csv --output path\to\predictions.csv

# JSON output and a different model file
.venv\Scripts\python.exe -m team_wtm.predict --records records.csv --model models\final_pipeline.joblib --format json --output predictions.json
```

| Option | Default | Meaning |
|---|---|---|
| `--records` | test records in `data/raw` | CSV of records without `status_group`. Without it, the completion check runs. |
| `--model` | `models/final_pipeline.joblib` | Saved model file. |
| `--model-report` | Approved manifest or matching custom `.json` sidecar | A manifest supplied explicitly must match the model. A trusted standalone custom pipeline without a manifest is identified by its estimator type and checksum, with a null run ID. |
| `--output` | `data/processed/test_predictions.csv` | Where predictions are written. |
| `--format` | `csv` | `csv` or `json` (a list of `{id, status_group}`). |

From Python (for example a notebook or the app):

```python
import pandas as pd
from team_wtm.modeling.predict import load_model, predict_records

model = load_model()                      # models/final_pipeline.joblib
records = pd.read_csv("data/raw/Test_set_values.csv")
predictions = predict_records(records, model)   # columns: id, status_group
```

## Dashboard upload guidance (Issue #26)

Dashboard uploads must follow the required schema described in the
validation steps above. The example file
`data/sample/dashboard_upload_example.csv` contains three fictional records
and can be used to check the expected CSV format. It was successfully
processed by `predict_records()` using the saved model, producing one
prediction per record with the original IDs preserved.

The `quantity` field is required by the current full-feature model and must
be included in uploaded records. It represents the recorded waterpoint
quantity condition (for example, `enough` or `dry`). This information must
be available at prediction time and should reflect the observation being
used for prediction. The `quantity_group` field is also required.

The validator requires the columns to be present, but does not require every
cell to contain a value. Missing values are passed to the shared
preparation and modelling pipeline where supported. If the quantity
information is not available, the current upload schema still requires
both `quantity` and `quantity_group` columns; their values may be missing
where permitted by the pipeline.

The sample CSV is illustrative only and does not contain real waterpoint
records or verified operational conditions.

## Completion check (default run)

Without `--records`, the command looks for the test records in `data/raw`
(first found of `test_features.csv.csv`, `Test_set_values.csv`,
`test_features.csv`; the file is not renamed) and checks against
`data/raw/Submission_format.csv`:

- same number of rows,
- same ids in the same order,
- columns exactly `id, status_group`,
- only allowed labels,
- no missing values,
- identical predictions after loading the model file a second time.

Predictions are written to `data/processed/test_predictions.csv`
(git-ignored, local only). A totals-only report (counts and PASS/FAIL, no
individual records) is written to `reports/sprint2/final/prediction_check.json`.
Custom-model completion checks use a separate totals file next to the predictions (the output filename plus `.check.json`). The command exits with an error if any check fails. See the [dashboard results index](../README.md) for run IDs and report verification.

Result of the last run:

| Check | Result |
|---|---|
| Records | 14,850 rows, 40 columns |
| Predictions | 14,850 rows |
| Rows, ids and order match SubmissionFormat | PASS |
| Columns exactly `id, status_group` | PASS |
| Labels valid, no missing values | PASS |
| Same predictions after reload | PASS |
| Version warnings | none |

Predicted label counts: functional 7,848 · functional needs repair 1,377 ·
non functional 5,625.

These are predictions only. The test records have no labels, so this run
gives no score; the model's score is in `holdout_result.json`.

## Automated checks

Run the focused linting and test checks from the `team-WTM` project
directory:

```powershell
uv run ruff check src/team_wtm/data/input_validation.py src/team_wtm/modeling/predict.py tests/unit/test_input_validation.py tests/unit/test_predict.py tests/integration/test_prediction_workflow.py

uv run ruff format --check src/team_wtm/data/input_validation.py src/team_wtm/modeling/predict.py tests/unit/test_input_validation.py tests/unit/test_predict.py tests/integration/test_prediction_workflow.py

uv run pytest tests/unit/test_input_validation.py tests/unit/test_predict.py tests/integration/test_prediction_workflow.py
```

The validation, unit and integration tests use fictional records only.
They check upload schema requirements, missing and duplicate IDs,
missing columns, unsuitable numeric values, permitted missing values,
invalid dates, prediction order and labels, model reload consistency,
CLI outputs, completion checks, and that prediction does not fit the model
or import Streamlit.
