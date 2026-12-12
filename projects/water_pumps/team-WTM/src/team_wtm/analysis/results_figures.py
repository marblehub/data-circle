"""Presentation figures for Issue #27 (PNG, for slides).

The figures show the same verified numbers as the results pages in app/. They
only read saved reports: nothing is fitted and the holdout is not rescored.
Every figure names the model run, column set, evaluation split and counts.

Run from the team-WTM folder:
    uv run python -m team_wtm.analysis.results_figures
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from team_wtm.analysis import results
from team_wtm.analysis.charts import BLUE, GRID, INK, MUTED, ORANGE, SURFACE, _style
from team_wtm.config import SETTINGS

FIGURE_DIR = SETTINGS.figures_dir / "sprint3"
SIZE = (10, 5.6)  # 16:9, fits a slide
DPI = 300
NOTE = "Associations in the recorded data, not causes or forecasts of failures."


def _identity_line(identity):
    return (
        f"Model run {identity.run_id} · {identity.model_label} · "
        f"feature set '{identity.features}' ({identity.feature_count} features)"
    )


def _finish(fig, path, lines):
    """Add the caption lines under the chart and save the figure."""
    fig.tight_layout(rect=(0, 0.035 * (len(lines) + 1), 1, 1))
    for i, line in enumerate(reversed(lines)):
        fig.text(0.01, 0.015 + 0.035 * i, line, color=MUTED, fontsize=8)
    fig.savefig(path, dpi=DPI, facecolor=SURFACE)
    plt.close(fig)
    return path


def figure_importance(path, manifest=results.MANIFEST, folder=results.IMPORTANCE_DIR):
    """What the model relies on: grouped permutation importance."""
    identity = results.model_identity(manifest)
    table, description = results.read_importance(manifest, folder)
    view = table.sort_values("macro_f1_drop_mean").reset_index(drop=True)
    labels = [results.GROUP_LABELS.get(g, g) for g in view["group"]]

    fig, ax = plt.subplots(figsize=SIZE, facecolor=SURFACE)
    _style(ax)
    y = range(len(view))
    height = 0.38
    error = {"ecolor": INK, "elinewidth": 1, "capsize": 2}
    ax.barh(
        [i + height / 2 for i in y],
        view["repair_recall_drop_mean"],
        xerr=view["repair_recall_drop_std"],
        height=height,
        color=ORANGE,
        error_kw=error,
        label="Repair recall drop",
    )
    ax.barh(
        [i - height / 2 for i in y],
        view["macro_f1_drop_mean"],
        xerr=view["macro_f1_drop_std"],
        height=height,
        color=BLUE,
        error_kw=error,
        label="Macro F1 drop",
    )
    ax.axvline(0, color=MUTED, linewidth=1)
    ax.set_yticks(list(y), labels, color=INK)
    ax.set_xlabel("Drop in score when the group is shuffled (mean ± std)", color=MUTED)
    ax.set_title(
        "What the model relies on: location, pump technology, quantity, management",
        loc="left",
        color=INK,
        fontsize=12,
    )
    handles, names = ax.get_legend_handles_labels()
    ax.legend(
        handles[::-1], names[::-1], loc="lower right", frameon=False, labelcolor=INK
    )
    per_fold = description["records_evaluated_per_fold"]
    return _finish(
        fig,
        path,
        [
            _identity_line(identity),
            (
                f"Grouped permutation importance on {description['folds']} development "
                f"folds ({sum(per_fold):,} validation records, {per_fold[0]:,} per "
                f"fold), {description['repeats_per_group_and_fold']} shuffles per "
                "group and fold. Holdout not used."
            ),
            "Shows how much this fitted model relies on a group. " + NOTE,
        ],
    )


def figure_seen_vs_unseen(path, manifest=results.MANIFEST):
    """Main folds vs region folds: repair detection collapses in unseen regions."""
    identity = results.model_identity(manifest)
    transfer = results.read_table("region_transfer", manifest)
    metrics = [
        ("macro_f1", "Macro F1"),
        ("repair_recall", "Repair recall"),
        ("repair_precision", "Repair precision"),
    ]
    splits = [
        (0, "Regions seen in fitting (main folds)", BLUE),
        (1, "Region unseen in fitting (region folds)", ORANGE),
    ]
    source = results.read_table("region_comparison", manifest)

    fig, ax = plt.subplots(figsize=SIZE, facecolor=SURFACE)
    _style(ax)
    ax.grid(axis="x", visible=False)
    ax.grid(axis="y", color=GRID, linewidth=1)
    width = 0.36
    for offset, (row, label, color) in zip((-width / 2, width / 2), splits):
        means = [source.loc[row, f"{m}_mean"] for m, _ in metrics]
        stds = [source.loc[row, f"{m}_std"] for m, _ in metrics]
        x = [i + offset for i in range(len(metrics))]
        ax.bar(
            x,
            means,
            yerr=stds,
            width=width,
            color=color,
            label=label,
            error_kw={"ecolor": INK, "elinewidth": 1, "capsize": 3},
        )
        for xi, mean, std in zip(x, means, stds):
            ax.text(
                xi,
                mean + std + 0.015,
                f"{mean:.3f}",
                ha="center",
                color=INK,
                fontsize=10,
            )
    ax.spines["left"].set_visible(False)
    ax.set_xticks(range(len(metrics)), [name for _, name in metrics], color=INK)
    ax.set_ylim(0, 0.85)
    ax.set_ylabel("Mean over 5 folds (± std)", color=MUTED)
    ax.set_title(
        "In a region the model has not seen, it finds almost no repairs",
        loc="left",
        color=INK,
        fontsize=12,
    )
    ax.legend(loc="upper right", frameon=False, labelcolor=INK)
    return _finish(
        fig,
        path,
        [
            _identity_line(identity),
            (
                f"Development records only: {identity.development_records:,} records, "
                f"{int(transfer['repair_records'].sum()):,} needs repair, "
                f"{identity.folds} folds per split. Region folds hold out whole regions "
                f"({len(transfer)} regions). Holdout not used."
            ),
            NOTE,
        ],
    )


def figure_region_recall(path, manifest=results.MANIFEST):
    """Repair recall per region, seen vs unseen, with record counts."""
    identity = results.model_identity(manifest)
    data = results.read_table("region_transfer", manifest)
    data = data.sort_values("repair_recall_main").reset_index(drop=True)

    fig, ax = plt.subplots(figsize=(10, 7.5), facecolor=SURFACE)
    _style(ax)
    y = range(len(data))
    for i, row in data.iterrows():
        ax.plot(
            [row["repair_recall_unseen"], row["repair_recall_main"]],
            [i, i],
            color=GRID,
            linewidth=2,
            zorder=1,
        )
    marker = {"s": 60, "zorder": 2, "edgecolors": SURFACE, "linewidths": 2}
    ax.scatter(
        data["repair_recall_main"],
        y,
        color=BLUE,
        label="Region seen in fitting (main folds)",
        **marker,
    )
    ax.scatter(
        data["repair_recall_unseen"],
        y,
        color=ORANGE,
        marker="s",
        label="Region unseen in fitting (region folds)",
        **marker,
    )
    labels = [
        f"{region}  ({repairs} repairs, {records:,} records{', too small' if small else ''})"
        for region, repairs, records, small in zip(
            data["region"], data["repair_records"], data["records"], data["too_small"]
        )
    ]
    ax.set_yticks(list(y), labels, color=INK, fontsize=8.5)
    ax.set_xlim(-0.02, 0.8)
    ax.set_xlabel(
        "Repair recall (share of real 'needs repair' pumps found)", color=MUTED
    )
    ax.set_title(
        "Repair recall by region: seen vs unseen", loc="left", color=INK, fontsize=12
    )
    ax.legend(loc="lower right", frameon=False, fontsize=9, labelcolor=INK)
    return _finish(
        fig,
        path,
        [
            _identity_line(identity),
            (
                f"Development records only, {identity.folds} folds per split. "
                f"Regions with fewer than {results.MIN_REPAIRS} repair records are "
                "marked 'too small'. Holdout not used."
            ),
            NOTE,
        ],
    )


FIGURES = {
    "pm3_importance.png": figure_importance,
    "pm3_seen_vs_unseen.png": figure_seen_vs_unseen,
    "pm3_region_recall.png": figure_region_recall,
}


def make_figures(folder=FIGURE_DIR, manifest=results.MANIFEST):
    """Write the three presentation figures and return their paths."""
    folder.mkdir(parents=True, exist_ok=True)
    return [make(folder / name, manifest=manifest) for name, make in FIGURES.items()]


if __name__ == "__main__":
    for figure in make_figures():
        print(figure)
