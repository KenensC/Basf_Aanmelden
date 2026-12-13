"""Leest de Google Spreadsheet uit via de publieke CSV-export."""

import csv
import datetime
import io
import re
import ssl
import urllib.request
from typing import Dict, Tuple
import calendar

_SSL_CONTEXT = ssl.create_default_context()
_SSL_CONTEXT.check_hostname = False
_SSL_CONTEXT.verify_mode = ssl.CERT_NONE

TEST_DAGEN_VOORUIT = 0

MAANDEN = [
    "januari", "februari", "maart", "april", "mei", "juni", 
    "juli", "augustus", "september", "oktober", "november", "december"
]


def vertaal_code(code: str) -> Tuple[str, str]:
    if not code:
        return "Werken", ""

    delen = str(code).strip().split("\n")
    hoofd_code = delen[0].strip()
    handmatige_opmerking = " ".join([d.strip() for d in delen[1:]]).strip()

    code_upper = hoofd_code.upper()
    status = "Werken"
    automatische_opmerking = ""

    if code_upper in ["X", "G"]:
        status = "Verlof"
    elif code_upper == "V":
        status = "Vakbond"
    elif code_upper == "O":
        status = "Opleiding"
    elif code_upper == "Z":
        status = "Ziek"
    elif code_upper == "P":
        status = "Part-time rust"
    elif code_upper == "FLX":
        status = "Flex"
    elif code_upper == "THW":
        status = "Thuiswerk"
    elif code_upper == "C":
        status = "China"
    else:
        uur_match = re.search(r"(\d{1,2})", hoofd_code)
        if uur_match:
            status = "Glijden"
            if int(uur_match.group(1)) < 12:
                automatische_opmerking = f"Start om {hoofd_code}"
            else:
                automatische_opmerking = f"Stopt om {hoofd_code}"
        elif hoofd_code:
            status = "Werken"
            automatische_opmerking = hoofd_code

    if automatische_opmerking and handmatige_opmerking:
        eind_opmerking = f"{automatische_opmerking} - {handmatige_opmerking}"
    elif handmatige_opmerking:
        eind_opmerking = handmatige_opmerking
    else:
        eind_opmerking = automatische_opmerking

    return status, eind_opmerking


def _url_naar_export(url: str, gid: str) -> str:
    if not gid.isdigit():
        return ""
    match = re.search(r"/d/([a-zA-Z0-9\-_]+)", url)
    if not match:
        return ""
    sheet_id = match.group(1)
    return (
        f"https://docs.google.com/spreadsheets/d/"
        f"{sheet_id}/export?format=csv&gid={gid}"
    )


def _is_vandaag(cel_tekst: str, vandaag: datetime.date) -> bool:
    tekst = cel_tekst.strip().lower()
    if not tekst:
        return False

    dag_str = str(vandaag.day)
    maand_num = vandaag.month

    maand_namen = {
        1: ["jan", "januari", "january"],
        2: ["feb", "februari", "february"],
        3: ["mrt", "maart", "mar", "march"],
        4: ["apr", "april"],
        5: ["mei", "may"],
        6: ["jun", "juni", "june"],
        7: ["jul", "juli", "july"],
        8: ["aug", "augustus", "august"],
        9: ["sep", "september"],
        10: ["okt", "oktober", "oct", "october"],
        11: ["nov", "november"],
        12: ["dec", "december"],
    }

    for naam in maand_namen[maand_num]:
        if re.search(rf"\b0?{dag_str}\b", tekst) and naam in tekst:
            return True

    if re.search(rf"\b0?{dag_str}[/\-\.]0?{maand_num}\b", tekst):
        return True
    if re.search(rf"\b0?{maand_num}[/\-\.]0?{dag_str}\b", tekst):
        return True

    return False


def _haal_csv_data(url: str, gid: str):
    export_url = _url_naar_export(url, gid)
    if not export_url:
        return None

    req = urllib.request.Request(
        export_url, headers={"User-Agent": "Mozilla/5.0"}
    )
    try:
        with urllib.request.urlopen(
            req, timeout=10, context=_SSL_CONTEXT
        ) as response:
            csv_data = response.read().decode("utf-8")
            return list(csv.reader(io.StringIO(csv_data)))
    except Exception as e:
        print(f"[Sheet] Fout bij ophalen: {e}")
        return None


