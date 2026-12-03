# Korzennik

Local genealogy workspace for Polish families. You build a tree, compare names the way parish books actually spell them, and open the right catalogue in your browser.

Korzennik queries two official APIs (FamilySearch, when you add a key, and WikiTree) plus a small fictional index that shows the matcher offline. It does not scrape Ancestry, MyHeritage, Find a Grave, Geneteka, or the other sites listed below. Those open as normal search links.

![Family tree of the sample Wiśniewski family](docs/screenshots/tree.png)

## Quick start

```bash
make install
make backend    # http://127.0.0.1:8000
make frontend   # http://127.0.0.1:5173
```

On the empty tree, choose **Wczytaj przykładową rodzinę**. That loads eight invented people across four generations. Open Jan Wiśniewski and run a search to see Latin (`Joannes`), German place names (`Krakau`), and feminine surnames (`Wiśniewska`) scored against him.

Without Make:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload

cd frontend
npm install
npm run dev
```

Copy `.env.example` to `backend/.env` if you have a FamilySearch app key:

```
KORZENNIK_FAMILYSEARCH_APP_KEY=your_key_here
```

Register at [developers.familysearch.org](https://developers.familysearch.org/). The rest of the app works without it. The SQLite file (`backend/korzennik.db`) and its `-wal` / `-shm` sidecars stay on your machine.

`make test` runs the backend tests.

## What the matcher does

The useful part is local. Records from partitioned Poland rarely agree on spelling.

- Diacritics fold (`Wiśniewski` = `Wisniewski`, `Łukasz` = `Lukasz`).
- Adjective surnames agree across gender and case (`Kowalski`, `Kowalska`, `Kowalskiego`, `Wiśniewskiej`).
- Noun surnames agree with the genitive and with married forms (`Nowak`, `Nowaka`, `Nowakowa`, `Nowakówna`). `Kalina` is left alone.
- Hyphenated surnames match either part (`Kowalska-Nowak`).
- Historical spellings fold one step (`Szmidt` / `Schmidt`, `Müller` / `Mueller`).
- Given names cover Latin church forms (`Joannes` / `Jan`), diminutives (`Kasia` / `Katarzyna`), a short list of Yiddish equivalents (`Szmul` / `Samuel`), and inflected forms (`Jana`).
- A second given name does not hide the first (`Jan Paweł` / `Jan`).
- Places use the old German and Yiddish names (`Krakau`, `Lemberg`, `Breslau`).

Confidence uses only the facts both sides actually have, then scales the score by how complete that comparison was. A shared name with no date stays under the 75% auto-confirm line. A different surname cannot be rescued by the same year and parish.

## Search

![Scored matches for Jan Wiśniewski, including a Latin baptism](docs/screenshots/search.png)

| What runs inside the app | How |
| --- | --- |
| FamilySearch | Official API. Needs `KORZENNIK_FAMILYSEARCH_APP_KEY`. Data from the API is for the end user's personal, non-commercial use under the [FamilySearch Solutions Program agreement](https://www.familysearch.org/developers/). |
| WikiTree | Official public API, `appId=Korzennik`, public profiles only. Biographies are not requested. [App policies](https://www.wikitree.com/wiki/Help:App_Policies): attribute WikiTree, stay inside the rate limit, do not republish biographies. |
| Przykładowy indeks | Eight fictional rows shipped with the app. Labelled as such in the UI. Used so the matcher can be demoed with no network. Auto-discovery ignores it. |

Everything else is a link that opens the provider's own form. Korzennik does not download those pages.

| Link | Why it is not queried from the server |
| --- | --- |
| Geneteka, Metryki (PTG) | Volunteer indexes of the Polish Genealogical Society. No public API. Cite Geneteka or Metryki when you use a hit. |
| Poznań Project | Greater Poland marriage index hosted with PSNC. No API used here. Cite the project. |
| JRI-Poland | Jewish vital-record index. Cite JRI-Poland. Not a bulk feed. |
| Szukaj w Archiwach | Polish State Archives catalogue. Reuse of a scan depends on that archival unit. |
| Yad Vashem | Central Database of Shoah Victims' Names. Personal and educational use, with citation. The app does not copy name records. |
| Ellis Island, Castle Garden | Passenger-search sites. Castle Garden is often offline. |
| Ancestry, Find a Grave | [Ancestry terms](https://www.ancestry.com/c/legal/termsandconditions) (Find a Grave is included) forbid automated or programmatic access beyond ordinary human use. |
| MyHeritage | [Terms](https://www.myheritage.com/terms-and-conditions) forbid spiders, scripts, and automated collection. |
| BillionGraves | [API terms](https://api.billiongraves.com/terms-of-use) forbid high-volume automated access. The partner API is not used. |
| Geneanet | Automated collection is outside their terms. Link only. |

Terms change. Read the current page before you rely on a link. Confirming a match only stores what you accepted in your local SQLite file, with a link back when the source has one.

Auto-discovery walks the people already in your tree, asks WikiTree and FamilySearch, and may attach a parent when the score is at least 75%. It will not invent a ten-generation tree out of scraped indexes.

## Tree

The canvas is React Flow. Drag the background to pan, scroll to zoom, click a person for the profile, right-click a person or a line to add or delete. GEDCOM import and export stay under `/api/gedcom`.

![Profile of Jan Wiśniewski, with parents, spouse, and children](docs/screenshots/profile.png)

## Tests

```bash
cd backend && pytest
```

The suite covers diacritics, declension, marital forms, Latin and Yiddish given names, confidence on thin evidence, the demo seed, and the rule that live search is only FamilySearch, WikiTree, and the sample index. GitHub Actions runs those tests and a TypeScript check.

## License

MIT. Copyright 2026 Natalia Szczepanik. See [LICENSE](LICENSE).
