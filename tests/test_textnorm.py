from sentinelbench.textnorm import normalize_text


def test_lowercases():
    assert normalize_text("Canberra") == "canberra"


def test_trims_and_collapses_whitespace():
    assert normalize_text("  New   York ") == "new york"


def test_removes_punctuation():
    assert normalize_text("Hello, World!") == "hello world"


def test_strips_accents():
    assert normalize_text("Brontë") == "bronte"


def test_drops_thousands_separators():
    assert normalize_text("1,000") == "1000"


def test_keeps_decimal_points_between_digits():
    assert normalize_text("4.5") == "4.5"

def test_accent_in_middle_of_word():
    assert normalize_text("naïve") == "naive"