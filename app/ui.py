"""Tkinter-UI — licht thema, vaste breedte, hoogte past zich automatisch
aan het aantal namen aan (geen scrollbar)."""

import math
import queue
import random
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk
from typing import Optional

from .config_manager import ConfigManager
from .database import Database
from .models import Persoon
from .tts import Speaker


# ================= Kleuren =================
BG          = "#f5f7fa"
CARD        = "#ffffff"
FLASH_AAN   = "#d1fae5"
FLASH_AF    = "#fee2e2"
TEXT        = "#1e293b"
TEXT_MUTED  = "#64748b"
ACCENT      = "#2563eb"
SUCCESS     = "#10b981"
DANGER      = "#ef4444"
BIRTHDAY    = "#f59e0b"
WARNING     = "#d97706"
BORDER      = "#e2e8f0"

KLEUR_PER_STATUS = {
    "Verlof":    "#f97316",
    "Werken":    "#10b981",
    "Glijden":   "#3b82f6",
    "Opleiding": "#8b5cf6",
    "Ziek":      "#ef4444",
    "":          "#64748b",
}

# ================= Lettertypen =================
FONT_TITLE  = ("Segoe UI", 18, "bold")
FONT_HEADER = ("Segoe UI", 10, "bold")
FONT_NAME   = ("Segoe UI", 12, "bold")
FONT_BUTTON = ("Segoe UI", 9, "bold")
FONT_STATUS = ("Segoe UI", 27, "bold")
FONT_SMALL  = ("Segoe UI", 9)

# ================= Vaste kolombreedtes =================
KOL_NAAM      = 220
KOL_STATUS    = 110
KOL_DAG       = 120
KOL_OPMERKING = 200
RIJ_HOOGTE    = 44

TOTALE_LIJST_BREEDTE = KOL_NAAM + KOL_STATUS + KOL_DAG + KOL_OPMERKING
VENSTER_BREEDTE = TOTALE_LIJST_BREEDTE + 80

# ================= Vuurwerk-kleuren =================
VUURWERK_KLEUREN = [
    "#ef4444", "#f59e0b", "#10b981", "#3b82f6",
    "#8b5cf6", "#ec4899", "#facc15", "#22d3ee",
    "#f472b6", "#a78bfa",
]


