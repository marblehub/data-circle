"""Grouped permutation importance for the selected model (Issue #27, PM-3).

Question: how much does the selected model rely on each column group?

Method, for each of the shared development folds:
1. Fit the selected setup on the fold's fitting records only.
2. Score it on the fold's validation records (never seen in fitting).
3. Shuffle all columns of one group together (same row order for every column
   of the group, so related columns stay consistent with each other but lose
   their link to the pump), predict again, and record how much the score drops.
4. Repeat the shuffle several times with fixed seeds.

A large drop means the model relies on the group. Limitations: the drop
measures reliance of this fitted model, not cause and effect; correlated groups
(for example location and age, see the region-age findings) can share credit,
so shuffling one may understate its value when the other carries similar
information. Only development records are used; the labelled holdout is not.
"""

import logging

import numpy as np
import pandas as pd

from team_wtm.config import SETTINGS
from team_wtm.data.preparation import prepare_features as add_model_columns
from team_wtm.evaluation.comparison import MODELS
from team_wtm.evaluation.splits import development_folds, score_predictions
from team_wtm.modeling.features import FEATURE_GROUPS, FEATURE_OPTIONS, select_features
from team_wtm.modeling.preprocessing import build_pipeline

logger = logging.getLogger(__name__)

MODEL_NAME = SETTINGS.final_model
OPTION = SETTINGS.final_features
REPEATS = 5
SCORES = ("macro_f1", "repair_recall")


def groups_in_option(option=OPTION):
    """The column groups that make up one feature option, in a fixed order."""
    columns = set(FEATURE_OPTIONS[option])
    groups = {
        name: list(cols)
        for name, cols in FEATURE_GROUPS.items()
        if set(cols) <= columns
    }
    covered = {column for cols in groups.values() for column in cols}
    if covered != columns:
        raise ValueError(f"Columns not in any group: {sorted(columns - covered)}")
    return groups


def shuffle_group(features, columns, rng):
    """Copy of ``features`` with ``columns`` shuffled together by one row order."""
    shuffled = features.copy()
    order = rng.permutation(len(features))
    shuffled[columns] = features[columns].iloc[order].to_numpy()
    return shuffled


def fold_importance(pipeline, features, target, groups, *, fold, repeats, seed):
    """Score drops for every group on one fold's validation records."""
    reference = score_predictions(target, pipeline.predict(features))
    rows = []
    for group_index, (group, columns) in enumerate(groups.items()):
        for repeat in range(repeats):
            rng = np.random.default_rng([seed, fold, group_index, repeat])
            scores = score_predictions(
                target, pipeline.predict(shuffle_group(features, columns, rng))
            )
            rows.append(
                {
                    "fold": fold,
                    "group": group,
                    "repeat": repeat,
                    "columns": len(columns),
                    "validation_rows": len(target),
                    **{f"{name}_reference": reference[name] for name in SCORES},
                    **{
                        f"{name}_drop": reference[name] - scores[name]
                        for name in SCORES
                    },
                }
            )
    return rows


def grouped_permutation_importance(
    training,
    plan,
    *,
    model_name=MODEL_NAME,
    option=OPTION,
    repeats=REPEATS,
    seed=SETTINGS.random_seed,
    on_progress=logger.info,
):
    """Drops in macro F1 and repair recall per group, fold and repeat.

    Each fold's model is fitted without the records it is evaluated on.
    """
    columns = add_model_columns(training)
    features = select_features(columns, option)
    target = training["status_group"]
    groups = groups_in_option(option)
    rows = []
    for fold, fit_rows, validation_rows in development_folds(training, plan):
        on_progress(f"  fold {fold}: fitting on {len(fit_rows)} records ...")
        pipeline = build_pipeline(features.iloc[fit_rows], MODELS[model_name]())
        pipeline.fit(features.iloc[fit_rows], target.iloc[fit_rows])
        on_progress(
            f"  fold {fold}: shuffling {len(groups)} groups x {repeats} repeats "
            f"on {len(validation_rows)} validation records ..."
        )
        rows += fold_importance(
            pipeline,
            features.iloc[validation_rows].reset_index(drop=True),
            target.iloc[validation_rows].reset_index(drop=True),
            groups,
            fold=fold,
            repeats=repeats,
            seed=seed,
        )
    return pd.DataFrame(rows)


def summarize_importance(rows, groups):
    """One row per group: mean drop over folds (repeats averaged within a fold)."""
    per_fold = rows.groupby(["group", "fold"], as_index=False)[
        [f"{name}_drop" for name in SCORES]
    ].mean()
    summary = per_fold.groupby("group").agg(
        **{
            f"{name}_drop_{stat}": (f"{name}_drop", stat)
            for name in SCORES
            for stat in ("mean", "std")
        },
        folds=("fold", "nunique"),
    )
    summary.insert(0, "columns", [", ".join(groups[g]) for g in summary.index])
    summary.insert(0, "n_columns", [len(groups[g]) for g in summary.index])
    return (
        summary.sort_values("macro_f1_drop_mean", ascending=False)
        .reset_index()
        .rename(columns={"index": "group"})
    )
