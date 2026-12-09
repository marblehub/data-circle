"""Dataset overview for the dashboard: counts per region and per group (Issue #27).

Reads the cleaned training snapshot and writes only aggregate counts, never
individual records:

- pm3_overview_regions.csv: pumps per region and condition, plus the region's
  centre point on the map (median of usable coordinates)
- pm3_overview_groups.csv: pumps per condition for a few descriptive columns
  (water quantity, extraction type, pump age band, management group)
- pm3_overview_summary.json: source file, row count and table checksums

These are descriptive counts of the recorded data, not model results. They
include all 59,400 labelled pumps (development and holdout together).

Run from the team-WTM folder:
    uv run python -m team_wtm.analysis.overview
"""

import hashlib
import json

import pandas as pd

from team_wtm.artifacts import report_ref
from team_wtm.config import SETTINGS

OUTPUT_DIR = SETTINGS.report_dir.parent / "sprint3"
CONDITIONS = ["functional", "functional needs repair", "non functional"]
GROUP_COLUMNS = {
    "quantity_group": "Water quantity",
    "extraction_type_class": "Extraction type",
    "age_band": "Pump age",
    "management_group": "Management group",
}
# Same bands as the Sprint 1 findings (age at recording, in whole years).
AGE_BANDS = [
    (0, 6, "0–5 years"),
    (6, 11, "6–10 years"),
    (11, 21, "11–20 years"),
    (21, 31, "21–30 years"),
    (31, 200, "31+ years"),
]


def age_band(training):
    """Pump age in bands; 'unknown' where construction year is missing or invalid."""
    bands = pd.Series("unknown", index=training.index, dtype="object")
    known = ~training["pump_age_missing"].astype(bool)
    if "pump_age_invalid" in training:
        known &= ~training["pump_age_invalid"].astype(bool)
    for low, high, label in AGE_BANDS:
        bands[known & training["pump_age"].ge(low) & training["pump_age"].lt(high)] = (
            label
        )
    return bands


def _counts(training, column):
    """Pumps per value of one column and per condition (wide table)."""
    table = pd.crosstab(training[column], training["status_group"])
    table = table.reindex(columns=CONDITIONS, fill_value=0)
    table.insert(0, "pumps", table.sum(axis=1))
    return table


def region_table(training):
    """Pumps per region and condition, with the region's centre on the map."""
    table = _counts(training, "region")
    usable = training
    for flag in ("coordinate_placeholder", "coordinate_screen_failed"):
        if flag in usable:
            usable = usable[~usable[flag].astype(bool)]
    centre = usable.groupby("region")[["latitude", "longitude"]].median()
    table = table.join(centre)
    return table.reset_index().sort_values("region", ignore_index=True)


def group_table(training):
    """Pumps per condition for the descriptive columns, in one long table."""
    data = training.assign(age_band=age_band(training))
    parts = []
    for column, label in GROUP_COLUMNS.items():
        part = _counts(data, column).reset_index().rename(columns={column: "value"})
        part.insert(0, "variable", label)
        parts.append(part)
    return pd.concat(parts, ignore_index=True)


def make_overview(training, folder=OUTPUT_DIR, source=None):
    """Write the overview tables and their summary; return the written paths."""
    folder.mkdir(parents=True, exist_ok=True)
    regions_path = folder / "pm3_overview_regions.csv"
    groups_path = folder / "pm3_overview_groups.csv"
    region_table(training).to_csv(regions_path, index=False)
    group_table(training).to_csv(groups_path, index=False)
    counts = training["status_group"].value_counts().reindex(CONDITIONS, fill_value=0)
    summary = {
        "scope": "Descriptive counts of the labelled records (not model results).",
        "source": source,
        "records": len(training),
        "conditions": {k: int(v) for k, v in counts.items()},
        "regions": report_ref(regions_path, relative_to=folder),
        "groups": report_ref(groups_path, relative_to=folder),
    }
    summary_path = folder / "pm3_overview_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return [regions_path, groups_path, summary_path]


def main():
    path = SETTINGS.cleaned_snapshot
    training = pd.read_parquet(path)
    source = {
        "file": path.name,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }
    for written in make_overview(training, source=source):
        print(written)


if __name__ == "__main__":
    main()
