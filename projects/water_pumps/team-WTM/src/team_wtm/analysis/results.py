"""Verified result tables for the dashboard results pages (Issue #27, PM-3).

Every table is read through the selected model's manifest with
``artifacts.verified_report``, so a page can only show results whose
checksums match the approved run. Nothing here fits a model, reads the
training CSVs or touches the labelled holdout records; the functions only
reshape saved aggregate reports for display.
"""

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

import pandas as pd

from team_wtm.artifacts import read_json, text_digest, verified_report
from team_wtm.config import SETTINGS

MANIFEST = SETTINGS.report_dir / "final_model.json"

CONDITIONS = ["functional", "functional needs repair", "non functional"]
METRICS = ["precision", "recall", "f1"]

MODEL_LABELS = {
    "majority_baseline": "Majority baseline",
    "logistic_regression": "Logistic Regression",
    "logistic_regression_balanced": "Logistic Regression (balanced)",
    "random_forest": "Random Forest",
    "random_forest_balanced": "Random Forest (balanced)",
}


@dataclass(frozen=True)
class ModelIdentity:
    """What every chart caption names: the run, model and column set."""

    run_id: str
    model: str
    features: str
    feature_count: int
    development_records: int
    holdout_records: int
    folds: int

    @property
    def model_label(self):
        return MODEL_LABELS.get(self.model, self.model)

    def caption(self, split="5-fold development cross-validation"):
        return (
            f"Model run {self.run_id} · {self.model_label} · "
            f"feature set `{self.features}` ({self.feature_count} features) · "
            f"{split} on {self.development_records:,} records"
        )


def read_table(name, manifest=MANIFEST):
    """One linked CSV report, after its checksum is verified."""
    return pd.read_csv(BytesIO(verified_report(manifest, name)))


def read_report(name, manifest=MANIFEST):
    """One linked JSON report, after its checksum is verified."""
    import json

    return json.loads(verified_report(manifest, name).decode("utf-8"))


def model_identity(manifest=MANIFEST):
    """Identify the selected model from its manifest and verified holdout report."""
    data = read_json(manifest)
    settings = data["settings"]
    holdout = read_report("holdout", manifest)["scores"]
    comparison = read_table("model_comparison", manifest)
    return ModelIdentity(
        run_id=data["run_id"],
        model=settings["model"],
        features=settings["features"],
        feature_count=len(settings["feature_columns"]),
        development_records=int(holdout["fit_rows"]),
        holdout_records=int(holdout["holdout_rows"]),
        folds=int(comparison["folds"].max()),
    )


def model_comparison_view(table):
    """Readable model comparison: one row per model, best macro F1 first."""
    view = pd.DataFrame(
        {
            "Model": table["model"].map(MODEL_LABELS).fillna(table["model"]),
            "Features": table["features"],
            "Macro F1": table["macro_f1_mean"],
            "Macro F1 std": table["macro_f1_std"],
            "Accuracy": table["accuracy_mean"],
            "Repair recall": table["repair_recall_mean"],
            "Repair precision": table["repair_precision_mean"],
            "Missed repairs per fold": table["missed_repairs_mean"],
            "False repair alarms per fold": table["false_repair_alarms_mean"],
            "Folds": table["folds"],
        }
    )
    return view.sort_values("Macro F1", ascending=False, kind="stable").reset_index(
        drop=True
    )


def per_condition_view(table, model, features):
    """Precision, recall and F1 for each pump condition of one setup.

    Returns one row per condition and metric with mean and fold std, in the
    fixed condition order. Stops if the setup or a condition is missing.
    """
    setup = table[table["model"].eq(model) & table["features"].eq(features)]
    if setup.empty:
        raise ValueError(f"No per-condition scores for {model!r} with {features!r}.")
    missing = set(CONDITIONS) - set(setup["condition"])
    if missing:
        raise ValueError(f"Missing pump conditions: {sorted(missing)}")
    view = setup[["condition", "metric", "mean", "std", "folds"]].copy()
    view["condition"] = pd.Categorical(view["condition"], CONDITIONS, ordered=True)
    view["metric"] = pd.Categorical(view["metric"], METRICS, ordered=True)
    return view.sort_values(["condition", "metric"]).reset_index(drop=True)


