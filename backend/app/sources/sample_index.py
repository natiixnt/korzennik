"""Fictional records used to demo Polish name matching offline.

Nothing in this module is a transcription of a real register. The rows exist
so a search still produces scored hits when FamilySearch and WikiTree are
unavailable, and so the matcher can be shown without calling other websites.
"""

from __future__ import annotations

from ..matching.polish import surname_stems
from .base import SourceRecord

SAMPLE_NOTE = "Fikcyjny wpis demonstracyjny. To nie jest odpis z księgi."

SAMPLE_RECORDS: tuple[SourceRecord, ...] = (
    SourceRecord(
        source_name="sample",
        source_record_id="sample-jan-baptism",
        given_name="Joannes",
        surname="Wisniewski",
        birth_date="15 stycznia 1888",
        birth_year=1888,
        birth_place="Kraków",
        father_name="Josephus Wiśniewski",
        mother_name="Catharina Nowak",
        event_type="baptism",
        raw_data={"sample": True, "note": SAMPLE_NOTE},
    ),
    SourceRecord(
        source_name="sample",
        source_record_id="sample-jan-civil",
        given_name="Jan",
        surname="Wiśniewski",
        birth_date="abt 1889",
        birth_year=1889,
        birth_place="Krakau",
        father_name="Józef Wiśniewski",
        mother_name="Katarzyna Nowakówna",
        event_type="birth",
        raw_data={"sample": True, "note": SAMPLE_NOTE},
    ),
    SourceRecord(
        source_name="sample",
        source_record_id="sample-jozef",
        given_name="Josephus",
        surname="Wiśniewski",
        birth_date="2 marca 1860",
        birth_year=1860,
        birth_place="Lemberg",
        event_type="birth",
        raw_data={"sample": True, "note": SAMPLE_NOTE},
    ),
    SourceRecord(
        source_name="sample",
        source_record_id="sample-katarzyna",
        given_name="Catharina",
        surname="Nowakówna",
        birth_date="19 lipca 1864",
        birth_year=1864,
        birth_place="Lwów",
        event_type="birth",
        raw_data={"sample": True, "note": SAMPLE_NOTE},
    ),
    SourceRecord(
        source_name="sample",
        source_record_id="sample-maria",
        given_name="Maria",
        surname="Kowalska",
        birth_date="4 maja 1892",
        birth_year=1892,
        birth_place="Kraków",
        father_name="Stanisław Kowalski",
        mother_name="Zofia Zielińska",
        event_type="birth",
        raw_data={"sample": True, "note": SAMPLE_NOTE},
    ),
    SourceRecord(
        source_name="sample",
        source_record_id="sample-stanislaw",
        given_name="Stanislaus",
        surname="Wiśniewski",
        birth_date="2 listopada 1915",
        birth_year=1915,
        birth_place="Kraków",
        father_name="Jan Wiśniewski",
        mother_name="Maria Kowalska",
        event_type="baptism",
        raw_data={"sample": True, "note": SAMPLE_NOTE},
    ),
    SourceRecord(
        source_name="sample",
        source_record_id="sample-anna",
        given_name="Anna",
        surname="Wiśniewska",
        birth_date="21 kwietnia 1918",
        birth_year=1918,
        birth_place="Kraków",
        father_name="Jan Wiśniewski",
        mother_name="Maria Kowalska",
        event_type="birth",
        raw_data={"sample": True, "note": SAMPLE_NOTE},
    ),
    SourceRecord(
        source_name="sample",
        source_record_id="sample-zofia",
        given_name="Zofia",
        surname="Zielińska",
        birth_date="9 sierpnia 1920",
        birth_year=1920,
        birth_place="Warszawa",
        event_type="birth",
        raw_data={"sample": True, "note": SAMPLE_NOTE},
    ),
    SourceRecord(
        source_name="sample",
        source_record_id="sample-piotr-nowak",
        given_name="Piotr",
        surname="Nowak",
        birth_date="1920",
        birth_year=1920,
        birth_place="Warszawa",
        event_type="birth",
        raw_data={"sample": True, "note": SAMPLE_NOTE},
    ),
)


class SampleIndexSource:
    """In-process index. No network."""

    name = "sample"

    async def search_person(
        self,
        given_name: str | None = None,
        surname: str | None = None,
        birth_year: int | None = None,
        birth_place: str | None = None,
        death_year: int | None = None,
        father_given_name: str | None = None,
        father_surname: str | None = None,
        mother_given_name: str | None = None,
        mother_surname: str | None = None,
    ) -> list[SourceRecord]:
        if not surname:
            return []
        query_stems = surname_stems(surname)
        if not query_stems:
            return []
        hits: list[SourceRecord] = []
        for record in SAMPLE_RECORDS:
            if surname_stems(record.surname or "") & query_stems:
                hits.append(record)
        return hits

    async def get_record_detail(self, record_id: str) -> SourceRecord | None:
        for record in SAMPLE_RECORDS:
            if record.source_record_id == record_id:
                return record
        return None
