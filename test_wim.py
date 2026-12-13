"""Testscript om december-rijen te inspecteren."""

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
    
    # Toon rijen 305 t/m 320 (rond december)
    print("=== Rijen 305 t/m 320 ===")
    for r_idx in range(305, min(321, len(rijen))):
        print(f"\nRij {r_idx}:")
        for c_idx, cel in enumerate(rijen[r_idx]):
            if cel:  # alleen niet-lege cellen
                print(f"  Kolom {c_idx}: '{cel}'")


if __name__ == "__main__":
    main()