def per_condition_wide(view):
    """Condition rows, metric columns, as 'mean ± std' text for a table."""
    text = view.assign(
        value=[f"{m:.3f} ± {s:.3f}" for m, s in zip(view["mean"], view["std"])]
    )
    wide = text.pivot(index="condition", columns="metric", values="value")
    wide.columns = [c.capitalize() if c != "f1" else "F1" for c in wide.columns]
    wide.index = wide.index.astype(str).rename("Pump condition")
    return wide


def manifest_path(path=None):
    """The manifest to display: an explicit path, or the configured one."""
    return Path(path) if path else MANIFEST


# ---------------------------------------------------------------------------
# Regions and age availability (main development folds)
# ---------------------------------------------------------------------------

MIN_REPAIRS = SETTINGS.min_repairs


def group_view(table, key):
    """Readable group results with counts and the small-group flag.

    Groups with fewer than ``MIN_REPAIRS`` real repairs keep their row but are
    marked, because their repair scores are too uncertain to compare.
    """
    view = pd.DataFrame(
        {
            key.capitalize(): table[key],
            "Records": table["records"],
            "Real repairs": table["repair_records"],
            "Repair recall": table["repair_recall"],
            "Missed repairs": table["missed_repairs"],
            "False repair alarms": table["false_repair_alarms"],
            "Macro F1": table["macro_f1"],
            "Reliable": ~table["too_small"].astype(bool),
        }
    )
    return view.sort_values("Real repairs", ascending=False, kind="stable").reset_index(
        drop=True
    )


def unknown_age_concentration(region_age, threshold=0.5):
    """Where unknown pump ages are: share per region, and the main regions' share.

    Returns (per-region table, list of regions above ``threshold``, their share
    of all unknown-age records).
    """
    records = region_age.pivot_table(
        index="region", columns="age", values="records", aggfunc="sum", fill_value=0
    )
    for column in ("known", "unknown"):
        if column not in records:
            records[column] = 0
    records["share_unknown"] = records["unknown"] / (
        records["known"] + records["unknown"]
    )
    records = records.sort_values("share_unknown", ascending=False)
    main = records.index[records["share_unknown"] > threshold].tolist()
    total = records["unknown"].sum()
    share = float(records.loc[main, "unknown"].sum() / total) if total else 0.0
    return records.reset_index(), main, share


# ---------------------------------------------------------------------------
# Validation in previously unseen regions (separate from the main folds)
# ---------------------------------------------------------------------------


def split_comparison_view(table):
    """Main folds against region folds: mean ± std for the key scores."""
    labels = {
        "main folds (identical records kept together)": "Main folds: region seen in training",
        "region folds (validation regions unseen)": "Region folds: region unseen",
    }
    rows = []
    for _, row in table.iterrows():
        rows.append(
            {
                "Validation": labels.get(row["split"], row["split"]),
                "Macro F1": f"{row['macro_f1_mean']:.3f} ± {row['macro_f1_std']:.3f}",
                "Accuracy": f"{row['accuracy_mean']:.3f} ± {row['accuracy_std']:.3f}",
                "Repair recall": (
                    f"{row['repair_recall_mean']:.3f} ± {row['repair_recall_std']:.3f}"
                ),
                "Repair precision": (
                    f"{row['repair_precision_mean']:.3f} "
                    f"± {row['repair_precision_std']:.3f}"
                ),
            }
        )
    return pd.DataFrame(rows)


def region_transfer_long(table):
    """One row per region and validation type, for a seen-vs-unseen chart."""
    parts = []
    for suffix, label in (
        ("main", "Region seen in training"),
        ("unseen", "Region unseen"),
    ):
        parts.append(
            pd.DataFrame(
                {
                    "region": table["region"],
                    "real_repairs": table["repair_records"],
                    "too_small": table["too_small"].astype(bool),
                    "validation": label,
                    "repair_recall": table[f"repair_recall_{suffix}"],
                    "missed_repairs": table[f"missed_repairs_{suffix}"],
                }
            )
        )
    long = pd.concat(parts, ignore_index=True)
    order = table.sort_values("repair_recall_main")["region"].tolist()
    long["region"] = pd.Categorical(long["region"], order, ordered=True)
    return long.sort_values(["region", "validation"]).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Model explanation: grouped permutation importance
