import datetime
from pathlib import Path
from app.config_manager import ConfigManager
from app.google_sheet_reader import _haal_csv_data, vertaal_code, _is_vandaag

def main():
    base = Path(__file__).parent
    cfg = ConfigManager(base / "config.ini")
    
    url = cfg.get_sheet_url()
    # We pakken de GID van ESA/TAM, want daar zit Wim De Bruyn
    gid = cfg.get_gid_voor_cluster("ESA/TAM")
    mapping = cfg.get_naam_mapping()

    if not url or not gid:
        print("URL of GID ontbreekt in config.ini")
        return

    print(f"URL: {url}")
    print(f"GID: {gid}")
    print("Data ophalen...")
    
    rijen = _haal_csv_data(url, gid)
    if not rijen:
        print("Kon geen CSV data ophalen.")
        return

    # We zoeken de kolom van 1 december van het huidige jaar
    jaar = datetime.date.today().year
    doel_datum = datetime.date(jaar, 12, 1)
    
    col_index = -1
    for r_idx in range(len(rijen)):
        for c_idx, cel in enumerate(rijen[r_idx]):
            if not cel or not cel.strip():
                continue
            if _is_vandaag(cel, doel_datum):
                col_index = c_idx
                break
        if col_index != -1:
            break

    if col_index == -1:
        print("Kon de kolom van 1 december niet vinden.")
        return

    print(f"\n--- Kolom van 1 december gevonden (index {col_index}) ---")
    print("Op zoek naar 'Wim' in de rijen...\n")

    for r_idx in range(len(rijen)):
        rij = rijen[r_idx]
        if not rij:
            continue
            
        # Zoek de naam in de eerste 2 kolommen
        naam = ""
        for c_idx in range(min(2, len(rij))):
            val = rij[c_idx].strip()
            if val:
                naam = val
                break
                
        # Als de naam 'Wim' bevat, printen we de details
        if "wim" in naam.lower():
            print(f"Gevonden op rij {r_idx}:")
            print(f"  Naam in sheet: '{naam}'")
            
            # Pas de mapping toe
            db_naam = mapping.get(naam, naam)
            print(f"  Naam na mapping: '{db_naam}'")
            
            # Lees de waarde uit de kolom van 1 december
            if col_index < len(rij):
                tekst = rij[col_index].strip()
                status, opmerking = vertaal_code(tekst)
                print(f"  Ruwe celwaarde: '{tekst}'")
                print(f"  Vertaald naar: Status='{status}', Opmerking='{opmerking}'")
            else:
                print("  Kolom valt buiten de rij-lengte.")
            print("-" * 40)

if __name__ == "__main__":
    main()