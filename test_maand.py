from app.config_manager import ConfigManager
from app.database import Database
from app.google_sheet_reader import haal_maand_data_op_voor_overzicht
from pathlib import Path

def main():
    base = Path(__file__).parent
    cfg = ConfigManager(base / "config.ini")
    db = Database(base / cfg.get("DATABASE", "pad", fallback="data/techniekers.db"))
    
    url = cfg.get_sheet_url()
    gid = cfg.get_gid_voor_cluster("ESA/TAU")
    mapping = cfg.get_naam_mapping()

    print(f"URL: {url}")
    print(f"GID: {gid}")
    print("Data inlezen...")

    maand_titel, data_per_dag = haal_maand_data_op_voor_overzicht(url, gid, mapping)

    print(f"\n--- MAAND: {maand_titel} ---")
    if not data_per_dag:
        print("GEEN DATA GEVONDEN.")
        return

    # Print de eerste 5 dagen
    for d in sorted(data_per_dag.keys())[:5]:
        print(f"\nDatum: {d}")
        for naam, status in data_per_dag[d].items():
            if status != "Werken" and status != "":
                print(f"  {naam}: {status}")

if __name__ == "__main__":
    main()