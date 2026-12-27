"""Tkinter desktop interface."""
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import webbrowser

from .service import BookmarkService
from .storage import BookmarkStore, StoreError


class LauncherWindow:
    def __init__(self, store: BookmarkStore, root: tk.Tk | None = None):
        self.service = BookmarkService(store)
        self.root = root if root is not None else tk.Tk()
        self.root.title("Quick Bookmark Launcher")
        self.root.geometry("740x460")
        self.root.minsize(520, 320)
        self.query = tk.StringVar(self.root)
        frame = ttk.Frame(self.root, padding=20)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Quick Bookmark Launcher", font=("Segoe UI", 17, "bold")).pack(anchor="w")
        ttk.Label(frame, text="Search your saved websites").pack(anchor="w", pady=(4, 0))
        self.search = ttk.Entry(frame, textvariable=self.query)
        self.search.pack(fill="x", pady=(12, 12))
        table = ttk.Frame(frame)
        table.pack(fill="both", expand=True)
        table.rowconfigure(0, weight=1)
        table.columnconfigure(0, weight=1)
        self.list = ttk.Treeview(table, columns=("url",), show="tree headings", selectmode="browse")
        self.list.heading("#0", text="Bookmark")
        self.list.heading("url", text="Website")
        self.list.column("#0", width=210, minwidth=100)
        self.list.column("url", width=390, minwidth=120)
        self.list.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(table, orient="vertical", command=self.list.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.list.configure(yscrollcommand=scroll.set)
        self.status = tk.StringVar(self.root)
        ttk.Label(frame, textvariable=self.status).pack(anchor="w", pady=(8, 0))
        controls = ttk.Frame(frame)
        controls.pack(fill="x", pady=(12, 0))
        ttk.Button(controls, text="Add", command=self.add).pack(side="left")
        self.actions = []
        for label, command in [("Open", self.open), ("Edit", self.edit), ("Favorite", self.favorite), ("Delete", self.delete)]:
            button = ttk.Button(controls, text=label, command=command)
            button.pack(side="left", padx=(6, 0))
            self.actions.append(button)
        self.list.bind("<<TreeviewSelect>>", lambda _: self.update_actions())
        self.query.trace_add("write", lambda *_: self.refresh())
        self.root.bind("<Control-n>", lambda _: self.add())
        self.root.bind("<Control-f>", lambda _: self.search.focus_set())
        self.root.bind("<Control-e>", lambda _: self.edit())
        self.list.bind("<Return>", lambda _: self.open())
        self.list.bind("<Double-1>", lambda _: self.open())
        self.search.bind("<Down>", self.focus_results)
        self.refresh()
        self.search.focus_set()

    def refresh(self) -> None:
        self.list.delete(*self.list.get_children())
        matches = self.service.search(self.query.get())
        for b in matches:
            self.list.insert("", "end", iid=b.id, text=("★ " if b.favorite else "") + b.title, values=(b.url,))
        if not self.service.items:
            self.status.set("No bookmarks yet. Select Add to save your first link.")
        elif not matches:
            self.status.set("No matches. Try a different search.")
        else:
            self.status.set(f"{len(matches)} bookmark(s)")
        self.update_actions()

    def update_actions(self):
        state = ["!disabled"] if self.selected() else ["disabled"]
        for button in self.actions:
            button.state(state)

    def focus_results(self, _event=None):
        rows = self.list.get_children()
        if rows:
            self.list.selection_set(rows[0])
            self.list.focus(rows[0])
            self.list.focus_set()
        return "break"

    def selected(self) -> str | None:
        selection = self.list.selection()
        return selection[0] if selection else None

    def add(self) -> None:
        title = simpledialog.askstring("Add bookmark", "Bookmark title", parent=self.root)
        if title is None:
            return
        url = simpledialog.askstring("Add bookmark", "Website URL (https://...)", parent=self.root)
        if url is None:
            return
        try:
            self.service.add(title, url)
            self.query.set("")
            self.refresh()
        except (ValueError, StoreError) as exc:
            messagebox.showerror("Could not add bookmark", str(exc), parent=self.root)

    def open(self) -> None:
        if item := self.selected():
            try:
                if not self.service.open(item):
                    messagebox.showerror("Open link", "Could not open the default browser.", parent=self.root)
            except (KeyError, OSError, webbrowser.Error) as exc:
                messagebox.showerror("Open link", str(exc), parent=self.root)

    def edit(self) -> None:
        if not (item := self.selected()):
            return
        bookmark = next((b for b in self.service.items if b.id == item), None)
        if bookmark is None:
            return
        title = simpledialog.askstring("Edit bookmark", "Bookmark title", initialvalue=bookmark.title, parent=self.root)
        if title is None:
            return
        url = simpledialog.askstring("Edit bookmark", "Website URL", initialvalue=bookmark.url, parent=self.root)
        if url is None:
            return
        try:
            self.service.edit(item, title, url)
            self.query.set("")
            self.refresh()
            self.list.selection_set(item)
            self.update_actions()
        except (ValueError, StoreError, KeyError) as exc:
            messagebox.showerror("Could not edit bookmark", str(exc), parent=self.root)

    def favorite(self) -> None:
        if item := self.selected():
            try:
                self.service.toggle_favorite(item)
                self.refresh()
                self.list.selection_set(item)
                self.update_actions()
            except StoreError as exc:
                messagebox.showerror("Could not save", str(exc), parent=self.root)

    def delete(self) -> None:
        if (item := self.selected()) and messagebox.askyesno("Delete bookmark", "Delete this bookmark?", parent=self.root):
            try:
                self.service.delete(item)
                self.refresh()
            except StoreError as exc:
                messagebox.showerror("Could not delete", str(exc), parent=self.root)

    def run(self) -> None:
        self.root.mainloop()