# ---------------------------------------------------------------------------

IMPORTANCE_DIR = SETTINGS.report_dir / "feature_checks"

GROUP_LABELS = {
    "location": "Location (region, basin, coordinates)",
    "technical": "Pump technology and water source",
    "quantity": "Water quantity",
    "management": "Management and payment",
    "age": "Pump age",
    "numeric": "Population and elevation",
    "water_quality": "Water quality",
    "missing": "Missing-value flags",
}


def read_importance(manifest=MANIFEST, folder=IMPORTANCE_DIR):
    """Importance table and description, only if they explain the selected model.

    The description records the model run, model, column set and model checksum
    it was computed for, plus a checksum of the importance table. If any of these
    does not match, the report is refused.
    """
    description = read_json(folder / "pm3_importance_summary.json")
    settings = read_json(manifest)
    expected = {
        "selected_model_run": settings["run_id"],
        "model": settings["settings"]["model"],
        "features": settings["settings"]["features"],
        "model_sha256": settings["model_sha256"],
    }
    found = {key: description.get(key) for key in expected}
    if found != expected:
        raise ValueError(
            f"Importance report does not match the selected model: {found} != {expected}"
        )
    entry = description.get("table") or {}
    table_path = folder / entry.get("file", "pm3_importance_table.csv")
    if text_digest(table_path.read_bytes()) != entry.get("sha256"):
        raise ValueError(f"Importance table checksum mismatch for {table_path.name}")
    table = pd.read_csv(table_path)
    return table, description


def importance_view(table):
    """Readable importance table, largest macro F1 drop first."""
    view = pd.DataFrame(
        {
            "Feature group": table["group"].map(GROUP_LABELS).fillna(table["group"]),
            "Features": table["columns"],
            "Macro F1 drop": table["macro_f1_drop_mean"],
            "Macro F1 drop std": table["macro_f1_drop_std"],
            "Repair recall drop": table["repair_recall_drop_mean"],
            "Repair recall drop std": table["repair_recall_drop_std"],
        }
    )
    return view.sort_values("Macro F1 drop", ascending=False).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Hypotheses H1-H6 (wording from reports/sprint1/research_framework.md)
# ---------------------------------------------------------------------------

SUPPORTED = "Supported"
SUPPORTED_WITH_LIMITS = "Supported, with limits"
PARTLY = "Partly supported"

