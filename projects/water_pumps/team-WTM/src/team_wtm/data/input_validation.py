import pandas as pd

ID_COLUMN = "id"
TARGET_COLUMN = "status_group"

REQUIRED_PREPARATION_COLUMNS = {
    "population",
    "construction_year",
    "date_recorded",
    "longitude",
    "latitude",
    "gps_height",
}

REQUIRED_FEATURE_COLUMNS = {
    "extraction_type_class",
    "waterpoint_type_group",
    "source_type",
    "management_group",
    "payment_type",
    "scheme_management",
    "permit",
    "public_meeting",
    "water_quality",
    "quantity",
    "quantity_group",
    "region",
    "basin",
}

REQUIRED_UPLOAD_COLUMNS = REQUIRED_PREPARATION_COLUMNS | REQUIRED_FEATURE_COLUMNS

NUMERIC_COLUMNS = {
    "population",
    "construction_year",
    "longitude",
    "latitude",
    "gps_height",
}


def validate_upload_records(records):
    """Validate uploaded records before they enter the prediction workflow."""

    if not isinstance(records, pd.DataFrame):
        raise TypeError(
            f"Uploaded records must be a pandas DataFrame, "
            f"not {type(records).__name__}."
        )

    if records.empty:
        raise ValueError("The uploaded file is empty; there are no records to predict.")

    if TARGET_COLUMN in records.columns:
        raise ValueError(
            f"The uploaded file must not contain the target column '{TARGET_COLUMN}'."
        )

    if ID_COLUMN not in records.columns:
        raise ValueError(
            f"The uploaded file is missing the required '{ID_COLUMN}' column."
        )

    if records[ID_COLUMN].isna().any():
        raise ValueError("The uploaded file contains missing ids (missing record IDs).")

    if records[ID_COLUMN].duplicated().any():
        raise ValueError(
            "The uploaded file contains duplicate ids (duplicate record IDs)."
        )

    missing_columns = REQUIRED_UPLOAD_COLUMNS - set(records.columns)

    if missing_columns:
        raise ValueError(
            f"The uploaded file is missing required columns: {sorted(missing_columns)}."
        )

    # Validate numeric columns
    for column in NUMERIC_COLUMNS:
        values = records[column]
        converted = pd.to_numeric(values, errors="coerce")

        invalid_values = values.notna() & converted.isna()

        if invalid_values.any():
            raise ValueError(
                f"The uploaded file contains non-numeric values "
                f"in the '{column}' column."
            )
