"""Checks for the dashboard result tables (no model fitting, no raw data)."""

import json

import pandas as pd
import pytest

from team_wtm.analysis import results
from team_wtm.artifacts import report_ref


@pytest.fixture
def manifest(tmp_path):
    reports = tmp_path / "reports"
    (reports / "comparisons").mkdir(parents=True)
    (reports / "final").mkdir()
    comparison = reports / "comparisons" / "model_comparison_table.csv"
    pd.DataFrame(
        {
            "model": ["majority_baseline", "random_forest_balanced"],
            "features": ["none", "base"],
            "folds": [5, 5],
            "macro_f1_mean": [0.235, 0.616],
            "macro_f1_std": [0.0, 0.008],
            "accuracy_mean": [0.54, 0.71],
            "repair_recall_mean": [0.0, 0.51],
            "repair_precision_mean": [0.0, 0.25],
            "missed_repairs_mean": [691.0, 339.0],
            "false_repair_alarms_mean": [0.0, 1048.0],
        }
    ).to_csv(comparison, index=False)
    per_condition = reports / "comparisons" / "per_class_scores.csv"
    rows = [
        ("random_forest_balanced", "full", condition, metric, 0.5, 0.01, 5)
        for condition in results.CONDITIONS
        for metric in results.METRICS
    ]
    pd.DataFrame(
        rows,
        columns=["model", "features", "condition", "metric", "mean", "std", "folds"],
    ).to_csv(per_condition, index=False)
    holdout = reports / "final" / "holdout_result.json"
    holdout.write_text(
        json.dumps({"scores": {"fit_rows": 47520, "holdout_rows": 11880}})
    )
    path = reports / "final_model.json"
    path.write_text(
        json.dumps(
            {
                "run_id": "run-123",
                "model_sha256": "abc123",
                "settings": {
                    "model": "random_forest_balanced",
                    "features": "full",
                    "feature_columns": [f"c{i}" for i in range(22)],
                },
                "reports": {
                    name: report_ref(file, relative_to=reports)
                    for name, file in [
                        ("model_comparison", comparison),
                        ("per_condition", per_condition),
                        ("holdout", holdout),
                    ]
                },
            }
        )
    )
    return path


def test_identity_names_run_model_columns_and_counts(manifest):
    identity = results.model_identity(manifest)
    assert identity.run_id == "run-123"
    assert identity.feature_count == 22
    assert identity.development_records == 47520
    assert identity.folds == 5
    caption = identity.caption()
    assert "run-123" in caption and "`full` (22 features)" in caption
    assert "47,520 records" in caption


def test_changed_report_is_refused(manifest):
    table = manifest.parent / "comparisons" / "model_comparison_table.csv"
    table.write_text(table.read_text().replace("0.616", "0.999"))
    with pytest.raises(ValueError, match="checksum"):
        results.read_table("model_comparison", manifest)


def test_model_comparison_view_sorts_best_first(manifest):
    view = results.model_comparison_view(
        results.read_table("model_comparison", manifest)
    )
    assert view["Model"].tolist() == ["Random Forest (balanced)", "Majority baseline"]


def test_per_condition_view_has_every_condition_and_metric(manifest):
    table = results.read_table("per_condition", manifest)
    view = results.per_condition_view(table, "random_forest_balanced", "full")
    assert len(view) == 9
    assert view["condition"].astype(str).unique().tolist() == results.CONDITIONS
    wide = results.per_condition_wide(view)
    assert list(wide.columns) == ["Precision", "Recall", "F1"]
    assert wide.loc["functional needs repair", "Recall"] == "0.500 ± 0.010"


def test_per_condition_view_stops_on_missing_setup(manifest):
    table = results.read_table("per_condition", manifest)
    with pytest.raises(ValueError, match="No per-condition scores"):
        results.per_condition_view(table, "logistic_regression", "base")


def test_group_view_keeps_small_groups_and_flags_them():
    table = pd.DataFrame(
        {
            "region": ["A", "B"],
            "records": [500, 40],
            "repair_records": [60, 3],
            "repair_recall": [0.5, 0.0],
            "missed_repairs": [30, 3],
            "false_repair_alarms": [20, 0],
            "macro_f1": [0.7, 0.4],
            "too_small": [False, True],
        }
    )
    view = results.group_view(table, "region")
    assert view["Region"].tolist() == ["A", "B"]
    assert view["Reliable"].tolist() == [True, False]
    assert view["Records"].sum() == 540


def test_unknown_age_concentration_names_main_regions():
    region_age = pd.DataFrame(
        {
            "region": ["A", "A", "B", "C", "C"],
            "age": ["known", "unknown", "unknown", "known", "unknown"],
            "records": [90, 10, 50, 50, 50],
        }
    )
    table, main, share = results.unknown_age_concentration(region_age)
    assert main == ["B"]  # 100% unknown; C is exactly 50%, not above
    assert share == pytest.approx(50 / 110)
    assert table.loc[table["region"].eq("A"), "share_unknown"].item() == 0.1


