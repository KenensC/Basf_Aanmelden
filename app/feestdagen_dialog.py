"""Beheer van wettelijke feestdagen."""

import tkinter as tk
from tkinter import messagebox, ttk

from .database import Database


BG      = "#f5f7fa"
CARD    = "#ffffff"
TEXT    = "#1e293b"
ACCENT  = "#2563eb"
SUCCESS = "#10b981"
DANGER  = "#ef4444"
BORDER  = "#e2e8f0"


class FeestdagenDialog(tk.Toplevel):
    def __init__(self, parent, db: Database):
        super().__init__(parent)
        self.db = db

        self.title("Wettelijke Feestdagen")
        self.configure(background=BG)
        self.geometry("560x520")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self._bouw()

    def _bouw(self):
        tk.Label(
            self, text="Wettelijke Feestdagen beheren",
            font=("Segoe UI", 14, "bold"),
            background=BG, foreground=ACCENT,
        ).pack(anchor="w", padx=20, pady=(20, 5))

        tk.Label(
            self,
            text="Voeg datums toe (JJJJ-MM-DD) met een omschrijving. "
                 "Op deze dagen wordt niemand verwacht.",
            font=("Segoe UI", 9),
            background=BG, foreground=TEXT,
            wraplength=500, justify="left",
        ).pack(anchor="w", padx=20, pady=(0, 15))

        frame_invoer = tk.Frame(self, background=BG)
        frame_invoer.pack(fill=tk.X, padx=20, pady=(0, 15))

        tk.Label(
            frame_invoer, text="Datum (JJJJ-MM-DD):",
            background=BG, foreground=TEXT,
            font=("Segoe UI", 9, "bold"),
        ).grid(row=0, column=0, sticky="w")

        self.datum_var = tk.StringVar()
        tk.Entry(
            frame_invoer, textvariable=self.datum_var,
            font=("Segoe UI", 10),
            bd=1, relief=tk.SOLID,
        ).grid(row=1, column=0, padx=(0, 8), ipady=5)

        tk.Label(
            frame_invoer, text="Omschrijving:",
            background=BG, foreground=TEXT,
            font=("Segoe UI", 9, "bold"),
        ).grid(row=0, column=1, sticky="w")

        self.omschr_var = tk.StringVar()
        tk.Entry(
            frame_invoer, textvariable=self.omschr_var,
            font=("Segoe UI", 10), width=25,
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
            frame_tree, columns=("datum", "omschr"),
            show="headings", height=10,
        )
        self.tree.heading("datum", text="Datum")
        self.tree.heading("omschr", text="Omschrijving")
        self.tree.column("datum", width=120, anchor="center")
        self.tree.column("omschr", width=380, anchor="w")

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
        for datum, omschr in self.db.get_alle_feestdagen():
            self.tree.insert("", "end", values=(datum, omschr))

    def _voeg_toe(self):
        datum = self.datum_var.get().strip()
        omschr = self.omschr_var.get().strip()

        if not datum or not omschr:
            messagebox.showerror(
                "Fout", "Vul zowel datum als omschrijving in.",
                parent=self,
            )
            return

        from datetime import date
        try:
            date.fromisoformat(datum)
        except ValueError:
            messagebox.showerror(
                "Fout",
                "Ongeldige datum. Gebruik het formaat JJJJ-MM-DD.",
                parent=self,
            )
            return

        self.db.voeg_feestdag_toe(datum, omschr)
        self._laad()
        self.datum_var.set("")
        self.omschr_var.set("")

    def _verwijder(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo(
                "Selectie",
                "Selecteer eerst een feestdag.",
                parent=self,
            )
            return
        datum, omschr = self.tree.item(sel[0], "values")
        if not messagebox.askyesno(
            "Verwijderen",
            f"Ben je zeker dat je de feestdag '{omschr}' ({datum}) "
            f"wil verwijderen?",
            parent=self,
        ):
            return
        self.db.verwijder_feestdag(datum)
        self._laad()