def haal_dagplanning_op(
    url: str, gid: str, naam_mapping: dict[str, str] | None = None
) -> Dict[str, Tuple[str, str]]:
    if not url or not gid:
        return {}
    naam_mapping = naam_mapping or {}
    rijen = _haal_csv_data(url, gid)
    if not rijen:
        return {}

    vandaag = datetime.date.today() + datetime.timedelta(days=TEST_DAGEN_VOORUIT)
    vandaag_col_index = -1

    for r_idx in range(len(rijen)):
        for c_idx, cel in enumerate(rijen[r_idx]):
            if not cel or not cel.strip():
                continue
            if _is_vandaag(cel, vandaag):
                vandaag_col_index = c_idx
                break
        if vandaag_col_index != -1:
            break

    if vandaag_col_index == -1:
        return {}

    resultaat: Dict[str, Tuple[str, str]] = {}
    for r_idx in range(len(rijen)):
        rij = rijen[r_idx]
        if not rij:
            continue

        naam = ""
        for c_idx in range(min(2, len(rij))):
            val = rij[c_idx].strip()
            if val:
                naam = val
                break

        if not naam or naam.lower() in ["bezetting", "schoolvakantie", "totaal", "verloflijst"] or naam.lower() in MAANDEN or naam.isdigit():
            continue

        db_naam = naam_mapping.get(naam, naam)
        if vandaag_col_index < len(rij):
            tekst = rij[vandaag_col_index].strip()
            status, opmerking = vertaal_code(tekst)
            resultaat[db_naam] = (status, opmerking)

    return resultaat


def haal_maand_data_op_voor_overzicht(
    url: str, gid: str, naam_mapping: dict[str, str] | None = None
) -> Tuple[str, Dict[datetime.date, Dict[str, Tuple[str, str]]]]:
    if not url or not gid:
        return "", {}
    naam_mapping = naam_mapping or {}
    rijen = _haal_csv_data(url, gid)
    if not rijen:
        return "", {}

    vandaag = datetime.date.today() + datetime.timedelta(days=TEST_DAGEN_VOORUIT)
    
    vandaag_col_index = -1
    for r_idx in range(len(rijen)):
        for c_idx, cel in enumerate(rijen[r_idx]):
            if not cel or not cel.strip():
                continue
            if _is_vandaag(cel, vandaag):
                vandaag_col_index = c_idx
                break
        if vandaag_col_index != -1:
            break

    if vandaag_col_index == -1:
        return "", {}

    start_col_index = vandaag_col_index - (vandaag.day - 1)
    _, aantal_dagen = calendar.monthrange(vandaag.year, vandaag.month)
    datums = [datetime.date(vandaag.year, vandaag.month, dag) for dag in range(1, aantal_dagen + 1)]
    
    maand_namen_nl = ["", "Januari", "Februari", "Maart", "April", "Mei", "Juni", "Juli", "Augustus", "September", "Oktober", "November", "December"]
    maand_titel = f"{maand_namen_nl[vandaag.month]} {vandaag.year}"

    resultaat = {}

    for i, d in enumerate(datums):
        if d.weekday() >= 5:
            resultaat[d] = {}
            continue

        col_idx = start_col_index + i
        dag_data = {}
        
        for r_idx in range(len(rijen)):
            rij = rijen[r_idx]
            if not rij or col_idx >= len(rij):
                continue
                
            naam = ""
            for c_idx in range(min(2, len(rij))):
                val = rij[c_idx].strip()
                if val:
                    naam = val
                    break
                    
            if not naam or naam.lower() in ["bezetting", "schoolvakantie", "totaal", "verloflijst"] or naam.lower() in MAANDEN or naam.isdigit():
                continue
                
            db_naam = naam_mapping.get(naam, naam)
            tekst = rij[col_idx].strip()
            status, opmerking = vertaal_code(tekst)
            dag_data[db_naam] = (status, opmerking)
            
        resultaat[d] = dag_data

    # --- CONVERSIE: Vervang enkel namen die exact in de mapping staan ---
    print("\n=== START CONVERSIE TEST ===")
    print("Inhoud van naam_mapping:")
    for k, v in naam_mapping.items():
        print(f"  '{k}' -> '{v}'")

    lower_mapping = {k.strip().lower(): v.strip() for k, v in naam_mapping.items()}

    eerste_datum = sorted(resultaat.keys())[0]
    print("\nEerste datum:", eerste_datum)
    print("Namen VOOR conversie:", list(resultaat[eerste_datum].keys()))

    for datum, dag_data in resultaat.items():
        nieuwe_dag_data = {}
        for naam, waarde in dag_data.items():
            if naam.strip().lower() in lower_mapping:
                nieuwe_naam = lower_mapping[naam.strip().lower()]
                print(f"CONVERSIE: '{naam}' -> '{nieuwe_naam}' op {datum}")
            else:
                nieuwe_naam = naam
            
            if nieuwe_naam in nieuwe_dag_data:
                bestaande_status, _ = nieuwe_dag_data[nieuwe_naam]
                if waarde[0] != "Werken":
                    nieuwe_dag_data[nieuwe_naam] = waarde
            else:
                nieuwe_dag_data[nieuwe_naam] = waarde
        resultaat[datum] = nieuwe_dag_data

    print("\nNamen NA conversie:", list(resultaat[eerste_datum].keys()))
    print("=== EINDE CONVERSIE TEST ===\n")

    return maand_titel, resultaat