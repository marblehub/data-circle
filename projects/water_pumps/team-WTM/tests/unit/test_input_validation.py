import pandas as pd
import pytest

from team_wtm.data.input_validation import validate_upload_records


@pytest.fixture
def valid_upload():
    return pd.DataFrame(
        {
            "id": [1001, 1002, 1003],
            "population": [120, 0, 250],
            "construction_year": [2000, 1995, 2010],
            "date_recorded": [
                "2020-01-01",
                "2020-02-01",
                "2020-03-01",
            ],
            "longitude": [35.5, 36.0, 34.8],
            "latitude": [-6.2, -7.0, -5.5],
            "gps_height": [1200, 1100, 1300],
            "extraction_type_class": ["gravity", "handpump", "gravity"],
            "waterpoint_type_group": [
                "communal standpipe",
                "hand pump",
                "communal standpipe",
            ],
            "source_type": ["spring", "borehole", "spring"],
            "management_group": ["user-group", "user-group", "user-group"],
            "payment_type": ["never pay", "monthly", "never pay"],
            "scheme_management": ["VWC", "VWC", "Other"],
            "permit": [True, False, True],
            "public_meeting": [True, True, False],
            "water_quality": ["soft", "soft", "salty"],
            "quantity": ["enough", "dry", "enough"],
            "quantity_group": ["enough", "dry", "enough"],
            "region": ["Iringa", "Mara", "Dodoma"],
            "basin": ["Rufiji", "Lake Victoria", "Wami"],
        }
    )


def test_valid_upload_is_accepted(valid_upload):
    validate_upload_records(valid_upload)


def test_non_dataframe_is_rejected():
    with pytest.raises(TypeError, match="pandas DataFrame"):
        validate_upload_records([{"id": 1001}])


def test_empty_upload_is_rejected(valid_upload):
    with pytest.raises(ValueError, match="empty"):
        validate_upload_records(valid_upload.iloc[0:0])


def test_missing_id_column_is_rejected(valid_upload):
    records = valid_upload.drop(columns=["id"])

    with pytest.raises(ValueError, match="id"):
        validate_upload_records(records)


def test_missing_ids_are_rejected(valid_upload):
    valid_upload.loc[0, "id"] = None

    with pytest.raises(ValueError, match="missing record IDs"):
        validate_upload_records(valid_upload)


def test_duplicate_ids_are_rejected(valid_upload):
    valid_upload.loc[1, "id"] = valid_upload.loc[0, "id"]

    with pytest.raises(ValueError, match="duplicate record IDs"):
        validate_upload_records(valid_upload)


def test_target_column_is_rejected(valid_upload):
    valid_upload["status_group"] = ["functional", "non functional", "functional"]

    with pytest.raises(ValueError, match="target column"):
        validate_upload_records(valid_upload)


def test_missing_preparation_columns_are_rejected(valid_upload):
    records = valid_upload.drop(columns=["latitude", "population"])

    with pytest.raises(ValueError, match="latitude"):
        validate_upload_records(records)


def test_missing_values_within_required_columns_are_allowed(valid_upload):
    valid_upload.loc[0, "population"] = None
    valid_upload.loc[1, "construction_year"] = None

    validate_upload_records(valid_upload)


def test_non_numeric_population_is_rejected(valid_upload):
    valid_upload["population"] = valid_upload["population"].astype(object)
    valid_upload.loc[0, "population"] = "many"

    with pytest.raises(ValueError, match="population"):
        validate_upload_records(valid_upload)


def test_non_numeric_coordinates_are_rejected(valid_upload):
    valid_upload["longitude"] = valid_upload["longitude"].astype(object)
    valid_upload.loc[0, "longitude"] = "unknown"

    with pytest.raises(ValueError, match="longitude"):
        validate_upload_records(valid_upload)


def test_invalid_dates_are_allowed_and_coerced(valid_upload):
    valid_upload.loc[0, "date_recorded"] = "not-a-date"

    validate_upload_records(valid_upload)
