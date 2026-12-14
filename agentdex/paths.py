"""Repository paths used by every command."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SOURCE = DATA / "source"
BATCHES = DATA / "batches"
GENERATED = DATA / "generated"
CACHE = DATA / "cache"
DIST = ROOT / "dist"

SOURCE_ZIP = SOURCE / "jitendex-yomitan.zip"
SOURCE_LOCK = DATA / "source.lock.json"
FREQUENCY = DATA / "frequency.json"
CORE = DATA / "core.json"
SELECTION = DATA / "selection.json"
DEFINITIONS = DATA / "definitions.json"
TAG_CODES = DATA / "tag-codes.json"


def ensure_dirs() -> None:
    for path in (DATA, SOURCE, BATCHES, GENERATED, CACHE, DIST):
        path.mkdir(parents=True, exist_ok=True)
