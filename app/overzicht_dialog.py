"""Maandoverzicht van de planning (Canvas-versie met rasters)."""

import tkinter as tk
from tkinter import ttk
import datetime
import re

from .database import Database
from .config_manager import ConfigManager
from .google_sheet_reader import haal_maand_data_op_voor_overzicht

BG          = "#f5f7fa"
CARD        = "#ffffff"
TEXT        = "#1e293b"
TEXT_MUTED  = "#64748b"
ACCENT      = "#2563eb"
BORDER      = "#cbd5e1" 
WEEKEND     = "#e2e8f0" 
FEESTDAG    = "#fde68a" # Goudgeel voor feestdagen

KLEUR_VERLOF    = "#fef08a" 
KLEUR_ZIEK      = "#fecaca" 
KLEUR_OPLEIDING = "#bbf7d0" 
KLEUR_GLIJDEN   = "#bfdbfe" 
KLEUR_VAKBOND   = "#fbcfe8" # Roze voor vakbond

CEL_BREEDTE = 28    
CEL_HOOGTE  = 22    
NAAM_BREEDTE = 130  
HEADER_HOOGTE = 32  

def formatteer_uur(opmerking: str) -> str:
    match = re.search(r'(\d{1,2})(?:[uUh:]?)(\d{2})?', opmerking)
    if match:
        uur = match.group(1)
        minuten = match.group(2)
        if minuten and minuten != "00":
            return f"{uur}u{minuten}"
        return f"{uur}u"
    return "G"

