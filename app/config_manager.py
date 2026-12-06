"""Leest/schrijft de config.ini (o.a. laatst gekozen cluster)."""

import configparser
from pathlib import Path


class ConfigManager:
    def __init__(self, pad: Path):
        self.pad = Path(pad)
        self.cfg = configparser.ConfigParser()
        self.cfg.read(self.pad, encoding="utf-8")
        self._zorg_secties()

    def _zorg_secties(self) -> None:
        for sectie in ("APP", "DATABASE", "TTS", "GROEPEN", "STATE", "ASSETS"):
            if not self.cfg.has_section(sectie):
                self.cfg.add_section(sectie)

    # ---------- Lezen ----------
    def get(self, sectie: str, sleutel: str, fallback: str = "") -> str:
        return self.cfg.get(sectie, sleutel, fallback=fallback)

    def get_int(self, sectie: str, sleutel: str, fallback: int = 0) -> int:
        return self.cfg.getint(sectie, sleutel, fallback=fallback)

    def get_float(
        self, sectie: str, sleutel: str, fallback: float = 0.0
    ) -> float:
        return self.cfg.getfloat(sectie, sleutel, fallback=fallback)

    def get_bool(
        self, sectie: str, sleutel: str, fallback: bool = False
    ) -> bool:
        return self.cfg.getboolean(sectie, sleutel, fallback=fallback)

    def laatste_cluster(self) -> str:
        return self.cfg.get("STATE", "laatste_cluster", fallback="")

    def assets_pad(self) -> Path:
        pad = self.cfg.get("ASSETS", "pad", fallback="assets")
        return (self.pad.parent / pad).resolve()

    # ---------- Schrijven ----------
    def set(self, sectie: str, sleutel: str, waarde: str) -> None:
        if not self.cfg.has_section(sectie):
            self.cfg.add_section(sectie)
        self.cfg.set(sectie, sleutel, waarde)
        self._opslaan()

    def set_laatste_cluster(self, cluster: str) -> None:
        self.set("STATE", "laatste_cluster", cluster)

    def _opslaan(self) -> None:
        with open(self.pad, "w", encoding="utf-8") as f:
            self.cfg.write(f)