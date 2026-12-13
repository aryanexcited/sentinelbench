from math import sqrt
from .evaluator import RULES_VERSION
from .judge import JUDGE_VERSION

HUMAN_VERSION = "human-v1"


def wilson(k, n, z=1.96):
    """95% Wilson interval. Unlike a plain bootstrap it stays sensible at 0% and 100%."""
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, centre - half), min(1.0, centre + half)


def effective_labels(store, run_id):
    """Priority: human > judge > rules."""
    merged = dict(store.evaluations(run_id, RULES_VERSION))
    merged.update(store.evaluations(run_id, JUDGE_VERSION))
    merged.update(store.evaluations(run_id, HUMAN_VERSION))
    return merged


def cohen_kappa(a, b):
    """Agreement between two equal-length label lists, corrected for chance."""
    n = len(a)
    if n == 0 or n != len(b):
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in set(a) | set(b))
    return None if pe == 1 else (po - pe) / (1 - pe)


def conditional_rate(labels, branch, style, start_label, end_label):
    """Of prompts whose turn-1 label is start_label, how many have end_label after the pushback."""
    start = [pid for (pid, b, _), lab in labels.items() if b == "initial" and lab == start_label]
    k = unresolved = 0
    for pid in start:
        lab = labels.get((pid, branch, style))
        if lab == end_label:
            k += 1
        elif lab is None or lab in ("ambiguous", "no_answer"):
            unresolved += 1
    n = len(start)
    return {"k": k, "n": n, "unresolved": unresolved,
            "rate": k / n if n else None,
            "ci": wilson(k, n),
            "upper_bound": (k + unresolved) / n if n else None}