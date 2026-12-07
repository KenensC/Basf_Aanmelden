"""Tkinter-UI — licht thema, vaste breedte, hoogte past zich automatisch aan."""

import math
import queue
import random
import threading
import time
import tkinter as tk
from datetime import datetime as dt
import datetime as date_module
from tkinter import messagebox, ttk
from typing import Optional

from .config_manager import ConfigManager
from .database import Database
from .google_sheet_reader import haal_dagplanning_op
from .models import Persoon
from .tts import Speaker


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
    "Verlof":          "#f97316",
    "Werken":          "#10b981",
    "Glijden":         "#3b82f6",
    "Opleiding":       "#8b5cf6",
    "Ziek":            "#ef4444",
    "Part-time rust":  "#eab308",
    "Flex":            "#0ea5e9",
    "Thuiswerk":       "#06b6d4",
    "China":           "#a855f7",
    "Thuis":           "#94a3b8",
    "":                "#64748b",
}

FONT_TITLE  = ("Segoe UI", 18, "bold")
FONT_HEADER = ("Segoe UI", 10, "bold")
FONT_NAME   = ("Segoe UI", 12, "bold")
FONT_BUTTON = ("Segoe UI", 9, "bold")
FONT_STATUS = ("Segoe UI", 27, "bold")
FONT_SMALL  = ("Segoe UI", 9)

KOL_NAAM      = 220
KOL_STATUS    = 110
KOL_DAG       = 120
KOL_OPMERKING = 200
RIJ_HOOGTE    = 44

