"""Datamodel voor een technieker."""

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Optional, Tuple


STATUS_OPTIES = ("Verlof", "Werken", "Glijden", "Opleiding", "Ziek", "")


def vertaal_excel_code(code: str) -> Tuple[str, str]:
    """Vertaalt een Excel-cel naar (dag_status, dag_opmerking).

    Codes:
        X, x         -> Verlof
        Z, z         -> Ziek
        O, o         -> Opleiding
        9            -> Glijden + "Start om 9u"
        14           -> Glijden + "Stopt om 14u"
        (leeg)       -> Werken, geen opmerking
        vrij tekst   -> Werken, tekst als opmerking
    """
    if code is None:
        return ("Werken", "")

    tekst = str(code).strip()
    if tekst == "":
        return ("Werken", "")

    boven = tekst.upper()

    if boven == "X":
        return ("Verlof", "")
    if boven == "Z":
        return ("Ziek", "")
    if boven == "O":
        return ("Opleiding", "")

    uur = _parse_uur(tekst)
    if uur is not None:
        if uur < 12:
            return ("Glijden", f"Start om {uur}u")
        return ("Glijden", f"Stopt om {uur}u")

    return ("Werken", tekst)


def _parse_uur(tekst: str) -> Optional[int]:
    """Haalt een uur (0-23) uit '9', '14u', '9:00', '9.30', '14 uur'."""
    t = tekst.lower().replace("u", "").replace("ur", "").strip()
    if not t:
        return None

    if t.isdigit():
        waarde = int(t)
        if 0 <= waarde <= 23:
            return waarde
        return None

    for sep in (":", "."):
        if sep in t:
            eerste = t.split(sep)[0].strip()
            if eerste.isdigit():
                waarde = int(eerste)
                if 0 <= waarde <= 23:
                    return waarde
            return None

    return None


@dataclass
class Persoon:
    id: Optional[int]
    voornaam: str
    achternaam: str
    groep: str
    verjaardag: Optional[date] = None
    actief: bool = True
    telefoon: str = ""
    opmerking: str = ""

    # --- Excel-data (per dag) ---
    dag_status: str = ""
    dag_opmerking: str = ""

    # --- runtime-state ---
    aangemeld: bool = field(default=False, compare=False)
    aanmeld_tijd: Optional[datetime] = field(default=None, compare=False)

    @property
    def volledige_naam(self) -> str:
        return f"{self.voornaam} {self.achternaam}".strip()

    def is_jarig_vandaag(self, vandaag: Optional[date] = None) -> bool:
        if not self.verjaardag:
            return False
        vandaag = vandaag or date.today()
        return (self.verjaardag.month, self.verjaardag.day) == (
            vandaag.month,
            vandaag.day,
        )

    def heeft_dag_status(self) -> bool:
        return bool(self.dag_status)