def test_region_transfer_long_has_seen_and_unseen_rows():
    table = pd.DataFrame(
        {
            "region": ["A", "B"],
            "records": [500, 40],
            "repair_records": [60, 3],
            "too_small": [False, True],
            "repair_recall_main": [0.6, 0.1],
            "missed_repairs_main": [24, 3],
            "repair_recall_unseen": [0.0, 0.0],
            "missed_repairs_unseen": [60, 3],
        }
    )
    long = results.region_transfer_long(table)
    assert len(long) == 4
    assert set(long["validation"]) == {"Region seen in training", "Region unseen"}
    assert long["region"].cat.categories.tolist() == ["B", "A"]  # low recall first


def write_importance(folder, manifest, run_id=None):
    """Write an importance report in the format run_importance writes."""
    settings = json.loads(manifest.read_text(encoding="utf-8"))
    folder.mkdir(parents=True, exist_ok=True)
    table_path = folder / "pm3_importance_table.csv"
    pd.DataFrame(
        {
            "group": ["age", "location"],
            "columns": ["pump_age, pump_age_missing", "region, basin"],
            "macro_f1_drop_mean": [0.01, 0.15],
            "macro_f1_drop_std": [0.003, 0.008],
            "repair_recall_drop_mean": [0.07, 0.43],
            "repair_recall_drop_std": [0.01, 0.02],
        }
    ).to_csv(table_path, index=False)
    (folder / "pm3_importance_summary.json").write_text(
        json.dumps(
            {
                "selected_model_run": run_id or settings["run_id"],
                "model": settings["settings"]["model"],
                "features": settings["settings"]["features"],
                "model_sha256": settings["model_sha256"],
                "table": report_ref(table_path, relative_to=folder),
            }
        ),
        encoding="utf-8",
    )
    return table_path


def test_importance_for_the_selected_run_is_shown_largest_first(manifest, tmp_path):
    folder = tmp_path / "importance"
    write_importance(folder, manifest)
    table, _ = results.read_importance(manifest, folder)
    view = results.importance_view(table)
    assert view["Feature group"].tolist()[0].startswith("Location")


def test_importance_for_another_run_is_refused(manifest, tmp_path):
    folder = tmp_path / "importance"
    write_importance(folder, manifest, run_id="old-run")
    with pytest.raises(ValueError, match="does not match the selected model"):
        results.read_importance(manifest, folder)


def test_hypotheses_cover_h1_to_h6_with_status_and_open_questions():
    view = results.hypotheses_view()
    assert view["ID"].tolist() == [f"H{i}" for i in range(1, 7)]
    assert set(view["Status"]) <= {
        results.SUPPORTED,
        results.SUPPORTED_WITH_LIMITS,
        results.PARTLY,
    }
    assert view["Still open"].str.len().gt(0).all()
    assert not view["Evidence"].str.contains("cause", case=False).any()


def test_edited_importance_table_is_refused(manifest, tmp_path):
    folder = tmp_path / "importance"
    table_path = write_importance(folder, manifest)
    edited = table_path.read_text(encoding="utf-8").replace("0.15", "0.99")
    table_path.write_text(edited, encoding="utf-8")
    with pytest.raises(ValueError, match="checksum mismatch"):
        results.read_importance(manifest, folder)


def test_importance_table_checksum_ignores_windows_line_endings(manifest, tmp_path):
    folder = tmp_path / "importance"
    table_path = write_importance(folder, manifest)
    lf_only = table_path.read_bytes().replace(b"\r\n", b"\n")
    table_path.write_bytes(lf_only.replace(b"\n", b"\r\n"))
    table, _ = results.read_importance(manifest, folder)
    assert len(table) == 2


def test_ladder_view_orders_steps_and_computes_gains():
    table = pd.DataFrame(
        {
            "features": ["full", "base", "base_age_missing", "base_age"],
            "macro_f1_mean": [0.68, 0.61, 0.64, 0.63],
            "macro_f1_std": [0.01] * 4,
            "repair_recall_mean": [0.49, 0.51, 0.53, 0.52],
            "repair_precision_mean": [0.38, 0.25, 0.28, 0.26],
            "false_repair_alarms_mean": [545, 1048, 949, 1014],
        }
    )
    view = results.ladder_view(table)
    assert view["Step"].tolist()[0] == "13 base features"
    assert view["Gain"].round(2).tolist()[1:] == [0.02, 0.01, 0.04]


def test_single_columns_report_matches_the_verified_ladder():
    view = results.read_single_columns()
    assert view["Features"].tolist()[-1] == "All 22 features"
    assert view["Macro F1"].is_monotonic_increasing


def test_column_set_scores_cover_all_sets_for_the_final_model():
    view = results.column_set_scores()
    assert view["features"].tolist() == [key for key, _, _ in results.COLUMN_SETS]
    full = view.set_index("features").loc["full"]
    assert full["n_columns"] == 22
    assert view["macro_f1_mean"].max() == full["macro_f1_mean"]
