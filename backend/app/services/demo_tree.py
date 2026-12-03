"""Seed a fictional three-generation family so the tree can be demoed immediately.

The people are invented. They line up with the local sample index so a search
for Jan Wiśniewski shows how Latin, German, and feminine forms score.
"""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import Person, PersonEvent, PersonName, Relationship

DEMO_NOTE = "Przykład demonstracyjny. Ta osoba nie jest wpisem historycznym."


def _person(
    gender: str,
    given: str,
    surname: str,
    birth: str,
    birth_place: str,
    death: str | None = None,
    death_place: str | None = None,
    living: bool = False,
) -> tuple[Person, PersonName, list[PersonEvent]]:
    person = Person(gender=gender, is_living=living, origin="demo", notes=DEMO_NOTE)
    name = PersonName(given_name=given, surname=surname, name_type="birth", is_primary=True)
    events = [
        PersonEvent(
            event_type="birth",
            date_text=birth,
            date_year=int(birth[:4]),
            place_text=birth_place,
        )
    ]
    if death:
        events.append(
            PersonEvent(
                event_type="death",
                date_text=death,
                date_year=int(death[:4]),
                place_text=death_place,
            )
        )
    return person, name, events


async def seed_demo_tree(session: AsyncSession) -> dict:
    """Insert the demo family once. A second call leaves the existing rows."""
    existing = await session.execute(
        select(func.count()).select_from(Person).where(Person.origin == "demo")
    )
    count = int(existing.scalar_one())
    if count:
        return {"created": False, "persons": count}

    specs = {
        "jozef": _person("M", "Józef", "Wiśniewski", "1860-03-02", "Lwów", "1924-01-11", "Lwów"),
        "katarzyna": _person("F", "Katarzyna", "Nowak", "1864-07-19", "Lwów", "1931-09-03", "Kraków"),
        "jan": _person("M", "Jan", "Wiśniewski", "1888-01-15", "Kraków", "1956-06-20", "Kraków"),
        "maria": _person("F", "Maria", "Kowalska", "1892-05-04", "Kraków", "1960-12-01", "Kraków"),
        "stanislaw": _person("M", "Stanisław", "Wiśniewski", "1915-11-02", "Kraków", "1998-03-18", "Warszawa"),
        "anna": _person("F", "Anna", "Wiśniewska", "1918-04-21", "Kraków", "2004-08-09", "Kraków"),
        "zofia": _person("F", "Zofia", "Zielińska", "1920-08-09", "Warszawa", "2011-05-27", "Warszawa"),
        "piotr": _person("M", "Piotr", "Wiśniewski", "1946-02-14", "Warszawa", living=True),
    }

    ids: dict[str, str] = {}
    for key, (person, name, events) in specs.items():
        session.add(person)
        await session.flush()
        name.person_id = person.id
        session.add(name)
        for event in events:
            event.person_id = person.id
            session.add(event)
        ids[key] = person.id

    def parent(parent_key: str, child_key: str) -> Relationship:
        return Relationship(
            person1_id=ids[parent_key],
            person2_id=ids[child_key],
            rel_type="parent_child",
            confidence=1.0,
            source="demo",
        )

    def spouse(left: str, right: str) -> Relationship:
        return Relationship(
            person1_id=ids[left],
            person2_id=ids[right],
            rel_type="spouse",
            confidence=1.0,
            source="demo",
        )

    session.add_all([
        spouse("jozef", "katarzyna"),
        parent("jozef", "jan"),
        parent("katarzyna", "jan"),
        spouse("jan", "maria"),
        parent("jan", "stanislaw"),
        parent("maria", "stanislaw"),
        parent("jan", "anna"),
        parent("maria", "anna"),
        spouse("stanislaw", "zofia"),
        parent("stanislaw", "piotr"),
        parent("zofia", "piotr"),
    ])
    await session.commit()
    return {"created": True, "persons": len(specs)}