class OverzichtDialog(tk.Toplevel):
    def __init__(self, parent, db: Database, cfg: ConfigManager, cluster: str):
        super().__init__(parent)
        self.db = db
        self.cfg = cfg
        self.cluster = cluster

        self.title(f"Maandoverzicht · {cluster}")
        self.configure(background=BG)
        self.transient(parent)
        self.grab_set()

        self._bouw()

    def _bouw(self):
        url = self.cfg.get_sheet_url()
        gid = self.cfg.get_gid_voor_cluster(self.cluster)
        mapping = self.cfg.get_naam_mapping()

        
        if not url or not gid:
            tk.Label(self, text="Geen Google Sheet ingesteld.", background=BG, font=("Segoe UI", 12)).pack(pady=20)
            return

        maand_titel, data_per_dag = haal_maand_data_op_voor_overzicht(url, gid, mapping)
        # Testprint("DEBUG: Maandoverzicht data_per_dag:")
        print(maand_titel,data_per_dag)
        if not data_per_dag:
            tk.Label(self, text="Geen data gevonden voor deze maand.", background=BG, font=("Segoe UI", 12)).pack(pady=20)
            return

        # Haal de feestdagen op uit de database
        feestdagen_db = self.db.get_alle_feestdagen()
        feestdagen_dict = {datum: omschr for datum, omschr in feestdagen_db}

        datums = sorted(data_per_dag.keys())

        personen_db = self.db.per_groep(self.cluster)
        namen_gesorteerd = [p.volledige_naam for p in personen_db]
        #testprint("DEBUG: Namen gesorteerd:", namen_gesorteerd)
        print(namen_gesorteerd)

        titel_label = tk.Label(self, text=maand_titel, font=("Segoe UI", 18, "bold"), background=BG, foreground=TEXT)
        titel_label.pack(pady=(10, 0))

        main_frame = tk.Frame(self, background=BG)
        main_frame.pack(padx=20, pady=10) 

        totaal_breedte = NAAM_BREEDTE + (len(datums) * CEL_BREEDTE)
        totaal_hoogte = HEADER_HOOGTE + (len(namen_gesorteerd) * CEL_HOOGTE)

        canvas = tk.Canvas(main_frame, background=CARD, highlightthickness=1, highlightbackground=BORDER, width=totaal_breedte, height=totaal_hoogte)
        canvas.pack(side=tk.LEFT, fill=tk.NONE, expand=False)

        # Headers
        for col, d in enumerate(datums):
            x1 = NAAM_BREEDTE + (col * CEL_BREEDTE)
            y1 = 0
            x2 = x1 + CEL_BREEDTE
            y2 = HEADER_HOOGTE
            
            is_weekend = d.weekday() >= 5
            is_feestdag = d.isoformat() in feestdagen_dict
            
            bg_kleur = WEEKEND if is_weekend else (FEESTDAG if is_feestdag else CARD)
            
            canvas.create_rectangle(x1, y1, x2, y2, fill=bg_kleur, outline=BORDER)
            
            weekdag = ["ma", "di", "wo", "do", "vr", "za", "zo"][d.weekday()]
            tekst = f"{weekdag}\n{d.day}"
            
            canvas.create_text(x1 + (CEL_BREEDTE/2), y1 + (HEADER_HOOGTE/2), text=tekst, font=("Segoe UI", 8, "bold"), fill=TEXT, justify="center")

        canvas.create_rectangle(0, 0, NAAM_BREEDTE, HEADER_HOOGTE, fill=CARD, outline=BORDER)
        canvas.create_text(NAAM_BREEDTE/2, HEADER_HOOGTE/2, text="NAAM", font=("Segoe UI", 9, "bold"), fill=TEXT)

        for row, naam in enumerate(namen_gesorteerd):
            y1 = HEADER_HOOGTE + (row * CEL_HOOGTE)
            y2 = y1 + CEL_HOOGTE

            canvas.create_rectangle(0, y1, NAAM_BREEDTE, y2, fill=CARD, outline=BORDER)
            canvas.create_text(10, y1 + (CEL_HOOGTE/2), text=naam, font=("Segoe UI", 9), fill=TEXT, anchor="w")

            db_delen = naam.lower().split(" ", 1)
            db_voornaam = db_delen[0]
            db_achternaam = db_delen[1] if len(db_delen) > 1 else ""

            for col, d in enumerate(datums):
                x1 = NAAM_BREEDTE + (col * CEL_BREEDTE)
                x2 = x1 + CEL_BREEDTE
                
                is_weekend = d.weekday() >= 5
                is_feestdag = d.isoformat() in feestdagen_dict
                
                # Als het weekend of feestdag is, vullen we de cel direct met de juiste kleur
                if is_weekend or is_feestdag:
                    bg_kleur = WEEKEND if is_weekend else FEESTDAG
                    canvas.create_rectangle(x1, y1, x2, y2, fill=bg_kleur, outline=BORDER)
                    continue

                status = ""
                opmerking = ""
                dag_data = data_per_dag.get(d, {})
                
                # ROBUUSTE MATCHING VOOR WIM E.A.
                if naam in dag_data:
                    status, opmerking = dag_data[naam]
                else:
                    for sheet_naam, (st, opm) in dag_data.items():
                        sheet_delen = sheet_naam.lower().split(" ", 1)
                        sheet_voornaam = sheet_delen[0]
                        sheet_achternaam = sheet_delen[1] if len(sheet_delen) > 1 else ""

                        # Match: voornaam moet kloppen, en achternaam moet beginnen met de sheet-achternaam
                        # (Dit voorkomt dat "Wim De Bruyn" matcht met een andere Wim)
                        if db_voornaam == sheet_voornaam:
                            if not sheet_achternaam or db_achternaam.startswith(sheet_achternaam):
                                status, opmerking = st, opm
                                break
                
                bg_kleur = CARD
                tekst_te_tonen = ""
                
                if status == "Verlof":
                    bg_kleur = KLEUR_VERLOF
                    tekst_te_tonen = "V"
                elif status == "Ziek":
                    bg_kleur = KLEUR_ZIEK
                    tekst_te_tonen = "Z"
                elif status == "Opleiding":
                    bg_kleur = KLEUR_OPLEIDING
                    tekst_te_tonen = "O"
                elif status == "Glijden":
                    bg_kleur = KLEUR_GLIJDEN
                    tekst_te_tonen = formatteer_uur(opmerking)
                elif status == "Thuiswerk":
                    bg_kleur = "#e0f2fe" 
                    tekst_te_tonen = "T"
                elif status == "Vakbond":
                    bg_kleur = KLEUR_VAKBOND
                    tekst_te_tonen = "VB" # Of "V" als je dat liever hebt
                elif status and status != "Werken":
                    tekst_te_tonen = status[:1]
                
                canvas.create_rectangle(x1, y1, x2, y2, fill=bg_kleur, outline=BORDER)
                
                if tekst_te_tonen:
                    canvas.create_text(x1 + (CEL_BREEDTE/2), y1 + (CEL_HOOGTE/2), text=tekst_te_tonen, font=("Segoe UI", 8, "bold"), fill="#000000")

        self.update_idletasks()
        venster_breedte = main_frame.winfo_reqwidth() + 40
        venster_hoogte = titel_label.winfo_reqheight() + main_frame.winfo_reqheight() + 80
        self.geometry(f"{venster_breedte}x{venster_hoogte}")

        btn_frame = tk.Frame(self, background=BG)
        btn_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        tk.Button(btn_frame, text="Sluiten", background=CARD, foreground=TEXT, font=("Segoe UI", 10), bd=0, padx=15, pady=6, command=self.destroy).pack(side=tk.RIGHT)