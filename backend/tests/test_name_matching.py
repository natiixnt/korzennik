"""Polish name matching: diacritics, case, gender, spelling, given names."""

from app.matching.engine import match_given_names, match_surnames
from app.matching.normalization import normalize_name
from app.matching.phonetic import polish_phonetic_key
from app.matching.polish import (
    generate_given_name_variants,
    infer_base_surname,
    match_given_name_score,
    match_surname_score,
    surname_stems,
)


def test_diacritics_compare_equal():
    assert normalize_name("Wiśniewski") == "wisniewski"
    assert normalize_name("Łukasz Żółć") == "lukasz zolc"
    assert match_surname_score("Wiśniewski", "Wisniewski") == 1.0
    assert match_given_name_score("Łukasz", "Lukasz") == 1.0


def test_hyphenated_surname_keeps_parts():
    assert normalize_name("Kowalska-Nowak") == "kowalska-nowak"
    assert match_surname_score("Kowalska-Nowak", "Nowak") >= 0.9
    assert match_surname_score("Kowalska-Nowak", "Kowalski") >= 0.9


def test_adjective_gender_and_case():
    assert match_surname_score("Kowalski", "Kowalska") >= 0.9
    assert match_surname_score("Wiśniewski", "Wiśniewskiej") >= 0.9
    assert match_surname_score("Kowalski", "Kowalskiego") >= 0.9
    assert "kowal" in surname_stems("Kowalskiego")
    assert infer_base_surname("Kowalska") == "kowalski"
    assert infer_base_surname("Wiśniewskiej") == "wisniewski"


def test_noun_genitive_and_marital_forms():
    assert match_surname_score("Nowak", "Nowaka") >= 0.9
    assert match_surname_score("Nowak", "Nowakowa") >= 0.9
    assert match_surname_score("Nowak", "Nowakówna") >= 0.9
    assert infer_base_surname("Nowakowa") == "nowak"
    assert infer_base_surname("Nowakówna") == "nowak"


def test_kalina_is_not_stripped_to_a_stub():
    assert infer_base_surname("Kalina") is None
    assert "kal" not in surname_stems("Kalina")


def test_historical_spelling():
    assert match_surname_score("Szmidt", "Schmidt") >= 0.85
    assert polish_phonetic_key("Szmidt") == polish_phonetic_key("Schmidt")
    assert match_surname_score("Müller", "Mueller") >= 0.8


def test_unrelated_surnames_do_not_match():
    assert match_surname_score("Kowalski", "Nowak") == 0.0
    assert match_surnames("Kowalski", "Nowak") < 0.5
    assert match_surnames("", "Kowalski") == 0.0


def test_latin_diminutive_and_inflected_given_names():
    assert match_given_name_score("Jan", "Joannes") >= 0.85
    assert match_given_name_score("Stanisław", "Stanislaus") >= 0.85
    assert match_given_name_score("Katarzyna", "Kasia") >= 0.85
    assert match_given_name_score("Jan", "Jana") >= 0.85
    assert match_given_name_score("Józef", "Josephus") >= 0.85
    assert "jan" in generate_given_name_variants("Joannes")
    assert "katarzyna" in generate_given_name_variants("Kasia")


def test_multi_given_name_matches_the_shared_token():
    assert match_given_name_score("Jan Paweł", "Jan") >= 0.85
    assert match_given_names("Jan Paweł", "Joannes") >= 0.85


def test_different_given_names_do_not_match():
    assert match_given_name_score("Jan", "Anna") == 0.0
    assert match_given_names("Piotr", "Katarzyna") < 0.5


def test_yiddish_equivalents():
    assert match_given_name_score("Szmul", "Samuel") >= 0.85
    assert match_given_name_score("Rywka", "Rebecca") >= 0.85
