"""Confidence drops thin or contradictory evidence instead of averaging zeros."""

from app.services.confidence import PersonData, compute_confidence


def _jan() -> PersonData:
    return PersonData(
        given_name="Jan",
        surname="Wiśniewski",
        birth_year=1888,
        birth_date_text="1888-01-15",
        birth_place="Kraków",
        father_given_name="Józef",
        mother_given_name="Katarzyna",
    )


def test_latin_church_record_scores_high():
    candidate = PersonData(
        given_name="Joannes",
        surname="Wisniewski",
        birth_year=1888,
        birth_date_text="15 stycznia 1888",
        birth_place="Kraków",
        father_given_name="Josephus",
        mother_given_name="Catharina",
        record_type="baptism",
    )
    score, breakdown = compute_confidence(_jan(), candidate, "sample")
    assert score >= 0.8
    assert breakdown["surname"] >= 0.9
    assert breakdown["given_name"] >= 0.85
    assert breakdown["birth_place"] == 1.0


def test_german_place_name_still_matches():
    candidate = PersonData(
        given_name="Jan",
        surname="Wiśniewski",
        birth_year=1889,
        birth_date_text="abt 1889",
        birth_place="Krakau",
        record_type="birth",
    )
    score, breakdown = compute_confidence(_jan(), candidate, "sample")
    assert breakdown["birth_place"] == 1.0
    assert score >= 0.7


def test_missing_parents_do_not_zero_a_good_record():
    candidate = PersonData(
        given_name="Jan",
        surname="Wiśniewski",
        birth_year=1888,
        birth_place="Kraków",
        record_type="birth",
    )
    score, breakdown = compute_confidence(_jan(), candidate, "sample")
    assert breakdown["father_name"] is None
    assert breakdown["mother_name"] is None
    assert score >= 0.75


def test_name_only_stays_under_auto_confirm():
    known = PersonData(given_name="Jan", surname="Wiśniewski")
    candidate = PersonData(given_name="Jan", surname="Wiśniewski", record_type="tree")
    score, _ = compute_confidence(known, candidate, "wikitree")
    assert 0.4 <= score < 0.75


def test_same_year_and_place_cannot_save_a_different_surname():
    candidate = PersonData(
        given_name="Jan",
        surname="Nowak",
        birth_year=1888,
        birth_place="Kraków",
        record_type="birth",
    )
    score, _ = compute_confidence(_jan(), candidate, "sample")
    assert score < 0.4


def test_feminine_surname_of_the_same_family_still_matches():
    candidate = PersonData(
        given_name="Anna",
        surname="Wiśniewska",
        birth_year=1918,
        birth_place="Kraków",
        father_given_name="Jan",
        record_type="birth",
    )
    known = PersonData(
        given_name="Anna",
        surname="Wiśniewski",
        birth_year=1918,
        birth_place="Kraków",
        father_given_name="Jan",
    )
    score, breakdown = compute_confidence(known, candidate, "sample")
    assert breakdown["surname"] >= 0.9
    assert score >= 0.8
