from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
PICTURES_DIR = BASE_DIR / "pictures"
MEDIA_DIR = BASE_DIR / "media"

PICTURES_DIR.mkdir(exist_ok=True)
MEDIA_DIR.mkdir(exist_ok=True)