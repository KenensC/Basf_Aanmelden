"""Eenmalige vulling van de database met alle techniekers."""

from datetime import date
from typing import Optional

from .models import Persoon

# (voornaam, achternaam, groep, verjaardag of None, volgorde)
SEED: list[tuple[str, str, str, Optional[date], int]] = [
    # ---------- ESA/TAU ----------
    ("Ivan", "Lemaire", "ESA/TAU", None, 1),       # 1 = Teamleider (bovenaan)
    ("Mark", "Bollens", "ESA/TAU", None, 2),
    ("Patrick", "Konings", "ESA/TAU", None, 3),
    ("Christoph", "Kenens", "ESA/TAU", None, 4),
    ("Michel", "Devalckeneer", "ESA/TAU", None, 8),
    ("Marco", "De Rango", "ESA/TAU", None, 5),
    ("Jesse", "De Bruyn", "ESA/TAU", None, 9),
    ("Tijl", "Franken", "ESA/TAU", None, 7),
    ("Mohammad", "Islam Rakib", "ESA/TAU", None, 10),
    ("Luc", "De Somviele", "ESA/TAU", None, 6),
    
    # ---------- ESA/TAM ----------
    ("Jan-Willem", "Clerix", "ESA/TAM", None, 1),
    ("Gert", "De Bell", "ESA/TAM", None, 2),
    ("Carl", "Covens", "ESA/TAM", None, 3),
    ("Wim", "De Bruyn", "ESA/TAM", None, 5),
    ("Yannick", "De Vynck", "ESA/TAM", None, 4),
    ("Sven", "Wouters", "ESA/TAM", None, 13),
    ("Ivo", "Van Bogaert", "ESA/TAM", None, 14),
    ("Jolien", "Dingemans", "ESA/TAM", None, 9),
    ("Maarten", "Gobbaert", "ESA/TAM", None, 10),
    ("Gregory", "Van Loon", "ESA/TAM", None, 11),
    ("Jana", "Van Hoey", "ESA/TAM", None, 6),
    ("Tom", "Thans", "ESA/TAM", None, 12),
    ("Jarryd", "Stoop", "ESA/TAM", None, 7),
    ("Quinten", "Segers", "ESA/TAM", None, 8),
    
    # ---------- ESA/TAB ----------
    ("Jonas", "De Schepper", "ESA/TAB", None, 1),
    ("Patrick", "Van de Wiel", "ESA/TAB", None, 2),
    ("Dirk", "Van Roy", "ESA/TAB", None, 3),
    ("Sooi", "Vinck", "ESA/TAB", None, 7),
    ("Stefan", "Van de Wauwer", "ESA/TAB", None, 6),
    ("Robben", "Hyde", "ESA/TAB", None, 8),
    ("Bas", "Reijnders", "ESA/TAB", None, 9),
    ("Luc", "Van den Ouweland", "ESA/TAB", None, 10),
    ("Frode", "Crauwels", "ESA/TAB", None, 12),
    ("Bart", "Schillemans", "ESA/TAB", None, 5),
    ("Frederik", "Daemen", "ESA/TAB", None, 4),
    ("Shu", "Jiang", "ESA/TAB", None, 11),
    ("Robbe", "Verhaegen", "ESA/TAB", None, 13),
]


def seed_if_empty(db) -> int:
    """Vult de DB enkel als er nog geen techniekers zijn."""
    if db.alle_techniekers():
        return 0
    personen = [
        Persoon(
            id=None,
            voornaam=v,
            achternaam=a,
            groep=g,
            verjaardag=verj,
            volgorde=volg
        )
        for (v, a, g, verj, volg) in SEED
    ]
    return db.bulk_voeg_toe(personen)