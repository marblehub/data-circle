"""Unit tests for the Streamlit-free prediction page helpers (synthetic data only)."""

from io import BytesIO
from pathlib import Path

import pandas as pd
import pytest

import team_wtm.dashboard_prediction as dp


def test_module_does_not_import_streamlit_or_fit():
    source = Path(dp.__file__).read_text(encoding="utf-8")
    assert "streamlit" not in source
    assert ".fit(" not in source
    assert "training_values" not in source
    assert "training_labels" not in source


# --- read_uploaded_records -------------------------------------------------


@pytest.mark.parametrize("wrap", [lambda b: b, BytesIO])
def test_reads_good_csv_from_bytes_or_file(wrap):
    data = b"id,quantity\n3,enough\n1,dry\n2,enough\n"
    records = dp.read_uploaded_records(wrap(data))
    assert list(records.columns) == ["id", "quantity"]
    assert records["id"].tolist() == [3, 1, 2]


@pytest.mark.parametrize(
    "data, message",
    [
        (b"", "empty"),
        (b"   \n", "empty"),
        (b"id,quantity\n", "no records"),
        (b'id,quantity\n1,"unclosed\n', "not a readable CSV"),
        (b"id\n\xff\xfe\xfa\n", "not a readable CSV"),
    ],
)
def test_bad_uploads_raise_clear_value_error(data, message):
    with pytest.raises(ValueError, match=message):
        dp.read_uploaded_records(data)


def test_non_bytes_upload_is_rejected_with_friendly_message():
    with pytest.raises(TypeError, match="could not be read") as caught:
        dp.read_uploaded_records("id\n1\n")
    assert "Invalid upload" in dp.friendly_error(caught.value)


# --- predictions_to_csv_bytes ---------------------------------------------


def test_download_bytes_keep_columns_order_and_no_index():
    predictions = pd.DataFrame(
        {"id": [30, 10, 20], "status_group": ["functional", "non functional", "x"]},
        index=[7, 8, 9],
    )
    content = dp.predictions_to_csv_bytes(predictions)
    lines = content.decode("utf-8").splitlines()
    assert lines[0] == "id,status_group"
    assert [line.split(",")[0] for line in lines[1:]] == ["30", "10", "20"]
    back = pd.read_csv(BytesIO(content))
    assert list(back.columns) == ["id", "status_group"]
    assert back["id"].tolist() == [30, 10, 20]


@pytest.mark.parametrize(
    "columns", [["status_group", "id"], ["id"], ["id", "status_group", "extra"]]
)
def test_download_bytes_reject_other_columns(columns):
    frame = pd.DataFrame({name: [1] for name in columns})
    with pytest.raises(ValueError, match="exactly the columns"):
        dp.predictions_to_csv_bytes(frame)


# --- describe_model_identity ----------------------------------------------


def test_identity_with_manifest():
    manifest = {
        "run_id": "abc123",
        "model_sha256": "0123456789abcdef" * 4,
        "settings": {"model": "random_forest_balanced"},
    }
    identity = dp.describe_model_identity(manifest)
    assert identity == {
        "verified": True,
        "run_id": "abc123",
        "model": "random_forest_balanced",
        "checksum": "0123456789ab",
    }


def test_identity_without_manifest():
    identity = dp.describe_model_identity(None)
    assert identity["verified"] is False
    assert "not verified" in identity["description"]


# --- resolve_model_paths ---------------------------------------------------


def test_default_paths_use_settings():
    model, manifest = dp.resolve_model_paths({})
    assert model == dp.DEFAULT_MODEL_PATH
    assert manifest == dp.DEFAULT_MANIFEST_PATH


def test_env_override_with_and_without_manifest(tmp_path):
    model_file = tmp_path / "dev.joblib"
    env = {dp.MODEL_ENV: str(model_file)}
    assert dp.resolve_model_paths(env) == (model_file, None)

    sidecar = tmp_path / "dev.json"
    sidecar.write_text("{}", encoding="utf-8")
    assert dp.resolve_model_paths(env) == (model_file, sidecar)

    other = tmp_path / "other.json"
    env[dp.MANIFEST_ENV] = str(other)
    assert dp.resolve_model_paths(env) == (model_file, other)


# --- friendly_error --------------------------------------------------------


@pytest.mark.parametrize(
    "error, expected",
    [
        (ValueError("The uploaded CSV file is empty."), "Invalid upload"),
        (KeyError("quantity"), "missing columns"),
        (ValueError("Missing quality-feature columns: ['x']"), "missing columns"),
        (
            ValueError("Feature columns do not match the model. Missing: ['a']."),
            "missing columns",
        ),
        (
            FileNotFoundError("Model file not found: models/x.joblib."),
            "model file was not found",
        ),
        (FileNotFoundError("No such file: final_model.json"), "manifest file"),
        (
            ValueError("Model checksum missing or different in final_model.json."),
            "do not match",
        ),
        (ValueError("Manifest columns differ from the pipeline."), "do not match"),
        (ValueError("Records must not contain the target column"), "status_group"),
        (ValueError("Records must contain an 'id' column."), "'id' column"),
        (ValueError("Records contain duplicate ids."), "unique"),
        (RuntimeError("boom"), "could not be processed"),
    ],
)
def test_friendly_error_messages(error, expected):
    message = dp.friendly_error(error)
    assert expected in message
    assert "Traceback" not in message
