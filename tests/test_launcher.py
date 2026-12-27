import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from launcher.models import Bookmark, validate_url
from launcher.service import BookmarkService
from launcher.storage import BookmarkStore, StoreError


class LauncherTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "data" / "bookmarks.json"
        self.store = BookmarkStore(self.path)
        self.store.initialize()
        self.service = BookmarkService(self.store)

    def test_initialize_and_preserve_existing(self):
        self.assertEqual(self.store.load(), [])
        self.service.add("GitHub", "https://github.com")
        self.store.initialize()
        self.assertEqual(len(self.store.load()), 1)

    def test_add_and_reload(self):
        item = self.service.add(" GitHub ", " https://github.com ")
        self.assertEqual(item.title, "GitHub")
        self.assertEqual(self.store.load()[0], item)
        self.assertEqual(json.loads(self.path.read_text(encoding="utf-8"))["schema_version"], 1)

    def test_invalid_inputs(self):
        for title, url in [("", "https://example.com"), ("X", "not a URL"), ("X", "ftp://example.com")]:
            with self.subTest(title=title, url=url), self.assertRaises(ValueError):
                self.service.add(title, url)
        self.assertEqual(self.store.load(), [])

    def test_url_port_validation(self):
        with self.assertRaises(ValueError):
            validate_url("https://example.com:bad")

    def test_search_favorite_and_delete(self):
        a = self.service.add("Alpha", "https://alpha.example")
        b = self.service.add("Beta", "https://beta.example")
        self.service.toggle_favorite(b.id)
        self.assertEqual(self.service.search()[0].id, b.id)
        self.assertEqual(self.service.search("ALP")[0].id, a.id)
        self.assertEqual(len(self.service.search("example")), 2)
        self.service.delete(a.id)
        self.assertEqual(len(self.store.load()), 1)
        self.assertTrue(self.store.load()[0].favorite)

    def test_unknown_id(self):
        with self.assertRaises(KeyError):
            self.service.delete("missing")
        with self.assertRaises(KeyError):
            self.service.toggle_favorite("missing")

    def test_edit_preserves_identity_and_favorite(self):
        item = self.service.add("Old", "https://example.com")
        self.service.toggle_favorite(item.id)
        self.service.edit(item.id, " New ", "https://example.org")
        saved = self.store.load()[0]
        self.assertEqual((saved.id, saved.title, saved.url), (item.id, "New", "https://example.org"))
        self.assertTrue(saved.favorite)
        self.assertEqual(saved.created_at, item.created_at)

    def test_invalid_edit_preserves_record(self):
        item = self.service.add("Old", "https://example.com")
        with self.assertRaises(ValueError):
            self.service.edit(item.id, "", "https://example.org")
        with self.assertRaises(ValueError):
            self.service.edit(item.id, "New", "invalid")
        with self.assertRaises(KeyError):
            self.service.edit("missing", "New", "https://example.org")
        self.assertEqual(self.store.load()[0], item)

    def test_open_delegates_to_browser(self):
        item = self.service.add("Example", "https://example.com")
        with patch("launcher.service.webbrowser.open", return_value=True) as browser:
            self.assertTrue(self.service.open(item.id))
            browser.assert_called_once_with("https://example.com", new=2)

    def test_corrupt_file_is_preserved(self):
        self.path.write_text("{broken", encoding="utf-8")
        with self.assertRaises(StoreError):
            self.store.initialize()
        self.assertEqual(self.path.read_text(encoding="utf-8"), "{broken")

    def test_failed_save_does_not_change_memory(self):
        with patch.object(self.store, "save", side_effect=StoreError("disk error")):
            with self.assertRaises(StoreError):
                self.service.add("Example", "https://example.com")
        self.assertEqual(self.service.items, [])
        self.assertEqual(self.store.load(), [])

    def test_invalid_record_is_rejected(self):
        self.path.write_text('{"schema_version": 1, "bookmarks": [{}]}', encoding="utf-8")
        with self.assertRaises(StoreError):
            self.store.load()


if __name__ == "__main__":
    unittest.main()
