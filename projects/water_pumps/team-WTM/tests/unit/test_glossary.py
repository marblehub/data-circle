"""Glossary cards are complete and their examples come from the verified reports."""

from team_wtm.analysis import glossary, results


def test_every_term_has_a_category_meaning_and_example():
    terms = glossary.glossary_terms()
    assert len(terms) >= 20
    assert len({t["term"] for t in terms}) == len(terms)
    for term in terms:
        assert term["category"] in glossary.CATEGORIES
        assert term["meaning"] and term["example"]


def test_examples_use_the_holdout_numbers():
    scores = results.read_report("holdout")["scores"]
    terms = {t["term"]: t for t in glossary.glossary_terms()}
    assert f"of {scores['repair_support']} pumps" in terms["Recall"]["example"]
    assert (
        f"{scores['missed_repairs']} missed repairs"
        in terms["Missed repair"]["example"]
    )
