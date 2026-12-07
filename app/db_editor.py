"""Database-beheer — toevoegen, bewerken, verwijderen van techniekers."""

import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk
from typing import Optional

from .database import Database
from .models import Persoon

BG         = "#f5f7fa"
CARD       = "#ffffff"
TEXT       = "#1e293b"
TEXT_MUTED = "#64748b"
ACCENT     = "#2563eb"
DANGER     = "#ef4444"
SUCCESS    = "#10b981"
BORDER     = "#e2e8f0"

FONT_TITLE  = ("Segoe UI", 14, "bold")
FONT_NORMAL = ("Segoe UI", 10)
FONT_SMALL  = ("Segoe UI", 9)


class DatabaseEditor(tk.Toplevel):
    def __init__(self, parent: tk.Misc, db: Database, groepen: list[str]):
        super().__init__(parent)
        self.db = db
        self.groepen = groepen

        self.title("Database beheren")
        self.configure(background=BG)
        self.geometry("900x560")
        self.minsize(760, 480)
        self.transient(parent)
        self.grab_set()

        self._bouw()

    def _bouw(self) -> None:
        header = tk.Frame(self, background=BG)
        header.pack(fill=tk.X, padx=16, pady=(16, 8))
        tk.Label(
            header, text="Techniekers beheren", font=FONT_TITLE,
            background=BG, foreground=ACCENT,
        ).pack(side=tk.LEFT)

        tk.Button(
            header, text="+ Nieuwe technieker", font=FONT_NORMAL,
            background=ACCENT, foreground="white", bd=0,
            activebackground="#1e40af", activeforeground="white",
            padx=14, pady=6, cursor="hand2",
            command=self._nieuw,
        ).pack(side=tk.RIGHT)

        tk.Frame(self, height=1, background=BORDER).pack(fill=tk.X, padx=16)

        kolommen = ("id", "volgorde", "voornaam", "achternaam", "groep",
                    "verjaardag", "actief", "telefoon", "opmerking")
        koppen = {
            "id": "ID", "volgorde": "Volgorde", "voornaam": "Voornaam",
            "achternaam": "Achternaam", "groep": "Groep",
            "verjaardag": "Verjaardag", "actief": "Actief",
            "telefoon": "Telefoon", "opmerking": "Opmerking",
        }
        breedtes = {
            "id": 40, "volgorde": 70, "voornaam": 120, "achternaam": 130,
            "groep": 100, "verjaardag": 100, "actief": 60,
            "telefoon": 110, "opmerking": 200,
        }

        style = ttk.Style()
        try:
            style.theme_use("default")
        except tk.TclError:
            pass
        style.configure(
            "Editor.Treeview",
            background=CARD, fieldbackground=CARD, foreground=TEXT,
            rowheight=26, font=FONT_NORMAL,
        )
        style.configure(
            "Editor.Treeview.Heading",
            background=BG, foreground=TEXT_MUTED, font=FONT_SMALL,
        )

        frame_tree = tk.Frame(self, background=BG)
        frame_tree.pack(fill=tk.BOTH, expand=True, padx=16, pady=12)

        self.tree = ttk.Treeview(
            frame_tree, columns=kolommen, show="headings",
            style="Editor.Treeview", selectmode="browse",
        )
        for k in kolommen:
            self.tree.heading(k, text=koppen[k])
            self.tree.column(
                k, width=breedtes[k],
                anchor="w" if k in ("voornaam", "achternaam", "opmerking")
                else "center",
            )

        scroll = ttk.Scrollbar(
            frame_tree, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.bind("<Double-1>", lambda e: self._bewerk())

        knoppen = tk.Frame(self, background=BG)
        knoppen.pack(fill=tk.X, padx=16, pady=(0, 16))

        tk.Button(
            knoppen, text="Bewerken", font=FONT_NORMAL,
            background=CARD, foreground=TEXT, bd=0, padx=14, pady=6,
            cursor="hand2", command=self._bewerk,
        ).pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            knoppen, text="Verwijderen", font=FONT_NORMAL,
            background=DANGER, foreground="white", bd=0, padx=14, pady=6,
            activebackground="#b91c1c", activeforeground="white",
            cursor="hand2", command=self._verwijder,
        ).pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            knoppen, text="Sluiten", font=FONT_NORMAL,
            background=CARD, foreground=TEXT, bd=0, padx=14, pady=6,
            cursor="hand2", command=self.destroy,
        ).pack(side=tk.RIGHT)

        self._laad()

    def _laad(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)

        for p in self.db.alle_techniekers():
            self.tree.insert("", "end", values=(
                p.id, p.volgorde, p.voornaam, p.achternaam, p.groep,
                p.verjaardag.isoformat() if p.verjaardag else "",
                "ja" if p.actief else "nee",
                p.telefoon, p.opmerking,
            ))

    def _geselecteerde_id(self) -> Optional[int]:
        sel = self.tree.selection()
        if not sel:
            return None
        return int(self.tree.item(sel[0], "values")[0])

    def _nieuw(self) -> None:
        PersoonDialog(self, self.db, self.groepen, persoon=None,
                      on_save=self._laad)

    def _bewerk(self) -> None:
        pid = self._geselecteerde_id()
        if pid is None:
            messagebox.showinfo(
                "Selectie", "Selecteer eerst een technieker.", parent=self,
            )
            return
        persoon = next(
            (p for p in self.db.alle_techniekers() if p.id == pid), None
        )
        if not persoon:
            return
        PersoonDialog(self, self.db, self.groepen, persoon=persoon,
                      on_save=self._laad)

    def _verwijder(self) -> None:
        pid = self._geselecteerde_id()
        if pid is None:
            messagebox.showinfo(
                "Selectie", "Selecteer eerst een technieker.", parent=self,
            )
            return
        if not messagebox.askyesno(
            "Verwijderen",
            "Ben je zeker dat je deze technieker wil verwijderen?\n"
            "De aanwezigheidslog blijft bewaard.",
            parent=self,
        ):
            return
        self.db.verwijder(pid)
        self._laad()


