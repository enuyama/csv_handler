import os
from pathlib import Path

BASE_DIR = Path(os.environ.get("PARKING_BASE_DIR", "D:/ParkingSystem"))

DATA_DIR = BASE_DIR / "data"
UNLINKED_CSV = DATA_DIR / "unlinked" / "unlinked_vehicles.csv"
LINKED_CSV = DATA_DIR / "linked" / "linked_settlement.csv"
ARCHIVE_DIR = DATA_DIR / "archive"

