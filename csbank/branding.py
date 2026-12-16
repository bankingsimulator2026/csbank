"""Logo lookup. Owner: Task 9.

Drop a PNG or GIF into  assets/logo/  to change the logo - no code changes needed.
"""
from pathlib import Path

from csbank.paths import LOGO_DIR

LOGO_EXTENSIONS = (".png", ".gif")


def find_logo_file(logo_dir=None):
    """Return the logo file path, or None. 'logo.png' wins, then any other .png/.gif."""
    folder = Path(logo_dir or LOGO_DIR)
    if not folder.is_dir():
        return None
    images = sorted(f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in LOGO_EXTENSIONS)
    for file in images:
        if file.stem.lower() == "logo":
            return file
    return images[0] if images else None
