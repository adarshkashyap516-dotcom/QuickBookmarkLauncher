"""Bookmark records and input validation."""
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from urllib.parse import urlsplit
from uuid import uuid4


def validate_url(url: str) -> str:
    url = url.strip()
    try:
        parts = urlsplit(url)
        valid = parts.scheme.lower() in {"http", "https"} and bool(parts.hostname)
        _ = parts.port
    except ValueError:
        valid = False
    if not valid or any(c.isspace() for c in url):
        raise ValueError("Enter a complete HTTP or HTTPS website address.")
    return url


@dataclass
class Bookmark:
    id: str
    title: str
    url: str
    favorite: bool
    created_at: str

    @classmethod
    def create(cls, title: str, url: str) -> "Bookmark":
        title = title.strip()
        if not title:
            raise ValueError("Enter a bookmark title.")
        return cls(str(uuid4()), title, validate_url(url), False,
                   datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> dict:
        return asdict(self)
