import tkinter as tk
from tkinter import ttk
import datetime
import re
from pathlib import Path

from app.database import Database
from app.config_manager import ConfigManager

def main():
    base = Path(__file__).parent
    cfg = ConfigManager(base / "config.ini")
    db = Database(base / cfg.get("DATABASE", "pad", fallback="data/techniekers.db"))
    name=cfg.get_naam_mapping()

    print(db)
    print(name)
    
    
if __name__ == "__main__":
    main()