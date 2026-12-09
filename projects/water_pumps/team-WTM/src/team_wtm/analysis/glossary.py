"""Plain-English glossary for the dashboard, with examples from our own results.

Every number in an example is read from the verified reports of the selected
model (see team_wtm.analysis.results), so the glossary cannot disagree with
the result pages. Nothing here fits a model.
"""

from team_wtm.analysis import results

SCORES = "Scores"
TESTING = "Testing the model"
MODEL = "The model"
EXPLAINING = "Explaining results"
CATEGORIES = [SCORES, TESTING, MODEL, EXPLAINING]


def _facts(manifest):
    """The numbers the examples use, all from verified reports."""
    identity = results.model_identity(manifest)
    holdout = results.read_report("holdout", manifest)["scores"]
    comparison = results.read_table("model_comparison", manifest).set_index("model")
    full = results.read_table("quantity", manifest)
    full = full[full["features"].eq(identity.features)].set_index("model")
    regions = results.read_table("region_comparison", manifest)
    groups = results.read_table("regional_groups", manifest)
    importance, _ = results.read_importance(manifest)
    _, age_regions, age_share = results.unknown_age_concentration(
        results.read_table("region_age_groups", manifest)
    )
    found = round(holdout["repair_recall"] * holdout["repair_support"])
    small = groups[groups["too_small"].astype(bool)]
    top = importance.sort_values("macro_f1_drop_mean", ascending=False).iloc[0]
    return {
        "identity": identity,
        "holdout": holdout,
        "found": found,
        "flagged": found + holdout["false_repair_alarms"],
        "baseline": comparison.loc["majority_baseline"],
        "plain_full": full.loc["random_forest"],
        "balanced_full": full.loc[identity.model],
        "seen": regions.iloc[0],
        "unseen": regions.iloc[1],
        "small": small,
        "top_group": top,
        "age_regions": age_regions,
        "age_share": age_share,
    }


