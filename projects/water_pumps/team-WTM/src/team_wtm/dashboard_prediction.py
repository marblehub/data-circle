"""Small helpers for the prediction page, kept free of Streamlit.

Nothing here fits a model, reads the labelled training CSVs or the holdout,
or writes files. The page in app/prediction_page.py uses these functions.
"""

import os
from io import BytesIO
from pathlib import Path

import pandas as pd

from team_wtm.config import SETTINGS

ID_COLUMN = "id"
TARGET_COLUMN = "status_group"
OUTPUT_COLUMNS = [ID_COLUMN, TARGET_COLUMN]

MODEL_ENV = "WTM_APP_MODEL_FILE"
MANIFEST_ENV = "WTM_APP_MANIFEST_FILE"
DEFAULT_MODEL_PATH = SETTINGS.model_file
DEFAULT_MANIFEST_PATH = SETTINGS.report_dir / "final_model.json"

CHECKSUM_LENGTH = 12


def read_uploaded_records(data):
    """Read an uploaded CSV (bytes or a file-like object) into a DataFrame."""
    if hasattr(data, "read"):
        data = data.read()
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError("The upload could not be read as a CSV file.")
    if not data.strip():
        raise ValueError("The uploaded CSV file is empty.")
    try:
        records = pd.read_csv(BytesIO(data))
    except pd.errors.EmptyDataError as error:
        raise ValueError("The uploaded CSV file is empty.") from error
    except (pd.errors.ParserError, UnicodeDecodeError) as error:
        raise ValueError("The uploaded file is not a readable CSV file.") from error
    if records.empty:
        raise ValueError("The uploaded CSV file has a header but no records.")
    return records


def predictions_to_csv_bytes(predictions):
    """Return the predictions as CSV bytes: id and status_group, no index."""
    if list(predictions.columns) != OUTPUT_COLUMNS:
        raise ValueError(f"Predictions must have exactly the columns {OUTPUT_COLUMNS}.")
    return predictions.to_csv(index=False).encode("utf-8")


def describe_model_identity(manifest):
    """Summarize which model is in use, or say that it is not verified."""
    if manifest is None:
        return {
            "verified": False,
            "description": "No manifest: identity not verified.",
        }
    settings = manifest.get("settings") or {}
    checksum = manifest.get("model_sha256") or ""
    return {
        "verified": True,
        "run_id": manifest.get("run_id") or "unknown",
        "model": settings.get("model") or "unknown",
        "checksum": checksum[:CHECKSUM_LENGTH] or "unknown",
    }


def resolve_model_paths(environ=None):
    """Return (model_path, manifest_path or None), honouring the dev overrides.

    Without overrides the approved model and its manifest are used. A model
    override without a manifest override uses a <model>.json sidecar when one
    exists, otherwise no manifest (identity not verified).
    """
    environ = os.environ if environ is None else environ
    model_value = environ.get(MODEL_ENV, "").strip()
    manifest_value = environ.get(MANIFEST_ENV, "").strip()
    model_path = Path(model_value) if model_value else DEFAULT_MODEL_PATH
    if manifest_value:
        return model_path, Path(manifest_value)
    if model_path.resolve() == DEFAULT_MODEL_PATH.resolve():
        return model_path, DEFAULT_MANIFEST_PATH
    sidecar = model_path.with_suffix(".json")
    return model_path, (sidecar if sidecar.is_file() else None)


def friendly_error(error):
    """Turn an exception into a short plain-English message for the page."""
    text = str(error)
    lowered = text.lower()
    if isinstance(error, FileNotFoundError):
        if "model file" in lowered:
            return "The model file was not found. Ask the team for the approved model."
        return "The model manifest file was not found, so the model was not used."
    if isinstance(error, KeyError) or ("missing" in lowered and "column" in lowered):
        return (
            "The uploaded file is missing columns the model needs. "
            "Upload records with the same columns as the survey data."
        )
    if "feature columns" in lowered:
        return "The uploaded columns do not match what the model expects."
    if "checksum" in lowered or "manifest" in lowered:
        return (
            "The model file and its manifest do not match. "
            "The model was not used; ask the team for the approved pair."
        )
    if isinstance(error, TypeError) and "fitted pipeline" in lowered:
        return "The model file does not contain a usable model."
    if "csv" in lowered:
        return f"Invalid upload: {text}"
    if "target column" in lowered:
        return (
            "The upload must not contain a 'status_group' column. "
            "Remove it and upload again."
        )
    if "'id' column" in lowered:
        return "The upload must contain an 'id' column."
    if "missing ids" in lowered or "duplicate ids" in lowered:
        return "Every record needs a unique, non-empty id."
    if "empty" in lowered:
        return "The upload contains no records to predict."
    return "The records could not be processed. Check the file and try again."
