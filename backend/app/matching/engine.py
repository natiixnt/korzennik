"""Composite name matching: Polish morphology, then a Polish phonetic key, then fuzzy similarity."""

from .phonetic import polish_phonetic_key
from .polish import match_given_name_score, match_surname_score
from .similarity import jaro_winkler


def match_surnames(name_a: str, name_b: str) -> float:
    """Match two surnames. Polish rules win; phonetics and Jaro-Winkler only fill gaps.

    Returns 0.0 to 1.0.
    """
    if not name_a or not name_b:
        return 0.0

    polish_score = match_surname_score(name_a, name_b)
    if polish_score >= 0.8:
        return polish_score

    key_a = polish_phonetic_key(name_a)
    key_b = polish_phonetic_key(name_b)
    jw = jaro_winkler(name_a, name_b)
    if key_a and key_a == key_b and len(key_a) >= 4 and jw >= 0.84:
        return max(polish_score, 0.72)

    # A near-identical string that no morphological rule claimed (one-letter clerk error).
    if jw >= 0.96:
        return round(jw * 0.8, 4)

    return polish_score


def match_given_names(name_a: str, name_b: str) -> float:
    """Match two given names. Same cascade as surnames."""
    if not name_a or not name_b:
        return 0.0

    polish_score = match_given_name_score(name_a, name_b)
    if polish_score >= 0.8:
        return polish_score

    key_a = polish_phonetic_key(name_a)
    key_b = polish_phonetic_key(name_b)
    jw = jaro_winkler(name_a, name_b)
    if key_a and key_a == key_b and len(key_a) >= 4 and jw >= 0.84:
        return max(polish_score, 0.72)

    if jw >= 0.96:
        return round(jw * 0.8, 4)

    return polish_score