HYPOTHESES = [
    {
        "id": "H1",
        "hypothesis": "Older waterpoints have a lower working share than newer ones.",
        "status": PARTLY,
        "evidence": (
            "Sprint 1: youngest 71.5% working vs oldest 31.4%. Model: adding age "
            "raises macro F1 only 0.616 → 0.631; shuffling age lowers it by 0.015."
        ),
        "open_question": (
            "Age is unknown for whole regions (95% of unknown ages are in six "
            "regions), so age and region cannot be separated; no age evidence in "
            "Dodoma, Kagera, Mbeya and Tabora."
        ),
        "sources": "sprint1/README.md; pm3_ladder_*; pm3_importance_*; pm3_groups_*",
    },
    {
        "id": "H2",
        "hypothesis": "The distribution of pump states differs by location.",
        "status": SUPPORTED_WITH_LIMITS,
        "evidence": (
            "Location is the group the model relies on most (macro F1 drop 0.157; "
            "repair recall drop 0.427) and adds the most in the ladder (+0.045)."
        ),
        "open_question": (
            "The pattern does not transfer: in regions not seen in training, "
            "repair recall falls from 0.49 to 0.04."
        ),
        "sources": "pm3_importance_*; pm3_ladder_*; pm3_region_*",
    },
    {
        "id": "H3",
        "hypothesis": (
            "Waterpoints with enough water have a higher working share than dry or "
            "insufficient-water ones."
        ),
        "status": SUPPORTED_WITH_LIMITS,
        "evidence": (
            "Sprint 1: enough-water groups work more often. Model: removing quantity "
            "lowers macro F1 0.683 → 0.658; shuffling it lowers it by 0.119."
        ),
        "open_question": (
            "Quantity is recorded in the same inspection as the status, so it may "
            "not be known before a visit (possible leakage, not proven)."
        ),
        "sources": "sprint1/README.md; quantity_*; pm3_importance_*",
    },
    {
        "id": "H4",
        "hypothesis": "Pump states differ among extraction technologies and outlet types.",
        "status": SUPPORTED,
        "evidence": (
            "Pump technology and water source is the second most relied-on group "
            "(macro F1 drop 0.150; repair recall drop 0.266)."
        ),
        "open_question": "Small and mixed 'other' categories need care.",
        "sources": "sprint1/README.md; pm3_importance_*",
    },
    {
        "id": "H5",
        "hypothesis": "Pump states differ among management and payment groups.",
        "status": SUPPORTED,
        "evidence": (
            "Management and payment matter more for repairs than overall "
            "(repair recall drop 0.226; macro F1 drop 0.081)."
        ),
        "open_question": (
            "Direction unknown: payment may fund repairs, or people may stop paying "
            "after a breakdown."
        ),
        "sources": "sprint1/README.md; pm3_importance_*",
    },
    {
        "id": "H6",
        "hypothesis": "Combining feature groups improves prediction over a single field.",
        "status": SUPPORTED,
        "evidence": (
            "Same model and folds: quantity alone 0.420, waterpoint type alone 0.315, "
            "all groups combined 0.683 macro F1."
        ),
        "open_question": "Tested with one model type only.",
        "sources": "pm3_h6_*",
    },
]


def hypotheses_view():
    """H1-H6 as a table: status, evidence and what remains open."""
    return pd.DataFrame(HYPOTHESES).rename(
        columns={
            "id": "ID",
            "hypothesis": "Hypothesis",
            "status": "Status",
            "evidence": "Evidence",
            "open_question": "Still open",
            "sources": "Sources",
        }
    )


# ---------------------------------------------------------------------------
# Dataset overview (descriptive counts, not model results)
# ---------------------------------------------------------------------------

OVERVIEW_DIR = SETTINGS.report_dir.parent / "sprint3"


def read_overview(folder=OVERVIEW_DIR):
    """Region and group counts, only if their checksums match the summary."""
    summary = read_json(folder / "pm3_overview_summary.json")
    tables = {}
    for name in ("regions", "groups"):
        entry = summary.get(name) or {}
        path = folder / entry.get("file", f"pm3_overview_{name}.csv")
        if text_digest(path.read_bytes()) != entry.get("sha256"):
            raise ValueError(f"Overview table checksum mismatch for {path.name}")
        tables[name] = pd.read_csv(path)
    return tables["regions"], tables["groups"], summary


# ---------------------------------------------------------------------------
# Which columns make the model better? (development folds)
# ---------------------------------------------------------------------------

LADDER_STEPS = [
    ("base", "13 base features", "start"),
    ("base_age", "+ pump age", "2 features"),
    ("base_age_missing", "+ missing-value flags", "3 features"),
    ("full", "+ location", "4 features"),
]
SINGLE_LABELS = {
    "single_waterpoint_type": "Waterpoint type only",
    "single_quantity": "Water quantity only",
    "full": "All 22 features",
}
H6_FILE = SETTINGS.report_dir / "feature_checks" / "pm3_h6_comparison_table.csv"


