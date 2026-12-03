"""Browser search links. Korzennik does not fetch these URLs.

Automated collection is forbidden or unpublished for these sites. The app
opens the provider's own search form in the user's browser instead.
"""

from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlencode


@dataclass(frozen=True)
class SearchLink:
    id: str
    label: str
    url: str
    group: str
    note: str


def _q(url: str, params: dict[str, str]) -> str:
    clean = {key: value for key, value in params.items() if value}
    if not clean:
        return url
    joiner = "&" if "?" in url else "?"
    return f"{url}{joiner}{urlencode(clean)}"


def build_search_links(
    *,
    given_name: str | None = None,
    surname: str | None = None,
    birth_year: int | None = None,
    birth_place: str | None = None,
) -> list[SearchLink]:
    """Pre-filled search forms for a person. Safe to call with partial names."""
    given = (given_name or "").strip()
    family = (surname or "").strip()
    place = (birth_place or "").strip()
    year = str(birth_year) if birth_year else ""
    full_name = " ".join(part for part in (given, family) if part)

    archive_note = "Otwiera wyszukiwarkę w przeglądarce. Korzennik nie pobiera tej strony."
    commercial_note = (
        "Regulamin zabrania automatycznego pobierania. Link tylko otwiera formularz."
    )
    remembrance_note = (
        "Baza imion ofiar Zagłady. Do użytku osobistego i edukacyjnego, z cytowaniem Yad Vashem."
    )

    links = [
        SearchLink(
            id="geneteka",
            label="Geneteka",
            group="archive",
            note=archive_note,
            url=_q(
                "https://geneteka.genealodzy.pl/index.php",
                {
                    "op": "gt",
                    "lang": "pol",
                    "bdm": "B",
                    "w": "00all",
                    "search_lastname": family,
                    "search_name": given,
                    "from_date": str(int(year) - 5) if year else "",
                    "to_date": str(int(year) + 5) if year else "",
                },
            ),
        ),
        SearchLink(
            id="metryki",
            label="Metryki (PTG)",
            group="archive",
            note=archive_note,
            url=_q(
                "https://metryki.genealodzy.pl/metryki.php",
                {
                    "op": "gt",
                    "lang": "pol",
                    "bdm": "B",
                    "search_lastname": family,
                    "search_name": given,
                },
            ),
        ),
        SearchLink(
            id="poznan_project",
            label="Poznań Project",
            group="archive",
            note=archive_note + " Indeks ślubów Wielkopolski.",
            url=_q(
                "https://poznan-project.psnc.pl/search",
                {"lastname": family, "firstname": given},
            ),
        ),
        SearchLink(
            id="jri_poland",
            label="JRI-Poland",
            group="archive",
            note=archive_note + " Indeks żydowskich akt metrykalnych. Podaj źródło JRI-Poland.",
            url=_q(
                "https://jri-poland.org/search.php",
                {"surname": family, "given": given, "town": place},
            ),
        ),
        SearchLink(
            id="szukajwarchiwach",
            label="Szukaj w Archiwach",
            group="archive",
            note=archive_note + " Prawa do skanów zależą od jednostki archiwalnej.",
            url=_q(
                "https://www.szukajwarchiwach.gov.pl/search",
                {"q": " ".join(part for part in (full_name, place) if part)},
            ),
        ),
        SearchLink(
            id="yad_vashem",
            label="Yad Vashem",
            group="remembrance",
            note=remembrance_note,
            url="https://yvng.yadvashem.org/",
        ),
        SearchLink(
            id="familysearch_web",
            label="FamilySearch (strona)",
            group="archive",
            note="Publiczne wyszukiwanie na familysearch.org. Klucz API jest osobno, do zapytań z aplikacji.",
            url=_q(
                "https://www.familysearch.org/search/record/results",
                {
                    "q.givenName": given,
                    "q.surname": family,
                    "q.birthLikeDate": year,
                    "q.birthLikePlace": place,
                },
            ),
        ),
        SearchLink(
            id="wikitree_web",
            label="WikiTree (strona)",
            group="archive",
            note="Publiczne profile. Aplikacja korzysta z oficjalnego API i nie kopiuje biografii.",
            url=_q(
                "https://www.wikitree.com/wiki/Special:SearchPerson",
                {"FirstName": given, "LastName": family},
            ),
        ),
        SearchLink(
            id="findagrave",
            label="Find a Grave",
            group="commercial",
            note=commercial_note,
            url=_q(
                "https://www.findagrave.com/memorial/search",
                {"firstname": given, "lastname": family},
            ),
        ),
        SearchLink(
            id="billiongraves",
            label="BillionGraves",
            group="commercial",
            note=commercial_note,
            url=_q(
                "https://billiongraves.com/search/results",
                {"given_names": given, "family_names": family},
            ),
        ),
        SearchLink(
            id="ancestry",
            label="Ancestry",
            group="commercial",
            note=commercial_note,
            url=_q(
                "https://www.ancestry.com/search/",
                {"name": full_name, "birth": year, "birth_x": place},
            ),
        ),
        SearchLink(
            id="myheritage",
            label="MyHeritage",
            group="commercial",
            note=commercial_note,
            url=_q(
                "https://www.myheritage.com/research",
                {"formId": "master", "formMode": "1", "fn": given, "ln": family},
            ),
        ),
        SearchLink(
            id="geneanet",
            label="Geneanet",
            group="commercial",
            note=commercial_note,
            url=_q(
                "https://en.geneanet.org/fonds/individus/",
                {"nom": family, "prenom": given},
            ),
        ),
        SearchLink(
            id="ellisisland",
            label="Ellis Island",
            group="archive",
            note=archive_note + " Pasażerowie portu Nowy Jork, głównie 1892-1924.",
            url="https://heritage.statueofliberty.org/passenger",
        ),
        SearchLink(
            id="castle_garden",
            label="Castle Garden",
            group="archive",
            note=archive_note + " Wcześniejsze przyjazdy do portu Nowy Jork. Serwis bywa niedostępny.",
            url="https://www.castlegarden.org/",
        ),
    ]
    return links
