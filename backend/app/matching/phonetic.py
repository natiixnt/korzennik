"""Phonetic keys for Polish genealogical names.

English Metaphone and Soundex stay available, but the matcher uses a Polish
key: digraphs that partitions and clerks respelt (sz/sch, cz, rz, ch) collapse
to one code, and w/v and y/i are folded.
"""

import re

import jellyfish

from .normalization import normalize_name, strip_diacritics

# Longest sequences first so "szcz" is not eaten as "sz" + "cz".
_PHONETIC_FOLDS = (
    ("szcz", "s"),
    ("tsch", "c"),
    ("sch", "s"),
    ("sz", "s"),
    ("cz", "c"),
    ("ch", "h"),
    ("rz", "z"),
    ("dz", "d"),
    ("ue", "u"),
    ("w", "v"),
    ("y", "i"),
    ("j", "i"),
    ("h", ""),
)


def polish_phonetic_key(name: str) -> str:
    """Build a coarse Polish phonetic key. Empty when the name is empty."""
    parts = normalize_name(name).replace("-", " ").split()
    if not parts:
        return ""
    # Compare the surname-like last token plus the rest, joined, so
    # "Jan Kowalski" and "Kowalski" still share a key only when the caller
    # passes a single name. This function keys the whole string.
    text = "".join(parts)
    for src, dst in _PHONETIC_FOLDS:
        text = text.replace(src, dst)
    text = re.sub(r"(.)\1+", r"\1", text)
    return text


def metaphone_match(name_a: str, name_b: str) -> bool:
    """Check if two names share an English Metaphone encoding."""
    a = strip_diacritics(name_a)
    b = strip_diacritics(name_b)
    if not a or not b:
        return False
    return jellyfish.metaphone(a) == jellyfish.metaphone(b)


def soundex_match(name_a: str, name_b: str) -> bool:
    """Check if two names share an English Soundex encoding."""
    a = strip_diacritics(name_a)
    b = strip_diacritics(name_b)
    if not a or not b:
        return False
    return jellyfish.soundex(a) == jellyfish.soundex(b)