def ladder_view(table):
    """The column ladder in order, with the gain of each step."""
    rows = table.set_index("features")
    missing = [key for key, _, _ in LADDER_STEPS if key not in rows.index]
    if missing:
        raise ValueError(f"Ladder report is missing steps: {missing}")
    view = pd.DataFrame(
        {
            "Step": [label for _, label, _ in LADDER_STEPS],
            "Added": [added for _, _, added in LADDER_STEPS],
            "Macro F1": [rows.loc[k, "macro_f1_mean"] for k, _, _ in LADDER_STEPS],
            "Macro F1 std": [rows.loc[k, "macro_f1_std"] for k, _, _ in LADDER_STEPS],
            "Repair recall": [
                rows.loc[k, "repair_recall_mean"] for k, _, _ in LADDER_STEPS
            ],
            "Repair precision": [
                rows.loc[k, "repair_precision_mean"] for k, _, _ in LADDER_STEPS
            ],
            "False repair alarms per fold": [
                rows.loc[k, "false_repair_alarms_mean"] for k, _, _ in LADDER_STEPS
            ],
        }
    )
    # Gains from the rounded means, as written in the Sprint 2 docs.
    view["Gain"] = view["Macro F1"].round(3).diff()
    return view


def _read_h6(manifest=MANIFEST, path=H6_FILE):
    """The H6 table, accepted only if its 'full' row matches the verified ladder.

    This report has no manifest checksum, so the match with the verified
    ladder report is the safety check.
    """
    table = pd.read_csv(path)
    ladder = read_table("feature_groups", manifest).set_index("features")
    full = table.set_index("features").loc["full"]
    for column in ("macro_f1_mean", "repair_recall_mean", "accuracy_mean"):
        if abs(full[column] - ladder.loc["full", column]) > 1e-12:
            raise ValueError("H6 report does not match the verified ladder report.")
    return table


def read_single_columns(manifest=MANIFEST, path=H6_FILE):
    """One column alone vs all columns (H6)."""
    table = _read_h6(manifest, path)
    view = table[table["features"].isin(SINGLE_LABELS)].copy()
    view["Features"] = view["features"].map(SINGLE_LABELS)
    order = list(SINGLE_LABELS.values())
    view["Features"] = pd.Categorical(view["Features"], order, ordered=True)
    return view.sort_values("Features")[
        ["Features", "macro_f1_mean", "macro_f1_std", "repair_recall_mean"]
    ].rename(
        columns={
            "macro_f1_mean": "Macro F1",
            "macro_f1_std": "Macro F1 std",
            "repair_recall_mean": "Repair recall",
        }
    )


# Column sets the dashboard can switch between: key, label, what is in it.
COLUMN_SETS = [
    ("full", "All 22 features (final model)", "Everything the final model uses."),
    (
        "full_no_quantity",
        "All except water quantity",
        "The final features without the two water-quantity features.",
    ),
    (
        "base_age_missing",
        "Base + age + missing-value flags",
        "13 base features, pump age, and flags for missing or unusable values.",
    ),
    ("base_age", "Base + pump age", "13 base features plus pump age."),
    (
        "base",
        "13 base features",
        (
            "Pump technology, water source and quality, quantity, management, "
            "payment, permit, public meetings, population and elevation."
        ),
    ),
    ("single_quantity", "Water quantity only", "Only the two quantity features."),
    ("single_waterpoint_type", "Waterpoint type only", "Only the waterpoint type."),
]


def column_set_scores(manifest=MANIFEST):
    """Development-fold scores of the final model type for every column set.

    Combines the verified ladder and quantity reports with the cross-checked
    H6 report. All rows use the same model, folds and seed; only the columns
    differ.
    """
    from team_wtm.modeling.features import FEATURE_OPTIONS

    model = read_json(manifest)["settings"]["model"]
    parts = [
        read_table("feature_groups", manifest),
        read_table("quantity", manifest),
        _read_h6(manifest),
    ]
    table = pd.concat(parts, ignore_index=True)
    table = table[table["model"].eq(model)].drop_duplicates("features")
    rows = table.set_index("features")
    missing = [key for key, _, _ in COLUMN_SETS if key not in rows.index]
    if missing:
        raise ValueError(f"Feature set scores are missing: {missing}")
    view = rows.loc[[key for key, _, _ in COLUMN_SETS]].reset_index()
    view.insert(1, "label", [label for _, label, _ in COLUMN_SETS])
    view.insert(2, "contents", [text for _, _, text in COLUMN_SETS])
    view.insert(3, "n_columns", [len(FEATURE_OPTIONS[k]) for k in view["features"]])
    return view
