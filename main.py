"""Startpunt van de applicatie."""

from pathlib import Path

from app.config_manager import ConfigManager
from app.database import Database
from app.seed_data import seed_if_empty
from app.tts import Speaker
from app import ui


def main() -> None:
    base = Path(__file__).parent
    cfg = ConfigManager(base / "config.ini")

    db_pad = base / cfg.get("DATABASE", "pad", fallback="data/techniekers.db")
    db = Database(db_pad)
    toegevoegd = seed_if_empty(db)
    if toegevoegd:
        print(f"[DB] {toegevoegd} techniekers toegevoegd.")

    speaker = Speaker(
        enabled=cfg.get_bool("APP", "tts_enabled", fallback=True),
        rate=cfg.get_int("TTS", "rate", fallback=160),
        volume=cfg.get_float("TTS", "volume", fallback=0.9),
        taal=cfg.get("TTS", "taal", fallback="nl"),
        assets_pad=cfg.assets_pad(),
        liedje_naam=cfg.get_verjaardagslied(),
    )

    groepen = [
        g.strip()
        for g in cfg.get(
            "GROEPEN", "lijst", fallback="ESA/TAU,ESA/TAB,ESA/TAM"
        ).split(",")
        if g.strip()
    ]

    try:
        ui.start(db, speaker, groepen, cfg)
    finally:
        db.close()


if __name__ == "__main__":
    main()