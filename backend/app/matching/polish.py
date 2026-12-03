"""Polish-specific name variant generation and matching rules.

Handles gender, grammatical case, marital forms, Latin and Yiddish
equivalents, diminutives, and historical spellings used in partitioned Poland.
"""

from __future__ import annotations

from .normalization import name_parts, normalize_name

# Longest suffix first. Applied only when the remaining stem has at least
# three letters. Suffixes of three letters or fewer also require a consonant
# immediately before them, so "Kalina" is not treated as a feminine -na.
_CASE_ENDINGS: tuple[str, ...] = (
    "owskiego", "owskiej", "owskiemu", "owskimi", "owskich", "owskim",
    "owskiego", "owskie", "owscy", "owska", "owski",
    "skiego", "skiej", "skiemu", "skimi", "skich", "skim", "skie", "scy", "ska", "ski",
    "ckiego", "ckiej", "ckiemu", "ckimi", "ckich", "ckim", "ckie", "ccy", "cka", "cki",
    "dzkiego", "dzkiej", "dzkiemu", "dzkimi", "dzkich", "dzkim", "dzkie", "dzcy", "dzka", "dzki",
    "nego", "nej", "nemu", "nymi", "nych", "nym", "ne", "na", "ny",
    "wego", "wej", "wemu", "wymi", "wych", "wym", "we", "wa", "wy",
    "owna", "anka", "owa",
)

_VOWELS = set("aeiouy")

# Longer suffixes must win. "Nowakówna" ends in both "-owna" and "-na".
_CASE_ENDINGS = tuple(sorted(set(_CASE_ENDINGS), key=len, reverse=True))

# Historical clerk spellings. Each pair is applied once, not chained, so the
# variant set stays small and predictable.
_SPELLING_SWAPS = (
    ("sz", "sch"),
    ("sch", "sz"),
    ("cz", "tsch"),
    ("tsch", "cz"),
    ("rz", "rs"),
    ("rs", "rz"),
    ("w", "v"),
    ("v", "w"),
    ("ck", "k"),
)

# Latin church-record given names -> Polish
LATIN_TO_POLISH_GIVEN = {
    "joannes": "jan",
    "johannes": "jan",
    "ioannes": "jan",
    "johann": "jan",
    "hans": "jan",
    "josephus": "jozef",
    "joseph": "jozef",
    "josef": "jozef",
    "stanislaus": "stanislaw",
    "andreas": "andrzej",
    "antonius": "antoni",
    "franciscus": "franciszek",
    "jacobus": "jakub",
    "michael": "michal",
    "nicolaus": "mikolaj",
    "petrus": "piotr",
    "paulus": "pawel",
    "thomas": "tomasz",
    "mathias": "maciej",
    "simon": "szymon",
    "bartholomaeus": "bartlomiej",
    "laurentius": "wawrzyniec",
    "valentinus": "walenty",
    "casimirus": "kazimierz",
    "adalbertus": "wojciech",
    "albertus": "wojciech",
    "gregorius": "grzegorz",
    "martinus": "marcin",
    "catharina": "katarzyna",
    "katharina": "katarzyna",
    "katarina": "katarzyna",
    "maria": "maria",
    "anna": "anna",
    "helena": "helena",
    "elisabeth": "elzbieta",
    "elisabetha": "elzbieta",
    "dorothea": "dorota",
    "margaretha": "malgorzata",
    "sophia": "zofia",
    "agatha": "agata",
    "agnes": "agnieszka",
    "barbara": "barbara",
    "christina": "krystyna",
    "eva": "ewa",
    "lucia": "lucja",
    "magdalena": "magdalena",
    "rosalia": "rozalia",
    "theresia": "teresa",
    "veronica": "weronika",
}

POLISH_TO_LATIN_GIVEN: dict[str, list[str]] = {}
for _lat, _pol in LATIN_TO_POLISH_GIVEN.items():
    POLISH_TO_LATIN_GIVEN.setdefault(_pol, []).append(_lat)

