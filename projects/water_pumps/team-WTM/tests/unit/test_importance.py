"""Checks for grouped permutation importance (small synthetic data)."""

import numpy as np
import pandas as pd
import pytest

from team_wtm.analysis import importance
from team_wtm.modeling.features import FEATURE_OPTIONS


class ColumnModel:
    """Predicts from one column only, so only that column's group matters."""

    def __init__(self, column):
        self.column = column

    def predict(self, features):
        return np.where(features[self.column] > 0, "functional", "non functional")


@pytest.fixture
def data():
    rng = np.random.default_rng(0)
    signal = rng.choice([-1, 1], size=200)
    features = pd.DataFrame(
        {
            "signal_a": signal,
            "signal_b": signal * 2,  # same group as signal_a
            "noise": rng.normal(size=200),
        }
    )
    target = pd.Series(np.where(signal > 0, "functional", "non functional"))
    return features, target


def test_full_option_is_exactly_covered_by_groups():
    groups = importance.groups_in_option("full")
    columns = [column for cols in groups.values() for column in cols]
    assert sorted(columns) == sorted(FEATURE_OPTIONS["full"])
    assert groups["quantity"] == ["quantity", "quantity_group"]


def test_shuffle_group_keeps_rows_together_and_values(data):
    features, _ = data
    shuffled = importance.shuffle_group(
        features, ["signal_a", "signal_b"], np.random.default_rng(1)
    )
    # Same values, new order; the two columns stay paired row by row.
    assert sorted(shuffled["signal_a"]) == sorted(features["signal_a"])
    assert (shuffled["signal_b"] == 2 * shuffled["signal_a"]).all()
    assert shuffled["noise"].equals(features["noise"])  # other groups untouched
    assert not shuffled["signal_a"].equals(features["signal_a"])


def test_only_the_used_group_shows_a_drop(data):
    features, target = data
    groups = {"signal": ["signal_a", "signal_b"], "noise": ["noise"]}
    rows = pd.DataFrame(
        importance.fold_importance(
            ColumnModel("signal_a"),
            features,
            target,
            groups,
            fold=0,
            repeats=3,
            seed=42,
        )
    )
    drops = rows.groupby("group")["macro_f1_drop"].mean()
    assert drops["signal"] > 0.3
    assert drops["noise"] == pytest.approx(0.0)
    summary = importance.summarize_importance(rows, groups)
    assert summary["group"].tolist() == ["signal", "noise"]
    assert summary.loc[0, "n_columns"] == 2


def test_same_seed_gives_same_result(data):
    features, target = data
    groups = {"signal": ["signal_a", "signal_b"]}
    args = (ColumnModel("signal_a"), features, target, groups)
    first = importance.fold_importance(*args, fold=1, repeats=2, seed=7)
    second = importance.fold_importance(*args, fold=1, repeats=2, seed=7)
    assert first == second
