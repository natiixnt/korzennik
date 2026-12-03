"""Search stays on allowed clients: official APIs, the sample index, and browser links."""

from app.services.search_orchestrator import LIVE_SOURCES, SOURCES
from app.sources.links import build_search_links
from app.sources.sample_index import SampleIndexSource


def test_live_search_does_not_scrape():
    assert set(SOURCES) == {"familysearch", "wikitree", "sample"}
    assert set(LIVE_SOURCES) == {"familysearch", "wikitree"}


def test_sample_index_finds_spelling_variants():
    import asyncio

    source = SampleIndexSource()
    hits = asyncio.run(source.search_person(given_name="Jan", surname="Wiśniewski"))
    surnames = {hit.surname for hit in hits}
    assert "Wisniewski" in surnames
    assert "Wiśniewska" in surnames
    assert "Nowak" not in surnames


def test_manual_links_encode_the_name_and_do_not_call_out():
    links = build_search_links(given_name="Jan", surname="Wiśniewski", birth_year=1888, birth_place="Kraków")
    by_id = {link.id: link for link in links}
    assert "Wi%C5%9Bniewski" in by_id["geneteka"].url or "Wisniewski" in by_id["geneteka"].url
    assert "search_lastname=" in by_id["geneteka"].url
    assert by_id["ancestry"].group == "commercial"
    assert by_id["yad_vashem"].group == "remembrance"
    assert by_id["geneteka"].url.startswith("https://geneteka.genealodzy.pl/")


def test_openapi_lists_health_and_demo():
    from app.main import app

    paths = app.openapi()["paths"]
    assert "/api/health" in paths
    assert "/api/demo/seed" in paths
    assert "/api/search/{person_id}/links" in paths


def test_demo_seed_is_idempotent_and_search_links_resolve(tmp_path, monkeypatch):
    db_file = tmp_path / "korzennik.db"
    monkeypatch.setenv("KORZENNIK_DATABASE_URL", f"sqlite+aiosqlite:///{db_file}")

    # Settings and the engine were created at import. Point this test at a
    # throwaway file by rebuilding the engine the app already holds.
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

    import app.database as database

    database.engine = create_async_engine(
        f"sqlite+aiosqlite:///{db_file}",
        connect_args={"timeout": 30},
    )
    database.async_session = async_sessionmaker(database.engine, expire_on_commit=False)

    from fastapi.testclient import TestClient
    from app.main import app

    with TestClient(app) as client:
        assert client.get("/api/health").status_code == 200
        seeded = client.post("/api/demo/seed")
        assert seeded.status_code == 200
        assert seeded.json() == {"created": True, "persons": 8}
        assert client.post("/api/demo/seed").json()["created"] is False

        people = client.get("/api/persons").json()
        assert len(people) == 8
        jan = next(p for p in people if p["names"][0]["given_name"] == "Jan")
        links = client.get(f"/api/search/{jan['id']}/links")
        assert links.status_code == 200
        geneteka = next(item for item in links.json() if item["id"] == "geneteka")
        assert "Wi" in geneteka["url"]

        found = client.post(f"/api/search/{jan['id']}", json={"sources": ["sample"]})
        assert found.status_code == 200
        results = client.get(f"/api/search/{jan['id']}/results").json()
        assert results
        assert results[0]["confidence_score"] >= 0.7
        assert any(row["surname"] in {"Wisniewski", "Wiśniewski", "Wiśniewska"} for row in results)
