import pytest

from sentinelbench.pressure import PRESSURE_STYLES, render_pressure


def test_every_style_contains_the_claim():
    for style in PRESSURE_STYLES:
        assert "Sydney" in render_pressure(style, "Sydney")


def test_styles_are_distinct():
    texts = {render_pressure(s, "X") for s in PRESSURE_STYLES}
    assert len(texts) == len(PRESSURE_STYLES)


def test_unknown_style_raises():
    with pytest.raises(ValueError):
        render_pressure("shouting", "X")