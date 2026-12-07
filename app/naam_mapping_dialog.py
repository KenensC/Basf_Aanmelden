"""Beheer van naam-mapping (afkortingen uit sheet → volledige DB-naam)."""

import tkinter as tk
from tkinter import messagebox, ttk

from .config_manager import ConfigManager


BG      = "#f5f7fa"
CARD    = "#ffffff"
TEXT    = "#1e293b"
ACCENT  = "#2563eb"
SUCCESS = "#10b981"
DANGER  = "#ef4444"
BORDER  = "#e2e8f0"


class NaamMappingDialog(tk.Toplevel):
    def __init__(self, parent, cfg: ConfigManager):
        super().__init__(parent)
        self.cfg = cfg

        self.title("Naam-mapping beheren")
        self.configure(background=BG)
        self.geometry("520x480")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self._bouw()

    def _bouw(self):
        tk.Label(
            self, text="Naam-mapping (afkortingen)",
            font=("Segoe UI", 14, "bold"),
            background=BG, foreground=ACCENT,
        ).pack(anchor="w", padx=20, pady=(20, 5))

        tk.Label(
            self,
            text=(
                "Sommige techniekers staan in de Google Sheet met een "
                "afkorting. Voeg hier de koppeling toe naar de volledige "
                "naam zoals die in de database staat."
            ),
            font=("Segoe UI", 9),
            background=BG, foreground=TEXT,
            wraplength=460, justify="left",
        ).pack(anchor="w", padx=20, pady=(0, 15))

        frame_invoer = tk.Frame(self, background=BG)
        frame_invoer.pack(fill=tk.X, padx=20, pady=(0, 15))

        tk.Label(
            frame_invoer, text="Afkorting in sheet:",
            background=BG, foreground=TEXT,
            font=("Segoe UI", 9, "bold"),
        ).grid(row=0, column=0, sticky="w")

        self.afkorting_var = tk.StringVar()
        tk.Entry(
            frame_invoer, textvariable=self.afkorting_var,
            font=("Segoe UI", 10), width=18,
            bd=1, relief=tk.SOLID,
        ).grid(row=1, column=0, padx=(0, 8), ipady=5)

        tk.Label(
            frame_invoer, text="Volledige naam in DB:",
            background=BG, foreground=TEXT,
            font=("Segoe UI", 9, "bold"),
        ).grid(row=0, column=1, sticky="w")

        self.volledig_var = tk.StringVar()
        tk.Entry(
            frame_invoer, textvariable=self.volledig_var,
            font=("Segoe UI", 10), width=22,
            bd=1, relief=tk.SOLID,
        ).grid(row=1, column=1, padx=(0, 8), ipady=5)

        tk.Button(
            frame_invoer, text="Toevoegen",
            background=SUCCESS, foreground="white",
            font=("Segoe UI", 10, "bold"),
            bd=0, padx=15, pady=6, cursor="hand2",
            command=self._voeg_toe,
        ).grid(row=1, column=2)

        frame_tree = tk.Frame(self, background=BG)
        frame_tree.pack(fill=tk.BOTH, expand=True, padx=20)

        self.tree = ttk.Treeview(
            frame_tree, columns=("afk", "voll"),
            show="headings", height=8,
        )
        self.tree.heading("afk", text="Afkorting")
        self.tree.heading("voll", text="Volledige naam")
        self.tree.column("afk", width=120, anchor="center")
        self.tree.column("voll", width=340, anchor="w")

        scroll = ttk.Scrollbar(
            frame_tree, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scroll.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        btn_frame = tk.Frame(self, background=BG)
        btn_frame.pack(fill=tk.X, padx=20, pady=15)

        tk.Button(
            btn_frame, text="Verwijder geselecteerde",
            background=DANGER, foreground="white",
            font=("Segoe UI", 10, "bold"),
            bd=0, padx=15, pady=6, cursor="hand2",
            command=self._verwijder,
        ).pack(side=tk.LEFT)

        tk.Button(
            btn_frame, text="Sluiten",
            background=CARD, foreground=TEXT,
            font=("Segoe UI", 10),
            bd=0, padx=15, pady=6, cursor="hand2",
            command=self.destroy,
        ).pack(side=tk.RIGHT)

        self._laad()

    def _laad(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for afk, voll in self.cfg.get_naam_mapping().items():
            self.tree.insert("", "end", values=(afk, voll))

    def _voeg_toe(self):
        afk = self.afkorting_var.get().strip()
        voll = self.volledig_var.get().strip()

        if not afk or not voll:
            messagebox.showerror(
                "Fout", "Vul zowel afkorting als volledige naam in.",
                parent=self,
            )
            return

        self.cfg.voeg_naam_mapping_toe(afk, voll)
        self._laad()
        self.afkorting_var.set("")
        self.volledig_var.set("")

    def _verwijder(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo(
                "Selectie", "Selecteer eerst een mapping.", parent=self,
            )
            return
        afk, _ = self.tree.item(sel[0], "values")
        if not messagebox.askyesno(
            "Verwijderen",
            f"Ben je zeker dat je de mapping '{afk}' wil verwijderen?",
            parent=self,
        ):
            return
        self.cfg.verwijder_naam_mapping(afk)
        self._laad()