# Names that share an identity in Polish-Jewish records but are not diminutives.
_GIVEN_EQUIVALENTS: dict[str, tuple[str, ...]] = {
    "szmul": ("samuel", "szmuel"),
    "szmuel": ("samuel", "szmul"),
    "samuel": ("szmul", "szmuel"),
    "sura": ("sara", "sarah"),
    "sara": ("sura", "sarah"),
    "sarah": ("sara", "sura"),
    "rywka": ("ryfka", "rebeka", "rebecca"),
    "ryfka": ("rywka", "rebeka", "rebecca"),
    "rebeka": ("rywka", "ryfka", "rebecca"),
    "rebecca": ("rebeka", "rywka", "ryfka"),
    "moszek": ("mojzesz", "mosze", "moses"),
    "mojzesz": ("moszek", "mosze", "moses"),
    "mosze": ("moszek", "mojzesz", "moses"),
    "moses": ("mojzesz", "moszek", "mosze"),
    "lejb": ("leib",),
    "leib": ("lejb",),
    "awram": ("abraham", "abram"),
    "abram": ("abraham", "awram"),
    "abraham": ("awram", "abram"),
    "srul": ("izrael", "israel"),
    "izrael": ("srul", "israel"),
    "israel": ("izrael", "srul"),
}

_DIMINUTIVES: dict[str, list[str]] = {
    "jan": ["janek", "jas", "jasiek", "jasio"],
    "jozef": ["jozek", "jozio", "josek"],
    "stanislaw": ["staszek", "stas", "stasiek"],
    "andrzej": ["jedrzej", "jedrek"],
    "franciszek": ["franek", "franio"],
    "michal": ["michalek", "misiek"],
    "piotr": ["piotrek", "piotrus"],
    "tomasz": ["tomek", "tomus"],
    "wojciech": ["wojtek", "wojtas"],
    "kazimierz": ["kazik", "kazek"],
    "katarzyna": ["kasia", "kasienka"],
    "maria": ["marysia", "marynia", "mania"],
    "anna": ["ania", "anka", "anusia", "hanna"],
    "zofia": ["zosia", "zosienka"],
    "malgorzata": ["gosia", "gosienka"],
    "elzbieta": ["ela", "elzunia"],
    "magdalena": ["magda", "madzia"],
    "krystyna": ["krysia", "krysienka"],
    "barbara": ["basia", "basienka"],
    "teresa": ["terenia", "tereska"],
}

# Given-name case endings, longest first: Jana, Janem, Janowi, Janie.
_GIVEN_INFLECTIONS = ("owi", "em", "ie", "a", "y")


def _consonant_before(text: str, ending: str) -> bool:
    idx = len(text) - len(ending) - 1
    if idx < 0:
        return False
    return text[idx] not in _VOWELS


def _strip_surname_ending(form: str) -> str:
    """Remove one grammatical, gender, or marital suffix."""
    for ending in _CASE_ENDINGS:
        if not form.endswith(ending):
            continue
        stem = form[: -len(ending)]
        if len(stem) < 3:
            continue
        if len(ending) <= 3 and not _consonant_before(form, ending):
            continue
        return stem
    return form


def spelling_variants(form: str) -> set[str]:
    """One-step historical spelling variants of an already normalized form."""
    variants = {form}
    if not form:
        return variants
    for src, dst in _SPELLING_SWAPS:
        if src in form:
            variants.add(form.replace(src, dst))
    if form.endswith("ow") and len(form) > 4:
        variants.add(form[:-2] + "au")
    if form.endswith("au") and len(form) > 4:
        variants.add(form[:-2] + "ow")
    if "ue" in form:
        variants.add(form.replace("ue", "u"))
    return {v for v in variants if v}


def surname_stems(surname: str) -> set[str]:
    """Stems that should compare equal across case, gender, and spelling."""
    stems: set[str] = set()
    for part in name_parts(surname):
        for form in spelling_variants(part):
            stripped = _strip_surname_ending(form)
            stems.add(stripped)
            # Masculine genitive -a (Nowaka) when no other suffix applied.
            if form.endswith("a") and stripped == form and len(form) > 4:
                genitive = form[:-1]
                if genitive[-1] not in _VOWELS:
                    stems.add(_strip_surname_ending(genitive))
    return {s for s in stems if len(s) >= 3}


def generate_surname_variants(surname: str) -> set[str]:
    """Normalized forms and stems for a surname, including each hyphen part."""
    if not surname:
        return set()
    variants: set[str] = set()
    for part in name_parts(surname):
        variants |= spelling_variants(part)
        variants |= surname_stems(part)
    return variants


def generate_given_name_variants(given_name: str) -> set[str]:
    """Variants of each token: Latin, diminutives, Yiddish, and case endings."""
    if not given_name:
        return set()

    variants: set[str] = set()
    for token in name_parts(given_name):
        variants |= _variants_for_given_token(token)
    return variants


