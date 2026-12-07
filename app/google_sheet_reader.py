"""Leest de Google Spreadsheet uit via de publieke CSV-export."""

import csv
import datetime
import io
import re
import ssl
import urllib.request
from typing import Dict, Tuple


_SSL_CONTEXT = ssl.create_default_context()
_SSL_CONTEXT.check_hostname = False
_SSL_CONTEXT.verify_mode = ssl.CERT_NONE


TEST_DAGEN_VOORUIT = 0


def vertaal_code(code: str) -> Tuple[str, str]:
    """Vertaalt de celwaarde naar (Status, Opmerking).
    Ondersteunt meerdere regels in één cel (gescheiden door een enter).
    """
    if not code:
        return "Werken", ""

    delen = str(code).strip().split("\n")
    hoofd_code = delen[0].strip()
    handmatige_opmerking = " ".join(
        [d.strip() for d in delen[1:]]
    ).strip()

    code_upper = hoofd_code.upper()
    status = "Werken"
    automatische_opmerking = ""

    if code_upper in ["X", "G"]:
        status = "Verlof"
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
            uur = int(uur_match.group(1))
            status = "Glijden"
            if uur < 12:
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
        print(f"[Sheet] Ongeldige GID: '{gid}' (moet een getal zijn)")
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


def haal_dagplanning_op(
    url: str, gid: str, naam_mapping: dict[str, str] | None = None
) -> Dict[str, Tuple[str, str]]:
    """Haalt de planning van vandaag op voor een specifiek tabblad (GID).

    naam_mapping: dict met afkortingen → volledige namen.
    """
    if not url or not gid:
        print("[Sheet] Geen URL of GID ingesteld.")
        return {}

    naam_mapping = naam_mapping or {}

    export_url = _url_naar_export(url, gid)
    if not export_url:
        return {}

    print(f"[Sheet] Ophalen van GID {gid}...")

    req = urllib.request.Request(
        export_url, headers={"User-Agent": "Mozilla/5.0"}
    )
    try:
        with urllib.request.urlopen(
            req, timeout=10, context=_SSL_CONTEXT
        ) as response:
            csv_data = response.read().decode("utf-8")
    except Exception as e:
        print(f"[Sheet] Fout bij ophalen: {e}")
        return {}

    lezer = csv.reader(io.StringIO(csv_data))
    rijen = list(lezer)
    if not rijen:
        return {}

    vandaag = datetime.date.today() + datetime.timedelta(
        days=TEST_DAGEN_VOORUIT
    )
    print(
        f"[Sheet] Zoeken naar datum {vandaag.day}-{vandaag.month} "
        f"(TEST_DAGEN_VOORUIT={TEST_DAGEN_VOORUIT})"
    )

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
        print(f"[Sheet] Kolom voor {vandaag.day}-{vandaag.month} niet gevonden.")
        return {}

    # Weekend-check
    for r_idx in range(len(rijen)):
        if vandaag_col_index < len(rijen[r_idx]):
            if _is_vandaag(rijen[r_idx][vandaag_col_index], vandaag):
                if (
                    r_idx + 1 < len(rijen)
                    and vandaag_col_index < len(rijen[r_idx + 1])
                ):
                    weekdag = (
                        rijen[r_idx + 1][vandaag_col_index]
                        .strip()
                        .lower()
                    )
                    if weekdag in ["za", "zo", "zat", "zon"]:
                        print(f"[Sheet] Datum is weekend. Geen data inlezen.")
                        return {}
                break

    print(f"[Sheet] Kolom index {vandaag_col_index}...")

    resultaat: Dict[str, Tuple[str, str]] = {}
    for r_idx in range(5, len(rijen)):
        rij = rijen[r_idx]
        if not rij:
            continue

        naam = ""
        for c_idx in range(min(2, len(rij))):
            val = rij[c_idx].strip()
            if val:
                naam = val
                break

        if not naam or naam.lower() in [
            "bezetting", "schoolvakantie", "totaal",
        ]:
            continue

                # Maak de mapping hoofdletterongevoelig
        db_naam = naam
        for afkorting, volledige_naam in naam_mapping.items():
            if afkorting.lower() == naam.lower():
                db_naam = volledige_naam
                print(f"  [Map] '{naam}' -> '{db_naam}'")
                break

        if vandaag_col_index < len(rij):
            tekst = rij[vandaag_col_index].strip()
            status, opmerking = vertaal_code(tekst)
            resultaat[db_naam] = (status, opmerking)

    return resultaat