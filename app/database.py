"""SQLite-laag: aanmaken, lezen, schrijven, logboek."""

import sqlite3
from datetime import date, datetime
from pathlib import Path
from typing import Iterable

from .models import Persoon


SCHEMA = """
CREATE TABLE IF NOT EXISTS techniekers (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    voornaam      TEXT NOT NULL,
    achternaam    TEXT NOT NULL,
    groep         TEXT NOT NULL,
    verjaardag    TEXT,
    actief        INTEGER NOT NULL DEFAULT 1,
    telefoon      TEXT DEFAULT '',
    opmerking     TEXT DEFAULT '',
    dag_status    TEXT DEFAULT '',
    dag_opmerking TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS aanwezigheid_log (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    technieker_id INTEGER NOT NULL,
    datum         TEXT NOT NULL,
    tijd          TEXT NOT NULL,
    actie         TEXT NOT NULL CHECK (actie IN ('AAN','AF')),
    FOREIGN KEY (technieker_id) REFERENCES techniekers(id)
);

CREATE INDEX IF NOT EXISTS idx_log_datum ON aanwezigheid_log(datum);
CREATE INDEX IF NOT EXISTS idx_tech_groep ON techniekers(groep);
"""


class Database:
    def __init__(self, pad: str | Path):
        self.pad = Path(pad)
        self.pad.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self.pad, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(SCHEMA)
        self._migreer()
        self._conn.commit()

    # ---------- Migratie ----------
    def _migreer(self) -> None:
        kolommen = {
            row["name"]
            for row in self._conn.execute("PRAGMA table_info(techniekers)")
        }
        if "dag_status" not in kolommen:
            self._conn.execute(
                "ALTER TABLE techniekers ADD COLUMN dag_status TEXT DEFAULT ''"
            )
        if "dag_opmerking" not in kolommen:
            self._conn.execute(
                "ALTER TABLE techniekers ADD COLUMN dag_opmerking TEXT DEFAULT ''"
            )
        self._conn.commit()

    # ---------- Lezen ----------
    def alle_techniekers(self) -> list[Persoon]:
        rows = self._conn.execute(
            "SELECT * FROM techniekers ORDER BY groep, achternaam, voornaam"
        ).fetchall()
        return [self._row_naar_persoon(r) for r in rows]

    def per_groep(self, groep: str) -> list[Persoon]:
        rows = self._conn.execute(
            "SELECT * FROM techniekers WHERE groep = ? AND actief = 1 "
            "ORDER BY achternaam, voornaam",
            (groep,),
        ).fetchall()
        return [self._row_naar_persoon(r) for r in rows]

    # ---------- Schrijven ----------
    def voeg_toe(self, p: Persoon) -> int:
        cur = self._conn.execute(
            "INSERT INTO techniekers (voornaam, achternaam, groep, verjaardag, "
            "actief, telefoon, opmerking, dag_status, dag_opmerking) "
            "VALUES (?,?,?,?,?,?,?,?,?)",
            (
                p.voornaam,
                p.achternaam,
                p.groep,
                p.verjaardag.isoformat() if p.verjaardag else None,
                int(p.actief),
                p.telefoon,
                p.opmerking,
                p.dag_status,
                p.dag_opmerking,
            ),
        )
        self._conn.commit()
        return cur.lastrowid

    def bulk_voeg_toe(self, personen: Iterable[Persoon]) -> int:
        n = 0
        for p in personen:
            if not self._bestaat(p.voornaam, p.achternaam):
                self.voeg_toe(p)
                n += 1
        return n

    def update(self, p: Persoon) -> None:
        self._conn.execute(
            "UPDATE techniekers SET voornaam = ?, achternaam = ?, "
            "groep = ?, verjaardag = ?, actief = ?, telefoon = ?, "
            "opmerking = ? WHERE id = ?",
            (
                p.voornaam,
                p.achternaam,
                p.groep,
                p.verjaardag.isoformat() if p.verjaardag else None,
                int(p.actief),
                p.telefoon,
                p.opmerking,
                p.id,
            ),
        )
        self._conn.commit()

    def verwijder(self, persoon_id: int) -> None:
        self._conn.execute(
            "DELETE FROM techniekers WHERE id = ?", (persoon_id,)
        )
        self._conn.commit()

    def update_dag_status(
        self, persoon_id: int, status: str, opmerking: str
    ) -> None:
        self._conn.execute(
            "UPDATE techniekers SET dag_status = ?, dag_opmerking = ? "
            "WHERE id = ?",
            (status, opmerking, persoon_id),
        )
        self._conn.commit()

    def log_aanwezigheid(self, persoon_id: int, actie: str) -> None:
        nu = datetime.now()
        self._conn.execute(
            "INSERT INTO aanwezigheid_log (technieker_id, datum, tijd, actie) "
            "VALUES (?,?,?,?)",
            (persoon_id, nu.date().isoformat(), nu.strftime("%H:%M:%S"), actie),
        )
        self._conn.commit()

    def is_al_aangemeld_vandaag(self, persoon_id: int) -> bool:
        vandaag = date.today().isoformat()
        row = self._conn.execute(
            "SELECT actie FROM aanwezigheid_log "
            "WHERE technieker_id = ? AND datum = ? "
            "ORDER BY id DESC LIMIT 1",
            (persoon_id, vandaag),
        ).fetchone()
        return bool(row and row["actie"] == "AAN")

    def vandaag_jarig(self) -> list[Persoon]:
        vandaag = date.today()
        return [
            p for p in self.alle_techniekers() if p.is_jarig_vandaag(vandaag)
        ]

    def heeft_vandaag_activiteit(self) -> bool:
        row = self._conn.execute(
            "SELECT 1 FROM aanwezigheid_log WHERE datum = ? LIMIT 1",
            (date.today().isoformat(),),
        ).fetchone()
        return row is not None

    # ---------- Helpers ----------
    def _bestaat(self, voornaam: str, achternaam: str) -> bool:
        row = self._conn.execute(
            "SELECT 1 FROM techniekers WHERE voornaam = ? AND achternaam = ?",
            (voornaam, achternaam),
        ).fetchone()
        return row is not None

    def _row_naar_persoon(self, r: sqlite3.Row) -> Persoon:
        verj = None
        if r["verjaardag"]:
            try:
                verj = date.fromisoformat(r["verjaardag"])
            except ValueError:
                verj = None
        return Persoon(
            id=r["id"],
            voornaam=r["voornaam"],
            achternaam=r["achternaam"],
            groep=r["groep"],
            verjaardag=verj,
            actief=bool(r["actief"]),
            telefoon=r["telefoon"] or "",
            opmerking=r["opmerking"] or "",
            dag_status=r["dag_status"] or "",
            dag_opmerking=r["dag_opmerking"] or "",
        )

    def close(self) -> None:
        self._conn.close()