"""Streamlit page: predict pump condition for uploaded survey records.

Run from the team-WTM folder:
    uv run streamlit run app/prediction_page.py

The page only loads the saved model and calls predict. It never fits or
retrains a model, never reads the labelled training CSVs or the holdout,
and writes no files.
"""

import warnings
from pathlib import Path

import streamlit as st

from team_wtm.artifacts import read_json, sha256_file
from team_wtm.dashboard_prediction import (
    TARGET_COLUMN,
    describe_model_identity,
    friendly_error,
    predictions_to_csv_bytes,
    read_uploaded_records,
    resolve_model_paths,
)
from team_wtm.modeling.predict import load_model, predict_records

PREVIEW_ROWS = 20


@st.cache_resource(show_spinner="Loading the model...")
def load_cached_model(model_path, manifest_path, model_sha256):
    """Load the model once per (path, manifest, checksum).

    model_sha256 is part of the cache key, so a changed model file is
    reloaded. load_model verifies the checksum against the manifest.
    """
    report_path = Path(manifest_path) if manifest_path else None
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        model = load_model(Path(model_path), report_path=report_path)
    manifest = read_json(report_path) if report_path is not None else None
    return model, manifest, [str(item.message) for item in caught]


def get_model():
    model_path, manifest_path = resolve_model_paths()
    if not model_path.is_file():
        raise FileNotFoundError(f"Model file not found: {model_path}")
    return load_cached_model(
        str(model_path),
        str(manifest_path) if manifest_path is not None else None,
        sha256_file(model_path),
    )


def show_identity(manifest):
    identity = describe_model_identity(manifest)
    if not identity["verified"]:
        st.warning("Development model: identity not verified.")
        return
    st.caption(
        f"Model: **{identity['model']}** · run id `{identity['run_id']}` "
        f"· checksum `{identity['checksum']}`"
    )


def show_predictions():
    try:
        model, manifest, version_warnings = get_model()
    except Exception as error:  # noqa: BLE001 - every failure is shown plainly
        st.error(friendly_error(error))
        return

    show_identity(manifest)
    for message in version_warnings:
        st.info(message)

    uploaded = st.file_uploader("Upload survey records (CSV)", type=["csv"])
    if uploaded is not None:
        try:
            records = read_uploaded_records(uploaded.getvalue())
            predictions = predict_records(records, model)
            csv_bytes = predictions_to_csv_bytes(predictions)
        except Exception as error:  # noqa: BLE001 - every failure is shown plainly
            st.error(friendly_error(error))
        else:
            st.subheader(f"Predictions for {len(predictions)} records")
            st.write(f"First {min(PREVIEW_ROWS, len(predictions))} rows:")
            st.dataframe(predictions.head(PREVIEW_ROWS), hide_index=True)
            st.write("Count per class:")
            counts = predictions[TARGET_COLUMN].value_counts().rename("records")
            st.dataframe(counts)
            st.download_button(
                "Download predictions (CSV)",
                data=csv_bytes,
                file_name="predictions.csv",
                mime="text/csv",
            )


def main():
    st.set_page_config(page_title="Pump condition prediction")
    st.title("Pump condition prediction")
    st.write(
        "Classifies the pump condition recorded in a survey. "
        "It does not forecast failures."
    )
    show_predictions()
    st.divider()
    st.caption(
        "In regions not seen in training, repair detection is weak "
        "(about 4% recall). Water quantity must be known before use."
    )


main()
