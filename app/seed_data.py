"""Eenmalige vulling van de database met alle techniekers."""

from datetime import date
from typing import Optional

from .models import Persoon

# (voornaam, achternaam, groep, verjaardag of None)
SEED: list[tuple[str, str, str, Optional[date]]] = [
    # ---------- ESA/TAU ----------
    ("Ivan", "Lemaire", "ESA/TAU", None),
    ("Mark", "Bollens", "ESA/TAU", None),
    ("Patrick", "Konings", "ESA/TAU", None),
    ("Christoph", "Kenens", "ESA/TAU", date(1981,12,6)),
    ("Michel", "Devalckeneer", "ESA/TAU", None),
    ("Marco", "De Rango", "ESA/TAU", None),
    ("Jesse", "De Bruyn", "ESA/TAU", None),
    ("Tijl", "Franken", "ESA/TAU", None),
    ("Mohammad", "Islam Rakib", "ESA/TAU", None),
    ("Luc", "De Somviele", "ESA/TAU", None),
    # ---------- ESA/TAM ----------
    ("Jan Willem", "Clerix", "ESA/TAM", None),
    ("Gert", "De Bell", "ESA/TAM", None),
    ("Carl", "Covens", "ESA/TAM", None),
    ("Wim", "De Bruyn", "ESA/TAM", None),
    ("Yannick", "De Vynck", "ESA/TAM", None),
    ("Sven", "Wouters", "ESA/TAM", None),
    ("Ivo", "Van Bogaert", "ESA/TAM", None),
    ("Jolien", "Dingemans", "ESA/TAM", None),
    ("Maarten", "Gobbaert", "ESA/TAM", None),
    ("Greggory", "Van Loon", "ESA/TAM", None),
    ("Jana", "Van Hoey", "ESA/TAM", None),
    ("Tom", "Thans", "ESA/TAM", None),
    ("Jarrid", "Stoop", "ESA/TAM", None),
    ("Quinten", "Segers", "ESA/TAM", None),
    # ---------- ESA/TAB ----------
    ("Jonas", "De Schepper", "ESA/TAB", None),
    ("Patrick", "Van de Wiel", "ESA/TAB", None),
    ("Dirk", "Van Roy", "ESA/TAB", None),
    ("Sooi", "Vinck", "ESA/TAB", None),
    ("Steffan", "Van de Wauwer", "ESA/TAB", None),
    ("Robbe", "Hyde", "ESA/TAB", None),
    ("Bas", "Reijnders", "ESA/TAB", None),
    ("Luc", "Van den Ouweland", "ESA/TAB", None),
    ("Frode", "Crauwels", "ESA/TAB", None),
    ("Bart", "Schillemans", "ESA/TAB", None),
    ("Frederick", "Daemen", "ESA/TAB", None),
    ("Shu", "Jiang", "ESA/TAB", None),
    ("Robbe", "Verhaegen", "ESA/TAB", None),
]


def seed_if_empty(db) -> int:
    """Vult de DB enkel als er nog geen techniekers zijn."""
    if db.alle_techniekers():
        return 0
    personen = [
        Persoon(id=None, voornaam=v, achternaam=a, groep=g, verjaardag=verj)
        for (v, a, g, verj) in SEED
    ]
    return db.bulk_voeg_toe(personen)