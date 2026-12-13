"""Testscript om alle Wim-rijen in de sheet te vinden."""

from pathlib import Path
from app.config_manager import ConfigManager
from app.google_sheet_reader import _haal_csv_data


def main():
    base = Path(__file__).parent
    cfg = ConfigManager(base / "config.ini")
    
    url = cfg.get_sheet_url()
    gid = cfg.get_gid_voor_cluster("ESA/TAM")
    
    rijen = _haal_csv_data(url, gid)
    if not rijen:
        print("Kon CSV niet ophalen.")
        return
    
    print(f"Totaal aantal rijen: {len(rijen)}")
    print(f"Aantal kolommen in rij 0: {len(rijen[0]) if rijen else 0}")
    
    # Zoek de rij met '1-dec' in de datums
    datum_rij = -1
    for r_idx, rij in enumerate(rijen):
        if rij and any('1-dec' in str(cel).lower() for cel in rij if cel):
            datum_rij = r_idx
            print(f"\nDatums-rij gevonden op rij {r_idx}")
            break
    
    if datum_rij == -1:
        print("Kon datums-rij niet vinden.")
        return
    
    # Toon de datums-kolommen
    print("\nKolom-indexen van december:")
    for c_idx, cel in enumerate(rijen[datum_rij]):
        if cel and 'dec' in str(cel).lower():
            print(f"  {cel}: kolom {c_idx}")
    
    # Zoek alle rijen waar "Wim" in de eerste kolom staat
    print("\n=== Alle rijen met 'Wim' in de naam ===")
    for r_idx in range(len(rijen)):
        rij = rijen[r_idx]
        if not rij:
            continue
        
        naam = rij[0].strip() if rij else ""
        
        if "wim" not in naam.lower():
            continue
        
        print(f"\n--- Rij {r_idx}: Naam = '{naam}' ---")
        # Toon de waarden voor alle december-kolommen
        for c_idx, cel in enumerate(rijen[datum_rij]):
            if not cel or 'dec' not in str(cel).lower():
                continue
            if c_idx < len(rij):
                waarde = rij[c_idx].strip()
                if waarde:
                    print(f"  {cel}: '{waarde}'")


if __name__ == "__main__":
    main()