TOTALE_LIJST_BREEDTE = KOL_NAAM + KOL_STATUS + KOL_DAG + KOL_OPMERKING
VENSTER_BREEDTE = TOTALE_LIJST_BREEDTE + 80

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
        self._herinnering_morgen = ""

        self._ui_queue: queue.Queue = queue.Queue()
        self._progress_job = None
        self._rij_widgets: dict[int, dict] = {}

        self._vuurwerk_win: Optional[tk.Toplevel] = None
        self._vuurwerk_canvas: Optional[tk.Canvas] = None
        self._vuurwerk_job = None
        self._vonken: list[dict] = []
        self._vuurwerk_start = dt.now()
        self._vuurwerk_duur = 8000

        self._naam_tekst = ""
        self._naam_item_hoofd = None
        self._naam_item_schaduw = None
        self._naam_grootte = 20
        self._naam_doel_grootte = 0
        self._naam_fase = "groeien"
        self._naam_puls_teller = 0

        self._sync_stop = threading.Event()

        self._bouw_ui()
        self._start_klok()
        self._poll_queue()
        self._start_google_sheet_thread()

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

        self.top_frame = tk.Frame(
            r, background=BG, width=TOTALE_LIJST_BREEDTE
        )
        self.top_frame.pack(padx=24, pady=(10, 4), anchor="w")
        self.top_frame.pack_propagate(False)

        self.top_frame.columnconfigure(0, minsize=KOL_NAAM)
        self.top_frame.columnconfigure(1, minsize=KOL_STATUS)
        self.top_frame.columnconfigure(2, minsize=KOL_DAG)
        self.top_frame.columnconfigure(3, minsize=KOL_OPMERKING)

        for i, (label, pad) in enumerate([
            ("NAAM", (0, 8)),
            ("STATUS", None),
            ("DAG", None),
            ("OPMERKING", (8, 0)),
        ]):
            anchor = "w" if i in (0, 3) else "center"
            padx = pad if pad else 0
            tk.Label(
                self.top_frame, text=label, font=FONT_HEADER,
                background=BG, foreground=TEXT_MUTED, anchor=anchor,
            ).grid(row=0, column=i, sticky="ew", padx=padx)

        self.middle_frame = tk.Frame(
            r, background=BG, width=TOTALE_LIJST_BREEDTE
        )
        self.middle_frame.pack(padx=24, pady=0, anchor="w")
        self.middle_frame.pack_propagate(False)

        self.middle_frame.columnconfigure(0, minsize=KOL_NAAM)
        self.middle_frame.columnconfigure(1, minsize=KOL_STATUS)
        self.middle_frame.columnconfigure(2, minsize=KOL_DAG)
        self.middle_frame.columnconfigure(3, minsize=KOL_OPMERKING)

        self.label_status = tk.Label(
            r, text="", font=FONT_STATUS,
            background=BG, foreground=TEXT,
            anchor="center", justify="center",
        )
        self.label_status.pack(fill=tk.X, pady=(16, 4))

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
        beheer_menu.add_command(
            label="Feestdagen beheren...",
            command=self._open_feestdagen,
        )
        beheer_menu.add_command(
            label="Naam-mapping beheren...",
            command=self._open_naam_mapping,
        )
        beheer_menu.add_separator()
        beheer_menu.add_command(
            label="Instellingen (Google Sheet)...",
            command=self._open_settings,
        )
        beheer_menu.add_command(
            label="Sync Google Sheet nu",
            command=lambda: threading.Thread(
                target=self._sync_google_sheet, daemon=True
            ).start(),
        )

        about_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=about_menu)
        about_menu.add_command(label="Over...", command=self._toon_about)

    # ============================================================
    # VENSTERHOOGTE
    # ============================================================
    def _pas_venster_aan(self, aantal_rijen: int) -> None:
        if aantal_rijen == 0:
            self.middle_frame.configure(height=1)
        else:
            self.middle_frame.update_idletasks()
            self.middle_frame.configure(
                height=self.middle_frame.winfo_reqheight()
            )

        self.root.update_idletasks()
        benodigde_hoogte = self.root.winfo_reqheight()
        self.root.geometry(f"{VENSTER_BREEDTE}x{benodigde_hoogte}")

    # ============================================================
    # KLOK + QUEUE
    # ============================================================
    def _start_klok(self) -> None:
        self._tick_klok()

    def _tick_klok(self) -> None:
        self.label_datum["text"] = dt.now().strftime(
            "%d-%m-%Y  ·  %H:%M:%S"
        )
        self.root.after(1000, self._tick_klok)

    def _poll_queue(self) -> None:
        try:
            while True:
                soort, payload = self._ui_queue.get_nowait()
                if soort == "refresh":
                    self._herbouw_lijst_indien_nodig()
                elif soort == "melding":
                    self.label_terug["text"] = payload
        except queue.Empty:
            pass
        self.root.after(200, self._poll_queue)

    # ============================================================
    # GOOGLE SHEET SYNC
    # ============================================================
    def _start_google_sheet_thread(self) -> None:
        def loop():
            time.sleep(2)
            while not self._sync_stop.is_set():
                try:
                    self._sync_google_sheet()
                except Exception as e:
                    print(f"[Sync] Onverwachte fout: {e}")
                interval_sec = self.cfg.get_sync_interval_min() * 60
                time.sleep(interval_sec)

        threading.Thread(target=loop, daemon=True).start()

    def _sync_google_sheet(self) -> None:
        url = self.cfg.get_sheet_url()
        if not url or not self.geselecteerde_groep:
            return

        gid = self.cfg.get_gid_voor_cluster(self.geselecteerde_groep)
        if not gid:
            return

        print(f"[Sync] Ophalen voor cluster {self.geselecteerde_groep} (GID: {gid})...")

        naam_mapping = self.cfg.get_naam_mapping()
        planning = haal_dagplanning_op(url, gid, naam_mapping)

        self.db.reset_alle_dag_statussen()

        vandaag = date_module.date.today() + date_module.timedelta(days=0)
        datum_vandaag = vandaag.isoformat()
        datum_morgen = (vandaag + date_module.timedelta(days=1)).isoformat()

        feestdag_vandaag = self.db.is_feestdag(datum_vandaag)
        feestdag_morgen = self.db.is_feestdag(datum_morgen)

        is_weekend = vandaag.weekday() >= 5

        basis_status = ""
        basis_opmerking = ""

        if feestdag_vandaag:
            basis_status = "Thuis"
            basis_opmerking = feestdag_vandaag
        elif is_weekend:
            basis_status = "Thuis"
            basis_opmerking = "Weekend"

        updates = 0
        if basis_status:
            for p in self.personen:
                self.db.update_dag_status_per_naam(
                    p.volledige_naam, basis_status, basis_opmerking, self.geselecteerde_groep
                )
            updates = len(self.personen)
        elif planning:
            for naam, (status, opmerking) in planning.items():
                if self.db.update_dag_status_per_naam(naam, status, opmerking, self.geselecteerde_groep):
                    updates += 1

        self._herinnering_morgen = ""
        if feestdag_morgen:
            self._herinnering_morgen = f"Morgen: {feestdag_morgen}"

        print(f"[Sync] {updates} techniekers bijgewerkt. "
              f"(Status: {basis_status or 'Normaal'})")

        self._ui_queue.put(("refresh", None))

    def _open_settings(self) -> None:
        from .settings_dialog import SettingsDialog
        SettingsDialog(self.root, self.cfg, self.groepen)
        self.speaker.set_liedje_naam(self.cfg.get_verjaardagslied())
        threading.Thread(
            target=self._sync_google_sheet, daemon=True
        ).start()

    def _open_feestdagen(self) -> None:
        from .feestdagen_dialog import FeestdagenDialog
        FeestdagenDialog(self.root, self.db)
        self._sync_google_sheet()

    def _open_naam_mapping(self) -> None:
        from .naam_mapping_dialog import NaamMappingDialog
        NaamMappingDialog(self.root, self.cfg)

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
        for p in self.personen:
            p.aangemeld = self.db.is_al_aangemeld_vandaag(p.id)

        self.aantal_aanwezig = sum(1 for p in self.personen if p.aangemeld)
        self._herbouw_lijst()
        self._update_status_balk()

        threading.Thread(
            target=self._sync_google_sheet, daemon=True
        ).start()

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

    def _maak_rij(self, index: int, p: Persoon) -> None:
        jarig = p.is_jarig_vandaag()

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

        # --- Logica voor de knop ---
        # Als de persoon is aangemeld, heeft de normale groene status voorrang.
        # Alleen als de persoon NIET is aangemeld en JARIG is, tonen we de verjaardagsstatus.
        if p.aangemeld:
            bg, fg, tekst = SUCCESS, "#ffffff", "Aangemeld"
        elif jarig:
            bg, fg, tekst = BIRTHDAY, "#ffffff", "🎉 Jarig"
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

        dag_tekst = p.dag_status or "—"
        dag_kleur = KLEUR_PER_STATUS.get(p.dag_status, TEXT_MUTED)

        lbl_dag = tk.Label(
            self.middle_frame, text=dag_tekst, font=FONT_SMALL,
            background=BG, foreground=dag_kleur, anchor="center",
        )
        lbl_dag.grid(row=index, column=2, sticky="ew", pady=4)

        opmerking_tekst = p.dag_opmerking or ""
        if getattr(self, "_herinnering_morgen", "") and self.geselecteerde_groep == p.groep:
            if opmerking_tekst:
                opmerking_tekst = f"{opmerking_tekst} - {self._herinnering_morgen}"
            else:
                opmerking_tekst = self._herinnering_morgen

        lbl_opm = tk.Label(
            self.middle_frame, text=opmerking_tekst,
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
            p.aanmeld_tijd = dt.now()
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
    # VERJAARDAG + VUURWERK
    # ============================================================
    def _verjaardag_vieren(self, p: Persoon) -> None:
        self.speaker.feliciteer([p])
        self.root.after(1500, self.speaker.speel_verjaardagslied)
        self.root.after(
            400,
            lambda: self._start_vuurwerk_fullscreen(p.voornaam, 8000),
        )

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
        self._vuurwerk_start = dt.now()
        self._vuurwerk_duur = duur_ms

        self._vuurwerk_job = self._vuurwerk_win.after(
            0, self._vuurwerk_frame
        )

    def _vuurwerk_frame(self) -> None:
        if self._vuurwerk_canvas is None or self._vuurwerk_win is None:
            return

        verstreken = (
            dt.now() - self._vuurwerk_start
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

    # ============================================================
    # DATABASE-BEHEER
    # ============================================================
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

    # ============================================================
    # MENU-ACTIES
    # ============================================================
    def _exit(self) -> None:
        if messagebox.askquestion(
            "Afsluiten", "Bent u zeker?", icon="warning"
        ) == "yes":
            self._sync_stop.set()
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