class AanmeldApp:
    def __init__(
        self,
        root: tk.Tk,
        db: Database,
        speaker: Speaker,
        groepen: list[str],
        cfg: ConfigManager,
    ):
        self.root = root
        self.db = db
        self.speaker = speaker
        self.groepen = groepen
        self.cfg = cfg

        self.geselecteerde_groep: Optional[str] = None
        self.personen: list[Persoon] = []
        self.aantal_aanwezig = 0

        self._ui_queue: queue.Queue = queue.Queue()
        self._progress_job = None
        self._rij_widgets: dict[int, dict] = {}

        self._vuurwerk_win: Optional[tk.Toplevel] = None
        self._vuurwerk_canvas: Optional[tk.Canvas] = None
        self._vuurwerk_job = None
        self._vonken: list[dict] = []
        self._vuurwerk_start = datetime.now()
        self._vuurwerk_duur = 8000

        self._naam_tekst = ""
        self._naam_item_hoofd = None
        self._naam_item_schaduw = None
        self._naam_grootte = 20
        self._naam_doel_grootte = 0
        self._naam_fase = "groeien"
        self._naam_puls_teller = 0

        self._bouw_ui()
        self._start_klok()
        self._poll_queue()

        laatste = self.cfg.laatste_cluster()
        if laatste and laatste in self.groepen:
            self.groep_var.set(laatste)
            self._kies_groep()
        else:
            self._pas_venster_aan(0)

    # ============================================================
    # UI-BOUW
    # ============================================================
    def _bouw_ui(self) -> None:
        r = self.root
        r.title("Online Analyse Basf")
        r.configure(background=BG)
        r.resizable(False, False)

        self._bouw_menu()

        # ---- Titel ----
        title_frame = tk.Frame(r, background=BG)
        title_frame.pack(fill=tk.X, padx=24, pady=(16, 4))

        self.the_label = tk.Label(
            title_frame, text="Aanwezigheid",
            font=FONT_TITLE, background=BG, foreground=ACCENT,
            anchor="w",
        )
        self.the_label.pack(side=tk.LEFT)

        self.label_datum = tk.Label(
            title_frame, font=FONT_SMALL,
            background=BG, foreground=TEXT_MUTED,
        )
        self.label_datum.pack(side=tk.RIGHT)

        tk.Frame(r, height=1, background=BORDER).pack(fill=tk.X, padx=24)

        # ---- Top (kolomhoofden) — vaste breedtes ----
        self.top_frame = tk.Frame(
            r, background=BG, width=TOTALE_LIJST_BREEDTE
        )
        self.top_frame.pack(padx=24, pady=(10, 4), anchor="w")
        self.top_frame.pack_propagate(False)

        self.top_frame.columnconfigure(0, minsize=KOL_NAAM)
        self.top_frame.columnconfigure(1, minsize=KOL_STATUS)
        self.top_frame.columnconfigure(2, minsize=KOL_DAG)
        self.top_frame.columnconfigure(3, minsize=KOL_OPMERKING)

        tk.Label(
            self.top_frame, text="NAAM", font=FONT_HEADER,
            background=BG, foreground=TEXT_MUTED, anchor="w",
        ).grid(row=0, column=0, sticky="ew", padx=(0, 8))

        tk.Label(
            self.top_frame, text="STATUS", font=FONT_HEADER,
            background=BG, foreground=TEXT_MUTED, anchor="center",
        ).grid(row=0, column=1, sticky="ew")

        tk.Label(
            self.top_frame, text="DAG", font=FONT_HEADER,
            background=BG, foreground=TEXT_MUTED, anchor="center",
        ).grid(row=0, column=2, sticky="ew")

        tk.Label(
            self.top_frame, text="OPMERKING", font=FONT_HEADER,
            background=BG, foreground=TEXT_MUTED, anchor="w",
        ).grid(row=0, column=3, sticky="ew", padx=(8, 0))

        # ---- Middengebied — direct frame, geen canvas, geen scroll ----
        self.middle_frame = tk.Frame(
            r, background=BG, width=TOTALE_LIJST_BREEDTE
        )
        self.middle_frame.pack(padx=24, pady=0, anchor="w")
        self.middle_frame.pack_propagate(False)

        self.middle_frame.columnconfigure(0, minsize=KOL_NAAM)
        self.middle_frame.columnconfigure(1, minsize=KOL_STATUS)
        self.middle_frame.columnconfigure(2, minsize=KOL_DAG)
        self.middle_frame.columnconfigure(3, minsize=KOL_OPMERKING)

        # ---- Status ----
        self.label_status = tk.Label(
            r, text="", font=FONT_STATUS,
            background=BG, foreground=TEXT,
            anchor="center", justify="center",
        )
        self.label_status.pack(fill=tk.X, pady=(16, 4))

        # ---- Progressbar ----
        prog_frame = tk.Frame(r, background=BG)
        prog_frame.pack(fill=tk.X, padx=24, pady=(4, 4))

        style = ttk.Style()
        try:
            style.theme_use("default")
        except tk.TclError:
            pass
        style.configure(
            "Modern.Horizontal.TProgressbar",
            troughcolor=CARD, background=ACCENT,
            bordercolor=BG, lightcolor=ACCENT, darkcolor=ACCENT,
            thickness=6,
        )
        self.prog_var = tk.IntVar(value=0)
        self.prog = ttk.Progressbar(
            prog_frame, orient=tk.HORIZONTAL, mode="determinate",
            style="Modern.Horizontal.TProgressbar",
            var=self.prog_var, maximum=100,
        )
        self.prog.pack(fill=tk.X)

        # ---- Bottom ----
        bottom_frame = tk.Frame(r, background=BG)
        bottom_frame.pack(fill=tk.X, padx=24, pady=(0, 12))

        self.label_terug = tk.Label(
            bottom_frame, font=FONT_SMALL,
            background=BG, foreground=TEXT_MUTED, anchor="w",
        )
        self.label_terug.pack(side=tk.LEFT, fill=tk.X, expand=True)

    def _bouw_menu(self) -> None:
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Bestand", menu=file_menu)

        cluster_menu = tk.Menu(file_menu, tearoff=0)
        file_menu.add_cascade(label="Cluster", menu=cluster_menu)

        self.groep_var = tk.StringVar(value="")
        for g in self.groepen:
            cluster_menu.add_radiobutton(
                label=g, variable=self.groep_var,
                value=g, command=self._kies_groep,
            )
        cluster_menu.add_separator()
        cluster_menu.add_radiobutton(
            label="(geen)", variable=self.groep_var,
            value="", command=self._kies_groep,
        )

        file_menu.add_separator()
        file_menu.add_command(label="Afsluiten", command=self._exit)

        beheer_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Beheer", menu=beheer_menu)
        beheer_menu.add_command(
            label="Database bewerken...",
            command=self._open_db_editor,
        )

        about_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=about_menu)
        about_menu.add_command(label="Over...", command=self._toon_about)

    # ============================================================
    # VENSTERHOOGTE AUTOMATISCH AANPASSEN
    # ============================================================
    def _pas_venster_aan(self, aantal_rijen: int) -> None:
        """Zet de hoogte exact op wat Tkinter nodig heeft — geen lege
        ruimte, geen scrollbar, breedte blijft vast."""
        if aantal_rijen == 0:
            self.middle_frame.configure(height=1)
        else:
            # Laat Tkinter eerst de rijhoogtes berekenen
            self.middle_frame.update_idletasks()
            self.middle_frame.configure(
                height=self.middle_frame.winfo_reqheight()
            )

        # Laat Tkinter het hele venster herberekenen
        self.root.update_idletasks()

        # Vraag de exacte benodigde hoogte
        benodigde_hoogte = self.root.winfo_reqheight()

        self.root.geometry(f"{VENSTER_BREEDTE}x{benodigde_hoogte}")

        print(
            f"[UI] Venster aangepast: {aantal_rijen} rijen, "
            f"hoogte={benodigde_hoogte}"
        )

    # ============================================================
    # KLOK + QUEUE
    # ============================================================
    def _start_klok(self) -> None:
        self._tick_klok()

    def _tick_klok(self) -> None:
        self.label_datum["text"] = datetime.now().strftime(
            "%d-%m-%Y  ·  %H:%M:%S"
        )
        self.root.after(1000, self._tick_klok)

    def _poll_queue(self) -> None:
        try:
            while True:
                soort, payload = self._ui_queue.get_nowait()
                if soort == "refresh":
                    self._herbouw_lijst()
                elif soort == "melding":
                    self.label_terug["text"] = payload
        except queue.Empty:
            pass
        self.root.after(200, self._poll_queue)

    # ============================================================
    # GROEP KIEZEN
    # ============================================================
    def _kies_groep(self) -> None:
        nieuwe = self.groep_var.get() or None

        if not nieuwe:
            self.geselecteerde_groep = None
            self.the_label["text"] = "Aanwezigheid"
            self._leegmidden()
            self.personen = []
            self.aantal_aanwezig = 0
            self._update_status_balk()
            self._pas_venster_aan(0)
            self.cfg.set_laatste_cluster("")
            return

        self.geselecteerde_groep = nieuwe
        self.cfg.set_laatste_cluster(nieuwe)
        self.the_label["text"] = f"Aanwezigheid · {nieuwe}"

        self.personen = self.db.per_groep(nieuwe)
        print(f"[UI] Groep '{nieuwe}': {len(self.personen)} personen")

        for p in self.personen:
            p.aangemeld = self.db.is_al_aangemeld_vandaag(p.id)

        self.aantal_aanwezig = sum(1 for p in self.personen if p.aangemeld)
        self._herbouw_lijst()
        self._update_status_balk()

    # ============================================================
    # LIJST
    # ============================================================
    def _leegmidden(self) -> None:
        for w in self.middle_frame.winfo_children():
            w.destroy()
        self._rij_widgets.clear()

    def _herbouw_lijst(self) -> None:
        self._leegmidden()

        for i in range(len(self.personen)):
            self.middle_frame.rowconfigure(i, minsize=RIJ_HOOGTE)

        for i, p in enumerate(self.personen):
            self._maak_rij(i, p)

        self._pas_venster_aan(len(self.personen))

        print(f"[UI] Lijst herbouwd: {len(self.personen)} rijen")

    def _maak_rij(self, index: int, p: Persoon) -> None:
        jarig = p.is_jarig_vandaag()

        # --- Naam ---
        naam_tekst = p.volledige_naam
        if jarig:
            naam_tekst = f"🎂  {naam_tekst}"

        lbl_naam = tk.Label(
            self.middle_frame, text=naam_tekst, font=FONT_NAME,
            background=BG, foreground=TEXT, anchor="w",
        )
        lbl_naam.grid(
            row=index, column=0, sticky="ew",
            padx=(0, 8), pady=4,
        )

        # --- Status-knop ---
        if jarig:
            bg, fg, tekst = BIRTHDAY, "#ffffff", "🎉 Jarig"
        elif p.aangemeld:
            bg, fg, tekst = SUCCESS, "#ffffff", "Aangemeld"
        else:
            bg, fg, tekst = DANGER, "#ffffff", "Afgemeld"

        btn = tk.Button(
            self.middle_frame, text=tekst, font=FONT_BUTTON,
            background=bg, foreground=fg,
            activebackground=self._licht(bg), activeforeground=fg,
            bd=0, relief=tk.FLAT, cursor="hand2",
            command=lambda p=p: self._toggle(p),
        )
        btn.grid(row=index, column=1, sticky="ew", padx=8, pady=6)

        btn.bind(
            "<Enter>",
            lambda e, b=btn: b.configure(background=self._licht(bg)),
        )
        btn.bind(
            "<Leave>",
            lambda e, b=btn, c=bg: b.configure(background=c),
        )

        # --- Dag ---
        dag_tekst = p.dag_status or "—"
        dag_kleur = KLEUR_PER_STATUS.get(p.dag_status, TEXT_MUTED)

        lbl_dag = tk.Label(
            self.middle_frame, text=dag_tekst, font=FONT_SMALL,
            background=BG, foreground=dag_kleur, anchor="center",
        )
        lbl_dag.grid(row=index, column=2, sticky="ew", pady=4)

        # --- Opmerking ---
        lbl_opm = tk.Label(
            self.middle_frame, text=p.dag_opmerking or "",
            font=FONT_SMALL, background=BG, foreground=TEXT_MUTED,
            anchor="w",
        )
        lbl_opm.grid(row=index, column=3, sticky="ew", padx=(8, 0), pady=4)

        self._rij_widgets[p.id] = {
            "naam": lbl_naam,
            "dag": lbl_dag,
            "opm": lbl_opm,
            "btn": btn,
        }

    def _licht(self, hex_kleur: str) -> str:
        hex_kleur = hex_kleur.lstrip("#")
        r = min(255, int(hex_kleur[0:2], 16) + 25)
        g = min(255, int(hex_kleur[2:4], 16) + 25)
        b = min(255, int(hex_kleur[4:6], 16) + 25)
        return f"#{r:02x}{g:02x}{b:02x}"

    # ============================================================
    # AAN/AFMELDEN
    # ============================================================
    def _toggle(self, p: Persoon) -> None:
        if not p.aangemeld:
            p.aangemeld = True
            p.aanmeld_tijd = datetime.now()
            self.db.log_aanwezigheid(p.id, "AAN")
            self.aantal_aanwezig += 1

            self.speaker.goeie_morgen(p)
            if p.is_jarig_vandaag():
                self._verjaardag_vieren(p)

            self._melding(f"✓  {p.voornaam} is aangemeld.")
            self._flits(p.id, FLASH_AAN)
        else:
            p.aangemeld = False
            p.aanmeld_tijd = None
            self.db.log_aanwezigheid(p.id, "AF")
            self.aantal_aanwezig -= 1

            self.speaker.veilig_thuis(p)
            self._melding(f"✕  {p.voornaam} is afgemeld.")
            self._flits(p.id, FLASH_AF)

        self._herbouw_lijst()
        self._update_status_balk()
        self._start_progress_animatie()

    # ============================================================
    # VERJAARDAG
    # ============================================================
    def _verjaardag_vieren(self, p: Persoon) -> None:
        self.speaker.feliciteer([p])
        self.root.after(1500, self.speaker.speel_verjaardagslied)
        self.root.after(
            400,
            lambda: self._start_vuurwerk_fullscreen(p.voornaam, 8000),
        )

    # ============================================================
    # VUURWERK
    # ============================================================
    def _start_vuurwerk_fullscreen(
        self, naam: str = "", duur_ms: int = 8000
    ) -> None:
        if self._vuurwerk_win is not None:
            return

        self._vuurwerk_win = tk.Toplevel(self.root)
        self._vuurwerk_win.configure(background="black")
        self._vuurwerk_win.title("🎉")
        self._vuurwerk_win.transient(self.root)

        try:
            self._vuurwerk_win.overrideredirect(True)
        except tk.TclError:
            pass

        scherm_w = self.root.winfo_screenwidth()
        scherm_h = self.root.winfo_screenheight()
        self._vuurwerk_win.geometry(f"{scherm_w}x{scherm_h}+0+0")
        try:
            self._vuurwerk_win.attributes("-fullscreen", True)
        except tk.TclError:
            pass
        try:
            self._vuurwerk_win.attributes("-topmost", True)
        except tk.TclError:
            pass

        self._vuurwerk_win.lift()
        self._vuurwerk_win.focus_force()

        self._vuurwerk_canvas = tk.Canvas(
            self._vuurwerk_win, background="black",
            highlightthickness=0, bd=0,
        )
        self._vuurwerk_canvas.pack(fill=tk.BOTH, expand=True)

        self._naam_tekst = naam
        self._naam_item_schaduw = None
        self._naam_item_hoofd = None
        self._naam_grootte = 20
        self._naam_doel_grootte = 0
        self._naam_fase = "groeien"
        self._naam_puls_teller = 0

        if self._naam_tekst:
            cx = scherm_w // 2
            cy = scherm_h // 2
            self._naam_item_schaduw = self._vuurwerk_canvas.create_text(
                cx + 4, cy + 4, text=self._naam_tekst,
                fill="#1a1a1a",
                font=("Segoe UI", self._naam_grootte, "bold"),
            )
            self._naam_item_hoofd = self._vuurwerk_canvas.create_text(
                cx, cy, text=self._naam_tekst, fill="#ffffff",
                font=("Segoe UI", self._naam_grootte, "bold"),
            )

        self._vuurwerk_win.bind(
            "<Escape>", lambda e: self._stop_vuurwerk()
        )

        self._vonken = []
        self._vuurwerk_start = datetime.now()
        self._vuurwerk_duur = duur_ms

        self._vuurwerk_job = self._vuurwerk_win.after(
            0, self._vuurwerk_frame
        )

    def _vuurwerk_frame(self) -> None:
        if self._vuurwerk_canvas is None or self._vuurwerk_win is None:
            return

        verstreken = (
            datetime.now() - self._vuurwerk_start
        ).total_seconds() * 1000
        if verstreken > self._vuurwerk_duur:
            self._stop_vuurwerk()
            return

        w = self._vuurwerk_win.winfo_width()
        h = self._vuurwerk_win.winfo_height()

        for _ in range(2):
            cx = random.randint(80, max(81, w - 80))
            cy = random.randint(80, max(81, h - 80))
            kleur = random.choice(VUURWERK_KLEUREN)
            for _ in range(random.randint(12, 20)):
                hoek = random.uniform(0, 2 * math.pi)
                snelheid = random.uniform(1.5, 4.5)
                dx = snelheid * math.cos(hoek)
                dy = snelheid * math.sin(hoek)
                item = self._vuurwerk_canvas.create_oval(
                    cx, cy, cx + 4, cy + 4,
                    fill=kleur, outline="",
                )
                self._vonken.append({
                    "id": item, "x": cx, "y": cy,
                    "dx": dx, "dy": dy, "leven": 0,
                    "max_leven": random.randint(20, 35),
                    "kleur": kleur,
                })

        nieuwe_lijst = []
        for vonk in self._vonken:
            vonk["leven"] += 1
            vonk["x"] += vonk["dx"]
            vonk["y"] += vonk["dy"]
            vonk["dy"] += 0.08

            if vonk["leven"] >= vonk["max_leven"]:
                try:
                    self._vuurwerk_canvas.delete(vonk["id"])
                except tk.TclError:
                    pass
                continue

            try:
                self._vuurwerk_canvas.coords(
                    vonk["id"], vonk["x"], vonk["y"],
                    vonk["x"] + 4, vonk["y"] + 4,
                )
                if vonk["leven"] > vonk["max_leven"] * 0.6:
                    vonk["kleur"] = self._donkerder(
                        vonk["kleur"], 0.92
                    )
                    self._vuurwerk_canvas.itemconfig(
                        vonk["id"], fill=vonk["kleur"]
                    )
            except tk.TclError:
                continue
            nieuwe_lijst.append(vonk)

        self._vonken = nieuwe_lijst
        self._animeer_naam(w, h)
        self._vuurwerk_job = self._vuurwerk_win.after(
            40, self._vuurwerk_frame
        )

    def _animeer_naam(self, w: int, h: int) -> None:
        if not self._naam_tekst or self._naam_item_hoofd is None:
            return

        if self._naam_doel_grootte == 0:
            self._naam_doel_grootte = max(60, min(160, h // 6))

        if self._naam_fase == "groeien":
            self._naam_grootte += max(2, self._naam_doel_grootte // 20)
            if self._naam_grootte >= self._naam_doel_grootte:
                self._naam_grootte = self._naam_doel_grootte
                self._naam_fase = "pulseren"
        else:
            self._naam_puls_teller += 1
            offset = int(6 * math.sin(self._naam_puls_teller * 0.2))
            self._naam_grootte = self._naam_doel_grootte + offset

        nieuw_font = ("Segoe UI", self._naam_grootte, "bold")
        try:
            self._vuurwerk_canvas.itemconfig(
                self._naam_item_hoofd, font=nieuw_font
            )
            self._vuurwerk_canvas.itemconfig(
                self._naam_item_schaduw, font=nieuw_font
            )
            kleur = random.choice(VUURWERK_KLEUREN)
            self._vuurwerk_canvas.itemconfig(
                self._naam_item_hoofd, fill=kleur
            )
        except tk.TclError:
            pass

    def _donkerder(self, hex_kleur: str, factor: float) -> str:
        hex_kleur = hex_kleur.lstrip("#")
        r = int(int(hex_kleur[0:2], 16) * factor)
        g = int(int(hex_kleur[2:4], 16) * factor)
        b = int(int(hex_kleur[4:6], 16) * factor)
        return f"#{r:02x}{g:02x}{b:02x}"

    def _stop_vuurwerk(self) -> None:
        if self._vuurwerk_job is not None:
            try:
                if self._vuurwerk_win is not None:
                    self._vuurwerk_win.after_cancel(self._vuurwerk_job)
                else:
                    self.root.after_cancel(self._vuurwerk_job)
            except Exception:
                pass
            self._vuurwerk_job = None

        if self._vuurwerk_win is not None:
            try:
                self._vuurwerk_win.attributes("-topmost", False)
            except tk.TclError:
                pass
            try:
                self._vuurwerk_win.destroy()
            except tk.TclError:
                pass
            self._vuurwerk_win = None

        if self._vuurwerk_canvas is not None:
            try:
                self._vuurwerk_canvas.destroy()
            except tk.TclError:
                pass
            self._vuurwerk_canvas = None

        self._vonken.clear()
        self._naam_item_hoofd = None
        self._naam_item_schaduw = None

    # ============================================================
    # FLITS + STATUS + PROGRESS
    # ============================================================
    def _flits(self, persoon_id: int, kleur: str) -> None:
        w = self._rij_widgets.get(persoon_id)
        if not w:
            return
        origineel = {
            "naam": w["naam"].cget("background"),
            "dag": w["dag"].cget("background"),
            "opm": w["opm"].cget("background"),
        }
        for widget in (w["naam"], w["dag"], w["opm"]):
            widget.configure(background=kleur)

        def herstel():
            for naam, bg in origineel.items():
                try:
                    w[naam].configure(background=bg)
                except tk.TclError:
                    pass

        self.root.after(400, herstel)

    def _update_status_balk(self) -> None:
        if not self.geselecteerde_groep:
            self.label_status["text"] = ""
            return
        if self.aantal_aanwezig == 0:
            self.label_status["text"] = "Geen techniekers aanwezig"
            self.label_status["foreground"] = TEXT_MUTED
        elif self.aantal_aanwezig == 1:
            self.label_status["text"] = "1 technieker aanwezig"
            self.label_status["foreground"] = SUCCESS
        else:
            self.label_status["text"] = (
                f"{self.aantal_aanwezig} techniekers aanwezig"
            )
            self.label_status["foreground"] = SUCCESS

    def _start_progress_animatie(self) -> None:
        if self._progress_job is not None:
            try:
                self.root.after_cancel(self._progress_job)
            except Exception:
                pass
            self._progress_job = None
        self.prog_var.set(0)

        def stap(waarde: int = 0) -> None:
            if waarde >= 100:
                self._progress_job = self.root.after(
                    250, self._reset_progress
                )
                return
            self.prog_var.set(waarde)
            self._progress_job = self.root.after(8, stap, waarde + 10)

        stap()

    def _reset_progress(self) -> None:
        self.prog_var.set(0)
        self._progress_job = None

    def _melding(self, tekst: str) -> None:
        self.label_terug["text"] = tekst

    def _open_db_editor(self) -> None:
        from .db_editor import DatabaseEditor
        editor = DatabaseEditor(self.root, self.db, self.groepen)
        self.root.wait_window(editor)
        self._herbouw_lijst_indien_nodig()

    def _herbouw_lijst_indien_nodig(self) -> None:
        if not self.geselecteerde_groep:
            return
        self.personen = self.db.per_groep(self.geselecteerde_groep)
        for p in self.personen:
            p.aangemeld = self.db.is_al_aangemeld_vandaag(p.id)
        self.aantal_aanwezig = sum(
            1 for p in self.personen if p.aangemeld
        )
        self._herbouw_lijst()
        self._update_status_balk()

    def _exit(self) -> None:
        if messagebox.askquestion(
            "Afsluiten", "Bent u zeker?", icon="warning"
        ) == "yes":
            self.root.destroy()

    def _toon_about(self) -> None:
        messagebox.showinfo(
            "Over",
            "Online Analyse Basf\n"
            "Aanwezigheidsregistratie techniekers\n\n"
            "Versie 1.0.0 — gemaakt door Christoph Kenens",
        )


def start(
    db: Database,
    speaker: Speaker,
    groepen: list[str],
    cfg: ConfigManager,
) -> None:
    root = tk.Tk()
    AanmeldApp(root, db, speaker, groepen, cfg)
    root.mainloop()