"""Overview counts: aggregates only, and refused when a table is edited."""

import pandas as pd
import pytest

from team_wtm.analysis import overview, results


def training():
    return pd.DataFrame(
        {
            "region": ["A", "A", "B", "B"],
            "status_group": [
                "functional",
                "non functional",
                "functional needs repair",
                "functional",
            ],
            "latitude": [-3.0, -3.2, -6.0, 0.0],
            "longitude": [36.0, 36.4, 35.0, 0.0],
            "coordinate_placeholder": [False, False, False, True],
            "quantity_group": ["enough", "dry", "enough", "enough"],
            "extraction_type_class": ["gravity"] * 4,
            "management_group": ["user-group"] * 4,
            "pump_age": [5.0, 25.0, None, 40.0],
            "pump_age_missing": [False, False, True, False],
        }
    )


def test_region_counts_and_centre_skip_placeholder_coordinates():
    table = overview.region_table(training()).set_index("region")
    assert table.loc["A", "pumps"] == 2
    assert table.loc["B", "functional needs repair"] == 1
    assert table.loc["B", "latitude"] == -6.0  # the 0,0 placeholder is ignored


def test_age_bands_include_unknown():
    bands = overview.age_band(training()).tolist()
    assert bands == ["0–5 years", "21–30 years", "unknown", "31+ years"]


def test_written_tables_are_read_back_and_edits_are_refused(tmp_path):
    overview.make_overview(training(), folder=tmp_path)
    regions, groups, summary = results.read_overview(tmp_path)
    assert summary["records"] == 4
    assert "id" not in regions.columns and "id" not in groups.columns
    path = tmp_path / "pm3_overview_regions.csv"
    path.write_text(path.read_text(encoding="utf-8").replace("A,", "C,"), "utf-8")
    with pytest.raises(ValueError, match="checksum mismatch"):
        results.read_overview(tmp_path)