def _variants_for_given_token(base: str) -> set[str]:
    variants = {base}
    queue = [base]
    seen = {base}

    while queue:
        current = queue.pop()
        related: list[str] = []
        if current in LATIN_TO_POLISH_GIVEN:
            related.append(LATIN_TO_POLISH_GIVEN[current])
        related.extend(POLISH_TO_LATIN_GIVEN.get(current, []))
        related.extend(_DIMINUTIVES.get(current, []))
        related.extend(_GIVEN_EQUIVALENTS.get(current, ()))

        for formal, dims in _DIMINUTIVES.items():
            if current in dims:
                related.append(formal)
                related.extend(dims)

        # Genitive / instrumental / locative of a bare name (Jana, Janem, Janie).
        for ending in _GIVEN_INFLECTIONS:
            if (
                current.endswith(ending)
                and len(current) - len(ending) >= 3
                and _consonant_before(current, ending)
            ):
                related.append(current[: -len(ending)])

        for item in related:
            if item and item not in seen:
                seen.add(item)
                variants.add(item)
                queue.append(item)

    return variants


def _tokens_share_variant(left: str, right: str) -> bool:
    if left == right:
        return True
    return bool(_variants_for_given_token(left) & _variants_for_given_token(right))


def match_surname_score(name_a: str, name_b: str) -> float:
    """Score two surnames with Polish morphology. 0.0 when no rule applies."""
    if not name_a or not name_b:
        return 0.0

    parts_a = name_parts(name_a)
    parts_b = name_parts(name_b)
    if not parts_a or not parts_b:
        return 0.0

    if parts_a == parts_b:
        return 1.0

    best = 0.0
    stems_a = surname_stems(name_a)
    stems_b = surname_stems(name_b)
    if stems_a & stems_b:
        best = max(best, 0.93)

    forms_a: set[str] = set()
    forms_b: set[str] = set()
    for part in parts_a:
        forms_a |= spelling_variants(part)
    for part in parts_b:
        forms_b |= spelling_variants(part)
    if forms_a & forms_b:
        best = max(best, 0.88)

    return best


def infer_base_surname(married_surname: str) -> str | None:
    """Recover a base or masculine surname from a feminine or married form.

    "Nowakowa" -> "nowak", "Kowalska" -> "kowalski", "Nowakówna" -> "nowak".
    Returns None when the name does not look inflected.
    """
    if not married_surname:
        return None

    base = normalize_name(married_surname)
    if "-" in base:
        base = base.split("-")[-1]

    for suffix, replacement in (
        ("owna", ""),
        ("anka", ""),
        ("owa", ""),
    ):
        if base.endswith(suffix) and len(base) - len(suffix) >= 3 and _consonant_before(base, suffix):
            return base[: -len(suffix)] + replacement

    for fem, masc in (
        ("skiej", "ski"),
        ("skiego", "ski"),
        ("ckiej", "cki"),
        ("ckiego", "cki"),
        ("dzkiej", "dzki"),
        ("dzkiego", "dzki"),
        ("ska", "ski"),
        ("cka", "cki"),
        ("dzka", "dzki"),
    ):
        if base.endswith(fem) and len(base) - len(fem) >= 3:
            return base[: -len(fem)] + masc

    for fem, masc in (("na", "ny"), ("wa", "wy")):
        if (
            base.endswith(fem)
            and len(base) - len(fem) >= 3
            and _consonant_before(base, fem)
        ):
            return base[: -len(fem)] + masc

    return None


def match_given_name_score(name_a: str, name_b: str) -> float:
    """Score two given names, including multi-name and inflected forms."""
    if not name_a or not name_b:
        return 0.0

    tokens_a = name_parts(name_a)
    tokens_b = name_parts(name_b)
    if not tokens_a or not tokens_b:
        return 0.0

    if tokens_a == tokens_b:
        return 1.0

    shorter, longer = (tokens_a, tokens_b) if len(tokens_a) <= len(tokens_b) else (tokens_b, tokens_a)
    matched = 0
    used: set[int] = set()
    for token in shorter:
        for idx, other in enumerate(longer):
            if idx in used:
                continue
            if _tokens_share_variant(token, other):
                used.add(idx)
                matched += 1
                break

    if matched == 0:
        return 0.0
    if matched == len(shorter) and len(shorter) == len(longer):
        return 0.9
    if matched == len(shorter):
        # "Jan" inside "Jan Paweł", or a Latin token beside an unmatched extra name.
        return 0.86
    if matched:
        return 0.7
    return 0.0
