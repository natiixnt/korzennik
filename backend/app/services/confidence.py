"""Confidence scoring for genealogical record matching.

Missing facts are omitted and the score is scaled by how much of the
identity was actually compared. A shared surname and given name with no
dates is a lead, not a confirmed match. A conflicting surname cannot be
rescued by a shared year and place.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..matching.date_parser import ParsedDate, parse_date, score_dates
from ..matching.engine import match_given_names, match_surnames
from ..matching.places import places_match

# Identity weights. They do not have to sum to 1; coverage divides by the sum.
WEIGHTS = {
    "surname": 0.30,
    "given_name": 0.22,
    "birth_year": 0.18,
    "birth_place": 0.14,
    "father_name": 0.08,
    "mother_name": 0.08,
}

IDENTITY_WEIGHT_SUM = sum(WEIGHTS.values())

SOURCE_RELIABILITY = {
    "familysearch": 1.0,
    "wikitree": 0.8,
    "sample": 0.5,
    "geneteka": 0.9,
    "metryki": 0.9,
    "poznan_project": 0.9,
    "jri_poland": 0.9,
    "szukajwarchiwach": 0.85,
}

RECORD_TYPE_MULTIPLIER = {
    "birth": 1.0,
    "marriage": 0.95,
    "death": 0.90,
    "baptism": 0.95,
    "census": 0.75,
    "grave": 0.70,
    "immigration": 0.80,
    "emigration": 0.80,
    "military": 0.80,
    "tree": 0.60,
    "index": 0.85,
}


@dataclass
class PersonData:
    """Simplified person data for scoring."""
    given_name: str | None = None
    surname: str | None = None
    birth_year: int | None = None
    birth_date_text: str | None = None
    birth_place: str | None = None
    death_year: int | None = None
    death_date_text: str | None = None
    death_place: str | None = None
    father_given_name: str | None = None
    mother_given_name: str | None = None
    record_type: str | None = None


def _has_date(person: PersonData) -> bool:
    return bool(person.birth_year or person.birth_date_text)


def compute_confidence(
    known: PersonData,
    candidate: PersonData,
    source_name: str,
) -> tuple[float, dict]:
    """Compute a 0..1 score and a breakdown.

    A factor is compared only when both sides have it, except the two names:
    a record that drops the surname or the given name is penalised, because
    those are the fields a useful hit has to carry.
    """
    breakdown: dict = {}
    compared: list[tuple[float, float]] = []

    def add(key: str, score: float, active: bool) -> None:
        if not active:
            breakdown[key] = None
            return
        breakdown[key] = round(score, 3)
        compared.append((score, WEIGHTS[key]))

    surname_score = match_surnames(known.surname or "", candidate.surname or "")
    add("surname", surname_score, bool(known.surname or candidate.surname))

    given_score = match_given_names(known.given_name or "", candidate.given_name or "")
    add("given_name", given_score, bool(known.given_name or candidate.given_name))

    if _has_date(known) and _has_date(candidate):
        date_a = parse_date(known.birth_date_text) if known.birth_date_text else ParsedDate(year=known.birth_year)
        date_b = parse_date(candidate.birth_date_text) if candidate.birth_date_text else ParsedDate(year=candidate.birth_year)
        add("birth_year", score_dates(date_a, date_b), True)
    else:
        breakdown["birth_year"] = None

    if known.birth_place and candidate.birth_place:
        add("birth_place", places_match(known.birth_place, candidate.birth_place), True)
    else:
        breakdown["birth_place"] = None

    if known.father_given_name and candidate.father_given_name:
        add(
            "father_name",
            match_given_names(known.father_given_name, candidate.father_given_name),
            True,
        )
    else:
        breakdown["father_name"] = None

    if known.mother_given_name and candidate.mother_given_name:
        add(
            "mother_name",
            match_given_names(known.mother_given_name, candidate.mother_given_name),
            True,
        )
    else:
        breakdown["mother_name"] = None

    base_reliability = SOURCE_RELIABILITY.get(source_name, 0.7)
    record_multiplier = RECORD_TYPE_MULTIPLIER.get(candidate.record_type or "", 0.85)
    reliability = base_reliability * record_multiplier
    breakdown["source_reliability"] = round(reliability, 3)
    breakdown["record_type"] = candidate.record_type or "unknown"

    if not compared:
        breakdown["total"] = 0.0
        breakdown["coverage"] = 0.0
        return 0.0, breakdown

    weight_sum = sum(weight for _, weight in compared)
    identity = sum(score * weight for score, weight in compared) / weight_sum
    coverage = weight_sum / IDENTITY_WEIGHT_SUM
    # Full evidence keeps the identity score. Thin evidence is pulled down so
    # a bare name match stays under the auto-confirm threshold.
    total = identity * (0.35 + 0.65 * coverage)

    # A different surname is a different person, even when the year and parish agree.
    if known.surname and candidate.surname and surname_score < 0.5:
        total = min(total, 0.34)

    total = max(0.0, min(1.0, total))
    breakdown["coverage"] = round(coverage, 3)
    breakdown["total"] = round(total, 3)
    return total, breakdown
