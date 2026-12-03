"""The presentation figures are written from the saved, verified reports."""

from team_wtm.analysis import results_figures


def test_three_figures_are_written_as_png(tmp_path):
    paths = results_figures.make_figures(tmp_path)
    assert [p.name for p in paths] == list(results_figures.FIGURES)
    for path in paths:
        assert path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
        assert path.stat().st_size > 10_000
