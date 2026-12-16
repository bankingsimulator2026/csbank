"""Project folders in one place. Owner: Task 1 (Project Lead)."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DEFAULT_DATA_FILE = DATA_DIR / "accounts.json"
PASSPORT_DIR = DATA_DIR / "passports"
LOGO_DIR = BASE_DIR / "assets" / "logo"


def passport_dir_for(data_path=None):
    """Passport photos live in a 'passports' folder next to the data file."""
    return Path(data_path).parent / "passports" if data_path else PASSPORT_DIR
