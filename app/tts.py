"""Spraak + muziek — persoonlijke begroetingen en verjaardagsliedje."""

import platform
import shutil
import subprocess
import threading
import time
from pathlib import Path
from typing import Iterable, Optional

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None

try:
    import pygame
except ImportError:
    pygame = None

from .models import Persoon


class Speaker:
    def __init__(
        self,
        enabled: bool = True,
        rate: int = 160,
        volume: float = 0.9,
        taal: str = "nl",
        assets_pad: Optional[Path] = None,
        liedje_naam: str = "happy_birthday.mp3",
    ):
        self.enabled = enabled
        self.rate = rate
        self.volume = volume
        self.taal = taal
        self.assets_pad = Path(assets_pad) if assets_pad else None
        self.liedje_naam = liedje_naam

        self._lock = threading.Lock()
        self._engine = None
        self._engine_broken = False

        self._say_pad = None
        if platform.system() == "Darwin":
            self._say_pad = shutil.which("say") or "/usr/bin/say"

        if pygame is not None:
            try:
                pygame.mixer.init()
            except Exception as e:
                print(f"[Audio] pygame mixer init faalt: {e}")

        if not self.enabled:
            return
        if pyttsx3 is None and not self._say_pad:
            print("[TTS] geen spraak-engine beschikbaar.")
            self.enabled = False

    # ---------- Instellingen ----------
    def set_liedje_naam(self, naam: str) -> None:
        self.liedje_naam = naam.strip()

    # ---------- Spraak ----------
    def zeg(self, tekst: str) -> None:
        if not self.enabled or not tekst:
            return
        threading.Thread(
            target=self._spreek, args=(tekst,), daemon=True
        ).start()

    def goeie_morgen(self, persoon: Persoon) -> None:
        self.zeg(f"Goeiemorgen {persoon.voornaam}, fijne werkdag!")

    def veilig_thuis(self, persoon: Persoon) -> None:
        self.zeg(f"Veilig thuis, {persoon.voornaam}!")

    def feliciteer(self, personen: Iterable[Persoon]) -> None:
        personen = list(personen)
        if not personen:
            return
        if len(personen) == 1:
            tekst = (
                f"Gelukkige verjaardag, {personen[0].voornaam}! "
                "Hip hip hoera!"
            )
        else:
            namen = (
                ", ".join(p.voornaam for p in personen[:-1])
                + f" en {personen[-1].voornaam}"
            )
            tekst = f"Gelukkige verjaardag aan {namen}!"
        self.zeg(tekst)

    # ---------- Muziek ----------
    def _zoek_liedje(self) -> Optional[Path]:
        if not self.assets_pad or not self.assets_pad.exists():
            return None
        if not self.liedje_naam:
            return None
        p = self.assets_pad / self.liedje_naam
        return p if p.exists() else None

    def speel_verjaardagslied(self) -> None:
        liedje = self._zoek_liedje()
        if liedje and pygame is not None:
            threading.Thread(
                target=self._speel_met_pygame, args=(liedje,), daemon=True
            ).start()
        else:
            threading.Thread(target=self._zing_tts, daemon=True).start()

    def _speel_met_pygame(self, pad: Path) -> None:
        try:
            pygame.mixer.music.load(str(pad))
            pygame.mixer.music.set_volume(self.volume)
            pygame.mixer.music.play()
            start = time.time()
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
                if time.time() - start > 30:
                    break
        except Exception as e:
            print(f"[Audio] pygame faalt, probeer systeem: {e}")
            self._speel_met_systeem(pad)

    def _speel_met_systeem(self, pad: Path) -> None:
        try:
            if platform.system() == "Darwin":
                afplay = shutil.which("afplay") or "/usr/bin/afplay"
                subprocess.run(
                    [afplay, str(pad)], check=False, timeout=30
                )
            elif platform.system() == "Linux":
                for speler in ("aplay", "paplay", "ffplay"):
                    if shutil.which(speler):
                        subprocess.run(
                            [speler, str(pad)], check=False, timeout=30
                        )
                        return
            elif platform.system() == "Windows":
                if pad.suffix.lower() == ".wav":
                    import winsound
                    winsound.PlaySound(
                        str(pad), winsound.SND_FILENAME
                    )
        except Exception as e:
            print(f"[Audio] systeem-speler faalt: {e}")

    def _zing_tts(self) -> None:
        with self._lock:
            if not self.enabled:
                return
            tekst = (
                "Hiep hiep hoera, hiep hiep hoera, "
                "hiep hiep hoeraaaa, voor jou!"
            )
            if not self._engine_broken and pyttsx3 is not None:
                try:
                    if self._engine is None:
                        self._engine = pyttsx3.init()
                    self._engine.setProperty("rate", 120)
                    self._engine.say(tekst)
                    self._engine.runAndWait()
                    self._engine.setProperty("rate", self.rate)
                    return
                except Exception as e:
                    print(f"[TTS] zingen faalt: {e}")
                    self._engine_broken = True
            if self._say_pad:
                try:
                    subprocess.run(
                        [self._say_pad, "-r", "120", tekst],
                        check=False, timeout=30,
                    )
                except Exception:
                    pass

    # ---------- Spraak intern ----------
    def _spreek(self, tekst: str) -> None:
        with self._lock:
            if not self._engine_broken and pyttsx3 is not None:
                if self._spreek_met_pyttsx3(tekst):
                    return
                self._engine_broken = True
            if self._say_pad:
                self._spreek_met_say(tekst)

    def _spreek_met_pyttsx3(self, tekst: str) -> bool:
        try:
            if self._engine is None:
                self._engine = pyttsx3.init()
                self._engine.setProperty("rate", self.rate)
                self._engine.setProperty("volume", self.volume)
                if self.taal:
                    for stem in self._engine.getProperty("voices"):
                        sid = (getattr(stem, "id", "") or "").lower()
                        sname = (getattr(stem, "name", "") or "").lower()
                        if self.taal in sid or self.taal in sname:
                            self._engine.setProperty("voice", stem.id)
                            break
            self._engine.say(tekst)
            self._engine.runAndWait()
            return True
        except Exception as e:
            print(f"[TTS] pyttsx3 faalt, fallback: {e}")
            self._engine = None
            return False

    def _spreek_met_say(self, tekst: str) -> None:
        try:
            subprocess.run(
                [self._say_pad, "-r", str(self.rate), tekst],
                check=False, timeout=30,
            )
        except Exception as e:
            print(f"[TTS] say faalt: {e}")