def glossary_terms(manifest=results.MANIFEST):
    """Glossary cards: term, category, plain meaning and an example from our data."""
    f = _facts(manifest)
    h, ident = f["holdout"], f["identity"]
    per_fold = ident.development_records // ident.folds
    small = ", ".join(
        f"{r} ({n})" for r, n in zip(f["small"]["region"], f["small"]["repair_records"])
    )
    top = f["top_group"]
    return [
        # --- Scores -----------------------------------------------------------
        {
            "term": "Recall",
            "category": SCORES,
            "meaning": "Of all pumps that really are in a condition, the share the "
            "model finds. High recall = few missed cases.",
            "example": f"The model found {f['found']} of {h['repair_support']} pumps "
            f"that really need repair: recall {h['repair_recall']:.0%}.",
        },
        {
            "term": "Precision",
            "category": SCORES,
            "meaning": "Of all pumps the model puts in a condition, the share that "
            "is right. High precision = few false alarms.",
            "example": f"The model said 'needs repair' {f['flagged']:,} times; "
            f"{f['found']} were right: precision {h['repair_precision']:.0%}.",
        },
        {
            "term": "F1 score",
            "category": SCORES,
            "meaning": "One number that combines precision and recall (their "
            "harmonic mean). It is only high when both are high.",
            "example": f"Repair F1 on the holdout is {h['repair_f1']:.2f}: recall "
            "and precision are both low for repairs.",
        },
        {
            "term": "Macro F1",
            "category": SCORES,
            "meaning": "The F1 of each pump condition, averaged with equal weight. "
            "A rare condition counts as much as a common one. Our main score.",
            "example": f"Selected model {h['macro_f1']:.3f} on the holdout, versus "
            f"{f['baseline']['macro_f1_mean']:.3f} for the majority baseline.",
        },
        {
            "term": "Accuracy",
            "category": SCORES,
            "meaning": "Share of all pumps classified correctly. Can look good "
            "while a rare condition is never found.",
            "example": f"Always guessing 'functional' already gives "
            f"{f['baseline']['accuracy_mean']:.0%} accuracy, but finds no repairs.",
        },
        {
            "term": "Missed repair",
            "category": SCORES,
            "meaning": "A pump that really needs repair, but the model said "
            "something else (a false negative).",
            "example": f"{h['missed_repairs']} missed repairs on the "
            f"{ident.holdout_records:,} holdout pumps.",
        },
        {
            "term": "False repair alarm",
            "category": SCORES,
            "meaning": "The model said 'needs repair', but the pump is recorded "
            "as something else (a false positive).",
            "example": f"{h['false_repair_alarms']} false repair alarms on the "
            "holdout pumps.",
        },
        {
            "term": "Confusion matrix",
            "category": SCORES,
            "meaning": "A table of real condition (rows) against predicted "
            "condition (columns). The diagonal holds the correct predictions.",
            "example": "Shown on the Results tab for the holdout pumps.",
        },
        # --- Testing the model ------------------------------------------------
        {
            "term": "Majority baseline",
            "category": TESTING,
            "meaning": "A 'model' that always predicts the most common condition. "
            "A real model must beat it to be useful.",
            "example": f"Macro F1 {f['baseline']['macro_f1_mean']:.3f}, repair "
            "recall 0.",
        },
        {
            "term": "Cross-validation (folds)",
            "category": TESTING,
            "meaning": "Split the data into parts (folds). Train on all parts but "
            "one, test on the one left out, and repeat for every part.",
            "example": f"{ident.folds} folds on {ident.development_records:,} "
            f"development pumps, {per_fold:,} per fold.",
        },
        {
            "term": "Mean ± std",
            "category": TESTING,
            "meaning": "The average score over the folds, and how much it varies "
            "between folds (standard deviation). Small ± = stable result.",
            "example": f"Macro F1 {f['seen']['macro_f1_mean']:.3f} ± "
            f"{f['seen']['macro_f1_std']:.3f} over {ident.folds} folds.",
        },
        {
            "term": "Holdout",
            "category": TESTING,
            "meaning": "Pumps kept aside and used only once, after the model was "
            "chosen. A fair final test.",
            "example": f"{ident.holdout_records:,} pumps; macro F1 "
            f"{h['macro_f1']:.3f}, close to the fold mean "
            f"{f['seen']['macro_f1_mean']:.3f}.",
        },
        {
            "term": "Out-of-fold prediction",
            "category": TESTING,
            "meaning": "A prediction for a pump made by a model that did not train "
            "on that pump. Every development pump gets exactly one.",
            "example": "Region and age results are built from these predictions.",
        },
        {
            "term": "Unseen region (region folds)",
            "category": TESTING,
            "meaning": "A test where whole regions are hidden during training, like "
            "using the model in a new area.",
            "example": f"Repair recall {f['seen']['repair_recall_mean']:.2f} in seen "
            f"regions, {f['unseen']['repair_recall_mean']:.2f} in unseen regions.",
        },
        {
            "term": "Small group",
            "category": TESTING,
            "meaning": f"A group with fewer than {results.MIN_REPAIRS} pumps that "
            "really need repair. Its repair score is too uncertain to compare.",
            "example": f"Flagged regions: {small}.",
        },
        # --- The model --------------------------------------------------------
        {
            "term": "Random Forest",
            "category": MODEL,
            "meaning": "Many decision trees, each trained on a random sample. "
            "Every tree votes; the majority wins.",
            "example": f"Our selected model: {ident.model_label}, "
            f"{ident.feature_count} features.",
        },
        {
            "term": "Logistic Regression",
            "category": MODEL,
            "meaning": "A simpler model that adds up weighted inputs to score "
            "each condition. Used as a comparison.",
            "example": "Compared with Random Forest on the same 13 base features.",
        },
        {
            "term": "Balanced class weights",
            "category": MODEL,
            "meaning": "Mistakes on rare conditions count more during training, so "
            "the model pays more attention to them.",
            "example": "On the same features, repair recall "
            f"{f['plain_full']['repair_recall_mean']:.0%} without balancing and "
            f"{f['balanced_full']['repair_recall_mean']:.0%} with it, but precision "
            f"falls from {f['plain_full']['repair_precision_mean']:.0%} to "
            f"{f['balanced_full']['repair_precision_mean']:.0%}.",
        },
        {
            "term": "Feature set",
            "category": MODEL,
            "meaning": "The list of input features a model may use.",
            "example": f"'base' has 13 features; '{ident.features}' has "
            f"{ident.feature_count} (adds age, missing-value flags and location).",
        },
        {
            "term": "Manifest, run ID and checksum",
            "category": MODEL,
            "meaning": "The model's ID card. It names the run and stores a "
            "fingerprint (checksum) of each report. A changed report is refused.",
            "example": f"Run {ident.run_id}; every chart in this dashboard is "
            "checked against it.",
        },
        # --- Explaining results -----------------------------------------------
        {
            "term": "Grouped permutation importance",
            "category": EXPLAINING,
            "meaning": "Shuffle all features of one group on test pumps and measure "
            "how much the score drops. A big drop = the model relies on the group.",
            "example": f"Largest: {results.GROUP_LABELS.get(top['group'], top['group'])}"
            f" (macro F1 drop {top['macro_f1_drop_mean']:.3f}, repair recall drop "
            f"{top['repair_recall_drop_mean']:.3f}).",
        },
        {
            "term": "Association vs cause",
            "category": EXPLAINING,
            "meaning": "Association: two things appear together. Correlation is one "
            "number for this between two numeric features; most of our features are "
            "categories, so we say association. Neither shows that one thing "
            "causes the other.",
            "example": "Location is linked to pump condition; it does not show why "
            "pumps fail.",
        },
        {
            "term": "Confounding",
            "category": EXPLAINING,
            "meaning": "Two factors are mixed, so their effects cannot be separated.",
            "example": f"{f['age_share']:.0%} of unknown ages are in "
            f"{len(f['age_regions'])} regions: age and region are mixed.",
        },
        {
            "term": "Data leakage",
            "category": EXPLAINING,
            "meaning": "Using information that would not be known at prediction "
            "time. It makes a model look better than it would be in practice.",
            "example": "Water quantity is recorded at the same visit as the "
            "condition: a possible leak (not proven).",
        },
    ]