class PersoonDialog(tk.Toplevel):
    def __init__(
        self,
        parent: tk.Misc,
        db: Database,
        groepen: list[str],
        persoon: Optional[Persoon],
        on_save,
    ):
        super().__init__(parent)
        self.db = db
        self.groepen = groepen
        self.persoon = persoon
        self.on_save = on_save

        self.title(
            "Technieker bewerken" if persoon else "Nieuwe technieker"
        )
        self.configure(background=BG)
        self.geometry("420x580") # Iets hoger voor het extra veld
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self._bouw()

    def _bouw(self) -> None:
        p = self.persoon

        velden = [
            ("Voornaam", "voornaam", p.voornaam if p else ""),
            ("Achternaam", "achternaam", p.achternaam if p else ""),
            ("Groep", "groep", p.groep if p else self.groepen[0]),
            ("Verjaardag (YYYY-MM-DD)", "verjaardag",
             p.verjaardag.isoformat() if p and p.verjaardag else ""),
            ("Telefoon", "telefoon", p.telefoon if p else ""),
            ("Opmerking", "opmerking", p.opmerking if p else ""),
            ("Volgorde (1 = bovenaan)", "volgorde", str(p.volgorde) if p else "999"),
        ]

        self._entries: dict[str, tk.Entry] = {}
        self._groep_var = tk.StringVar(value=velden[2][2])
        self._actief_var = tk.BooleanVar(value=p.actief if p else True)

        container = tk.Frame(self, background=BG)
        container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        container.columnconfigure(0, weight=1)

        for i, (label, sleutel, waarde) in enumerate(velden):
            tk.Label(
                container, text=label, font=FONT_NORMAL,
                background=BG, foreground=TEXT, anchor="w",
            ).grid(row=i * 2, column=0, sticky="w", pady=(8, 2))

            if sleutel == "groep":
                cb = ttk.Combobox(
                    container, textvariable=self._groep_var,
                    values=self.groepen, state="readonly",
                    font=FONT_NORMAL,
                )
                cb.grid(row=i * 2 + 1, column=0, sticky="ew", pady=(0, 4))
            else:
                e = tk.Entry(
                    container, font=FONT_NORMAL, bd=1, relief=tk.SOLID,
                )
                e.insert(0, waarde)
                e.grid(row=i * 2 + 1, column=0, sticky="ew", pady=(0, 4))
                self._entries[sleutel] = e

        tk.Checkbutton(
            container, text="Actief", variable=self._actief_var,
            background=BG, foreground=TEXT, font=FONT_NORMAL,
            activebackground=BG, selectcolor=CARD,
        ).grid(row=len(velden) * 2, column=0, sticky="w", pady=(8, 0))

        knoppen = tk.Frame(self, background=BG)
        knoppen.pack(fill=tk.X, padx=20, pady=(0, 16))

        tk.Button(
            knoppen, text="Annuleren", font=FONT_NORMAL,
            background=CARD, foreground=TEXT, bd=0, padx=14, pady=6,
            cursor="hand2", command=self.destroy,
        ).pack(side=tk.RIGHT, padx=(8, 0))

        tk.Button(
            knoppen, text="Opslaan", font=FONT_NORMAL,
            background=SUCCESS, foreground="white", bd=0, padx=14, pady=6,
            activebackground="#047857", activeforeground="white",
            cursor="hand2", command=self._opslaan,
        ).pack(side=tk.RIGHT)

    def _opslaan(self) -> None:
        voornaam = self._entries["voornaam"].get().strip()
        achternaam = self._entries["achternaam"].get().strip()
        groep = self._groep_var.get().strip()
        verj_str = self._entries["verjaardag"].get().strip()
        telefoon = self._entries["telefoon"].get().strip()
        opmerking = self._entries["opmerking"].get().strip()
        
        try:
            volgorde = int(self._entries["volgorde"].get().strip())
        except ValueError:
            messagebox.showerror("Fout", "Volgorde moet een getal zijn.", parent=self)
            return

        if not voornaam or not achternaam or not groep:
            messagebox.showerror(
                "Fout", "Voornaam, achternaam en groep zijn verplicht.",
                parent=self,
            )
            return

        verj = None
        if verj_str:
            try:
                verj = date.fromisoformat(verj_str)
            except ValueError:
                messagebox.showerror(
                    "Fout",
                    "Verjaardag moet het formaat YYYY-MM-DD hebben "
                    "(bv. 1985-05-17).",
                    parent=self,
                )
                return

        if self.persoon:
            self.persoon.voornaam = voornaam
            self.persoon.achternaam = achternaam
            self.persoon.groep = groep
            self.persoon.verjaardag = verj
            self.persoon.actief = self._actief_var.get()
            self.persoon.telefoon = telefoon
            self.persoon.opmerking = opmerking
            self.persoon.volgorde = volgorde
            self.db.update(self.persoon)
        else:
            nieuw = Persoon(
                id=None, voornaam=voornaam, achternaam=achternaam,
                groep=groep, verjaardag=verj, actief=self._actief_var.get(),
                telefoon=telefoon, opmerking=opmerking, volgorde=volgorde,
            )
            self.db.voeg_toe(nieuw)

        self.on_save()
        self.destroy()