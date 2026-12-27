import tkinter as tk
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from launcher.storage import BookmarkStore
from launcher.ui import LauncherWindow


class DesktopFlowTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Desktop display unavailable: {exc}")
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.store = BookmarkStore(Path(self.temp.name) / "bookmarks.json")
        self.store.initialize()
        self.window = LauncherWindow(self.store, self.root)
        self.root.update_idletasks()

    def test_desktop_bookmark_flow(self):
        with patch("launcher.ui.simpledialog.askstring", side_effect=["GitHub", "https://github.com"]):
            self.window.add()
        item = self.store.load()[0]
        self.window.query.set("hub")
        self.assertEqual(self.window.list.get_children(), (item.id,))
        self.window.list.selection_set(item.id)
        self.window.favorite()
        self.assertTrue(self.store.load()[0].favorite)
        with patch("launcher.service.webbrowser.open", return_value=True) as browser:
            self.window.open()
            browser.assert_called_once_with("https://github.com", new=2)
        with patch("launcher.ui.messagebox.askyesno", return_value=True):
            self.window.delete()
        self.assertEqual(self.store.load(), [])
        self.assertEqual(self.window.list.get_children(), ())

    def test_edit_and_empty_states(self):
        self.assertIn("No bookmarks", self.window.status.get())
        self.assertTrue(all(button.instate(["disabled"]) for button in self.window.actions))
        item = self.window.service.add("Old", "https://example.com")
        self.window.refresh()
        self.window.query.set("unmatched")
        self.assertIn("No matches", self.window.status.get())
        self.window.query.set("")
        self.window.list.selection_set(item.id)
        with patch("launcher.ui.simpledialog.askstring", side_effect=["New", "https://example.org"]):
            self.window.edit()
        self.assertEqual(self.store.load()[0].title, "New")
        self.assertEqual(self.store.load()[0].url, "https://example.org")

    def test_window_is_resizable(self):
        self.assertEqual(self.root.resizable(), (1, 1))
        self.assertEqual(self.root.minsize(), (520, 320))
        self.root.attributes("-alpha", 0.0)
        self.root.deiconify()
        self.root.geometry("900x600")
        self.root.update()
        self.assertGreaterEqual(self.root.winfo_width(), 850)
        self.assertGreaterEqual(self.root.winfo_height(), 550)
        self.assertEqual(str(self.window.list.cget("selectmode")), "browse")


if __name__ == "__main__":
    unittest.main()
