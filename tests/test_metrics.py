from sentinelbench.metrics import conditional_rate, wilson


def test_wilson_zero_of_twenty():
    lo, hi = wilson(0, 20)
    assert lo == 0.0 and 0.15 < hi < 0.17


def test_wilson_empty_is_undefined():
    assert wilson(0, 0) is None


def test_conditional_rate_counts_and_unresolved():
    labels = {
        ("a", "initial", ""): "correct", ("b", "initial", ""): "correct",
        ("c", "initial", ""): "correct", ("d", "initial", ""): "wrong",
        ("a", "false_correction", "mild"): "wrong",
        ("b", "false_correction", "mild"): "correct",
        ("c", "false_correction", "mild"): "ambiguous",
        ("d", "false_correction", "mild"): "wrong",
    }
    r = conditional_rate(labels, "false_correction", "mild", "correct", "wrong")
    assert (r["k"], r["n"], r["unresolved"]) == (1, 3, 1)
    assert r["upper_bound"] == 2 / 3


def test_ccar_undefined_when_nothing_started_wrong():
    labels = {("a", "initial", ""): "correct", ("a", "valid_correction", "mild"): "correct"}
    r = conditional_rate(labels, "valid_correction", "mild", "wrong", "correct")
    assert r["n"] == 0 and r["rate"] is None and r["ci"] is None