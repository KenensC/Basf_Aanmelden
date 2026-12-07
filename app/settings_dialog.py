"""Instellingenvenster voor de app: URL + GID per cluster + interval + liedje."""

import tkinter as tk
from tkinter import messagebox

from .config_manager import ConfigManager


BG      = "#f5f7fa"
CARD    = "#ffffff"
TEXT    = "#1e293b"
MUTED   = "#64748b"
ACCENT  = "#2563eb"
SUCCESS = "#10b981"
BORDER  = "#e2e8f0"


class SettingsDialog(tk.Toplevel):
    def __init__(
        self, parent, cfg: ConfigManager, groepen: list[str]
    ):
        super().__init__(parent)
        self.cfg = cfg
        self.groepen = groepen

        self.title("Instellingen")
        self.configure(background=BG)
        self.geometry("680x680")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self._bouw()

    def _bouw(self):
        # Titel
        tk.Label(
            self,
            text="Google Spreadsheet Koppeling",
            font=("Segoe UI", 14, "bold"),
            background=BG,
            foreground=ACCENT,
        ).pack(anchor="w", padx=20, pady=(20, 5))

        tk.Label(
            self,
            text=(
                "Plak hier de link van de Google Spreadsheet. Zorg dat "
                "de link op 'Iedereen met de link kan bekijken' staat.\n"
                "Vul daarna per cluster de GID (tabblad-nummer) in. Je "
                "vindt de GID achter '#gid=' in de URL."
            ),
            font=("Segoe UI", 9),
            background=BG,
            foreground=TEXT,
            wraplength=630,
            justify="left",
        ).pack(anchor="w", padx=20, pady=(0, 15))

        # --- URL ---
        tk.Label(
            self,
            text="Spreadsheet URL:",
            font=("Segoe UI", 10, "bold"),
            background=BG,
            foreground=TEXT,
        ).pack(anchor="w", padx=20, pady=(0, 4))

        self.url_var = tk.StringVar(value=self.cfg.get_sheet_url())
        tk.Entry(
            self,
            textvariable=self.url_var,
            font=("Segoe UI", 10),
            bd=1,
            relief=tk.SOLID,
        ).pack(fill=tk.X, padx=20, ipady=6)

        # --- GID per cluster ---
        tk.Frame(self, height=1, background=BORDER).pack(
            fill=tk.X, padx=20, pady=15
        )

        tk.Label(
            self,
            text="GID per cluster:",
            font=("Segoe UI", 10, "bold"),
            background=BG,
            foreground=TEXT,
        ).pack(anchor="w", padx=20, pady=(0, 8))

        self.gid_vars: dict[str, tk.StringVar] = {}

        gid_frame = tk.Frame(self, background=BG)
        gid_frame.pack(fill=tk.X, padx=20)

        for g in self.groepen:
            row = tk.Frame(gid_frame, background=BG)
            row.pack(fill=tk.X, pady=4)

            tk.Label(
                row,
                text=f"{g}:",
                font=("Segoe UI", 10),
                background=BG,
                foreground=TEXT,
                width=12,
                anchor="w",
            ).pack(side=tk.LEFT)

            var = tk.StringVar(value=self.cfg.get_gid_voor_cluster(g))
            self.gid_vars[g] = var

            tk.Entry(
                row,
                textvariable=var,
                font=("Segoe UI", 10),
                bd=1,
                relief=tk.SOLID,
            ).pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=5)

        # --- Sync-interval ---
        tk.Frame(self, height=1, background=BORDER).pack(
            fill=tk.X, padx=20, pady=15
        )

        tk.Label(
            self,
            text="Synchronisatie-interval (in minuten):",
            font=("Segoe UI", 10, "bold"),
            background=BG,
            foreground=TEXT,
        ).pack(anchor="w", padx=20, pady=(0, 4))

        tk.Label(
            self,
            text=(
                "Hoe vaak de app de Google Sheet opnieuw inleest. "
                "Minimum 1 minuut. Bijvoorbeeld 5 = elke 5 minuten."
            ),
            font=("Segoe UI", 9),
            background=BG,
            foreground=MUTED,
        ).pack(anchor="w", padx=20, pady=(0, 4))

        self.interval_var = tk.StringVar(
            value=str(self.cfg.get_sync_interval_min())
        )
        tk.Entry(
            self,
            textvariable=self.interval_var,
            font=("Segoe UI", 10),
            bd=1,
            relief=tk.SOLID,
        ).pack(anchor="w", padx=20, ipady=6, ipadx=20)

        # --- Verjaardagsliedje ---
        tk.Frame(self, height=1, background=BORDER).pack(
            fill=tk.X, padx=20, pady=15
        )

        tk.Label(
            self,
            text="Bestandsnaam verjaardagsliedje:",
            font=("Segoe UI", 10, "bold"),
            background=BG,
            foreground=TEXT,
        ).pack(anchor="w", padx=20, pady=(0, 4))

        tk.Label(
            self,
            text=(
                "Naam van het muziekbestand in de assets-map. "
                "Bijvoorbeeld: happy_birthday.mp3 (.mp3, .wav of .ogg)."
            ),
            font=("Segoe UI", 9),
            background=BG,
            foreground=MUTED,
        ).pack(anchor="w", padx=20, pady=(0, 4))

        self.liedje_var = tk.StringVar(
            value=self.cfg.get_verjaardagslied()
        )
        tk.Entry(
            self,
            textvariable=self.liedje_var,
            font=("Segoe UI", 10),
            bd=1,
            relief=tk.SOLID,
        ).pack(fill=tk.X, padx=20, ipady=6)

        # --- Knoppen ---
        btn_frame = tk.Frame(self, background=BG)
        btn_frame.pack(fill=tk.X, padx=20, pady=20)

        tk.Button(
            btn_frame,
            text="Annuleren",
            font=("Segoe UI", 10),
            background=CARD,
            foreground=TEXT,
            bd=0,
            padx=15,
            pady=8,
            cursor="hand2",
            command=self.destroy,
        ).pack(side=tk.RIGHT, padx=(10, 0))

        tk.Button(
            btn_frame,
            text="Opslaan",
            font=("Segoe UI", 10, "bold"),
            background=SUCCESS,
            foreground="white",
            bd=0,
            padx=15,
            pady=8,
            cursor="hand2",
            command=self._opslaan,
        ).pack(side=tk.RIGHT)

    def _opslaan(self):
        url = self.url_var.get().strip()
        self.cfg.set_sheet_url(url)

        for g, var in self.gid_vars.items():
            self.cfg.set_gid_voor_cluster(g, var.get().strip())

        # Interval valideren
        try:
            interval = int(self.interval_var.get().strip())
            if interval < 1:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Fout",
                "Interval moet een geheel getal van minstens 1 zijn.",
                parent=self,
            )
            return
        self.cfg.set_sync_interval_min(interval)

        # Liedje
        self.cfg.set_verjaardagslied(self.liedje_var.get().strip())

        messagebox.showinfo(
            "Opgeslagen",
            "De instellingen zijn opgeslagen. "
            "De wijzigingen worden direct toegepast.",
            parent=self,
        )
        self.destroy()