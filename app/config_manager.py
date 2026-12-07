"""Leest/schrijft de config.ini."""

import configparser
from pathlib import Path


class ConfigManager:
    def __init__(self, pad: Path):
        self.pad = Path(pad)
        self.cfg = configparser.ConfigParser()
        self.cfg.read(self.pad, encoding="utf-8")
        self._zorg_secties()

    def _zorg_secties(self) -> None:
        for sectie in (
            "APP", "DATABASE", "TTS", "GROEPEN",
            "STATE", "ASSETS", "GOOGLE_SHEET", "NAAM_MAPPING",
        ):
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

    # ---------- Verjaardagsliedje ----------
    def get_verjaardagslied(self) -> str:
        return self.cfg.get(
            "TTS", "verjaardagslied", fallback="happy_birthday.mp3"
        ).strip()

    def set_verjaardagslied(self, naam: str) -> None:
        self.set("TTS", "verjaardagslied", naam.strip())

    # ---------- Google Sheet ----------
    def get_sheet_url(self) -> str:
        url = self.cfg.get("GOOGLE_SHEET", "url", fallback="").strip()
        if "#gid=" in url:
            url = url.split("#gid=")[0]
        if "&gid=" in url:
            url = url.split("&gid=")[0]
        return url

    def set_sheet_url(self, url: str) -> None:
        self.set("GOOGLE_SHEET", "url", url.strip())

    def get_gid_voor_cluster(self, cluster: str) -> str:
        import re
        waarde = self.cfg.get(
            "GOOGLE_SHEET",
            f"cluster_gid_{cluster}",
            fallback="",
        ).strip()
        if not waarde:
            return ""
        match = re.search(r"[#&]gid=([0-9]+)", waarde)
        if match:
            return match.group(1)
        if waarde.isdigit():
            return waarde
        return ""

    def set_gid_voor_cluster(self, cluster: str, gid: str) -> None:
        self.set("GOOGLE_SHEET", f"cluster_gid_{cluster}", gid.strip())

    # ---------- Sync-interval ----------
    def get_sync_interval_min(self) -> int:
        """Geeft de interval in minuten (minimaal 1)."""
        waarde = self.cfg.getint(
            "GOOGLE_SHEET", "sync_interval_min", fallback=1
        )
        return max(1, waarde)

    def set_sync_interval_min(self, minuten: int) -> None:
        minuten = max(1, int(minuten))
        self.set("GOOGLE_SHEET", "sync_interval_min", str(minuten))

    # ---------- Naam-mapping ----------
    def get_naam_mapping(self) -> dict[str, str]:
        """Leest alle naam-mappings uit [NAAM_MAPPING]."""
        mapping: dict[str, str] = {}
        if self.cfg.has_section("NAAM_MAPPING"):
            for key, val in self.cfg.items("NAAM_MAPPING"):
                if key and val:
                    mapping[key.strip()] = val.strip()
        return mapping

    def voeg_naam_mapping_toe(self, afkorting: str, volledig: str) -> None:
        self.set("NAAM_MAPPING", afkorting.strip(), volledig.strip())

    def verwijder_naam_mapping(self, afkorting: str) -> None:
        if self.cfg.has_section("NAAM_MAPPING"):
            if self.cfg.has_option("NAAM_MAPPING", afkorting):
                self.cfg.remove_option("NAAM_MAPPING", afkorting)
                self._opslaan()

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