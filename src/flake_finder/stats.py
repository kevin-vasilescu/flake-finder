"""Pure statistical helpers. All math is standard-library only."""
import math
from datetime import date, timedelta
from typing import Optional, Sequence, Set
from statistics import NormalDist

def wilson_interval(k: int, n: int, z: float) -> Optional[tuple]:
    """Wilson score interval for a proportion. Returns None when n == 0."""
    if n == 0:
        return None
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))

def reruns_needed(p: float, confidence: float) -> int:
    """Consecutive clean reruns needed to trust a fix at the given confidence."""
    if not (0 < p < 1):
        raise ValueError("p must be in (0, 1)")
    if not (0 < confidence < 1):
        raise ValueError("confidence must be in (0, 1)")
    return math.ceil(round(math.log(1 - confidence) / math.log(1 - p), 9))

def red_probability(p: float, attempts: int) -> float:
    """Probability a test is red after `attempts` attempts."""
    return p ** attempts

def suite_green_probability(rates: Sequence[float], attempts: int) -> float:
    """Probability the whole suite is green given per-test failure rates."""
    result = 1.0
    for p in rates:
        result *= 1 - p ** attempts
    return result

def jaccard(a: Set, b: Set) -> Optional[float]:
    """Jaccard similarity. None when the union is empty."""
    union = a | b
    if not union:
        return None
    return len(a & b) / len(union)

def week_start(d: date) -> date:
    """The Monday on or before the given date."""
    return d - timedelta(days=d.weekday())

def z_for(confidence: float) -> float:
    """Two-sided z-score for a confidence level."""
    return NormalDist().inv_cdf(1 - (1 - confidence) / 2)
