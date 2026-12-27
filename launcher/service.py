"""Bookmark operations independent of the desktop interface."""
from dataclasses import replace
import webbrowser

from .models import Bookmark
from .storage import BookmarkStore


class BookmarkService:
    def __init__(self, store: BookmarkStore):
        self.store = store
        self.items = store.load()

    def _commit(self, items: list[Bookmark]) -> None:
        self.store.save(items)
        self.items = items

    def search(self, query: str = "") -> list[Bookmark]:
        query = query.strip().casefold()
        matches = [b for b in self.items if query in b.title.casefold() or query in b.url.casefold()]
        return sorted(matches, key=lambda b: (not b.favorite, b.title.casefold()))

    def add(self, title: str, url: str) -> Bookmark:
        item = Bookmark.create(title, url)
        self._commit([*self.items, item])
        return item

    def delete(self, bookmark_id: str) -> None:
        if not any(b.id == bookmark_id for b in self.items):
            raise KeyError(bookmark_id)
        self._commit([b for b in self.items if b.id != bookmark_id])

    def edit(self, bookmark_id: str, title: str, url: str) -> None:
        if not any(b.id == bookmark_id for b in self.items):
            raise KeyError(bookmark_id)
        title = title.strip()
        if not title:
            raise ValueError("Enter a bookmark title.")
        from .models import validate_url
        url = validate_url(url)
        self._commit([replace(b, title=title, url=url) if b.id == bookmark_id else b
                      for b in self.items])

    def toggle_favorite(self, bookmark_id: str) -> None:
        if not any(b.id == bookmark_id for b in self.items):
            raise KeyError(bookmark_id)
        self._commit([replace(b, favorite=not b.favorite) if b.id == bookmark_id else b
                      for b in self.items])

    def open(self, bookmark_id: str) -> bool:
        item = next((b for b in self.items if b.id == bookmark_id), None)
        if item is None:
            raise KeyError(bookmark_id)
        return webbrowser.open(item.url, new=2)
