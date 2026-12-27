"""Entry point for Quick Bookmark Launcher."""
import argparse

from launcher.storage import BookmarkStore, StoreError


def main() -> None:
    parser = argparse.ArgumentParser(description="Quick Bookmark Launcher")
    parser.add_argument("--init-db", action="store_true", help="Initialize the local bookmark store")
    args = parser.parse_args()
    store = BookmarkStore()
    store.initialize()
    if args.init_db:
        print(f"Bookmark store ready: {store.path}")
        return
    from launcher.ui import LauncherWindow
    LauncherWindow(store).run()


if __name__ == "__main__":
    try:
        main()
    except StoreError as exc:
        raise SystemExit(f"Bookmark storage error: {exc}") from exc
