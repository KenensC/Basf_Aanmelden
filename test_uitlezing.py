from pathlib import Path
from app.config_manager import ConfigManager
from app.database import Database
from app.google_sheet_reader import haal_maand_data_op_voor_overzicht

def main():
    base = Path(__file__).parent
    cfg = ConfigManager(base / "config.ini")
    db = Database(base / cfg.get("DATABASE", "pad", fallback="data/techniekers.db"))
    
    url = cfg.get_sheet_url()
    gid = cfg.get_gid_voor_cluster("ESA/TAM")
    
    print("Stap 1: Database uitlezen (namen die in de UI komen)")
    personen_db = db.per_groep("ESA/TAM")
    db_namen = [p.volledige_naam.lower() for p in personen_db]
    print(f"Gevonden in DB: {db_namen}\n")

    print("Stap 2: Google Sheet uitlezen (ruwe data)")
    maand_titel, data_per_dag = haal_maand_data_op_voor_overzicht(url, gid)
    if not data_per_dag:
        print("GEEN DATA uit de sheet. Fout in inlezen!")
        return
        
    print(f"Maand: {maand_titel}")
    print(f"Aantal dagen met data: {len(data_per_dag)}")
    
    # Pak de eerste dag met data
    eerste_dag = sorted(data_per_dag.keys())[0]
    print(f"\nData voor {eerste_dag}:")
    
    sheet_namen = list(data_per_dag[eerste_dag].keys())
    print(f"Gevonden in Sheet: {sheet_namen}\n")

    print("Stap 3: Vergelijken (Waarom matcht het niet?)")
    for db_naam in db_namen:
        # Zoek in de sheet data
        match_gevonden = False
        for sheet_naam in sheet_namen:
            if db_naam == sheet_naam.lower() or db_naam in sheet_naam.lower() or sheet_naam.lower() in db_naam:
                match_gevonden = True
                print(f"MATCH: DB '{db_naam}' <--> Sheet '{sheet_naam}'")
                break
        
        if not match_gevonden:
            print(f"GEEN MATCH: DB '{db_naam}' (staat niet in de sheet of heeft een andere spelling)")

if __name__ == "__main__":
    main()