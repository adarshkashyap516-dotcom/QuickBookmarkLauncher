"""Versioned JSON bookmark repository."""
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import sleep

from .models import Bookmark, validate_url


def default_path() -> Path:
    base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    return base / "QuickBookmarkLauncher" / "bookmarks.json"


class StoreError(Exception):
    """The bookmark file could not be read or written."""


class BookmarkStore:
    def __init__(self, path: Path | None = None):
        self.path = path if path is not None else default_path()

    def initialize(self) -> None:
        if self.path.exists():
            self.load()
        else:
            self.save([])

    def load(self) -> list[Bookmark]:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(data, dict) or data.get("schema_version") != 1:
                raise ValueError("Unsupported bookmark file version.")
            rows = data["bookmarks"]
            if not isinstance(rows, list):
                raise ValueError("Invalid bookmark list.")
            result = []
            ids = set()
            for row in rows:
                item = Bookmark(**row)
                if (not isinstance(item.id, str) or not item.id or item.id in ids
                        or not isinstance(item.title, str) or not item.title.strip()
                        or not isinstance(item.url, str) or not isinstance(item.favorite, bool)
                        or not isinstance(item.created_at, str)):
                    raise ValueError("Invalid bookmark record.")
                validate_url(item.url)
                ids.add(item.id)
                result.append(item)
            return result
        except (OSError, ValueError, TypeError, KeyError) as exc:
            raise StoreError(f"Could not read {self.path}: {exc}") from exc

    def save(self, bookmarks: list[Bookmark]) -> None:
        temp = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            data = {"schema_version": 1, "bookmarks": [b.to_dict() for b in bookmarks]}
            with NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.path.parent,
                                    delete=False, suffix=".tmp") as f:
                temp = Path(f.name)
                json.dump(data, f, indent=2, ensure_ascii=False)
                f.write("\n")
            # Windows can briefly hold a file open during replacement.
            for attempt in range(5):
                try:
                    os.replace(temp, self.path)
                    break
                except PermissionError:
                    if os.name != "nt" or attempt == 4:
                        raise
                    sleep(0.03 * (attempt + 1))
        except (OSError, ValueError, TypeError) as exc:
            raise StoreError(f"Could not save {self.path}: {exc}") from exc
        finally:
            if temp is not None:
                try:
                    temp.unlink(missing_ok=True)
                except OSError:
                    pass
