# Quick Bookmark Launcher

Local Windows desktop bookmark launcher using Python 3.13, Tkinter and JSON. No third-party runtime packages or database server are required.

## Run

Open PowerShell in this folder and run `python main.py`. Use `python3.13` instead if that is your installed command. Check Tkinter with `python -m tkinter`.

Add a title and an HTTP or HTTPS URL. Search as you type, select a row, and use Open, Edit, Favorite or Delete. Ctrl+N adds a bookmark, Ctrl+F focuses search, Ctrl+E edits the selected bookmark, Down moves to results, and Enter opens a selected result.

## Storage

The app initializes `%LOCALAPPDATA%\QuickBookmarkLauncher\bookmarks.json` on first launch. Run `python main.py --init-db` to initialize or check the store without opening the interface. The file uses schema version 1 and is separate from the source folder. Back it up by copying it while the app is closed.

## Tests

Run `python -m unittest discover -s tests -v` from this folder. Tests use temporary files and do not modify the live bookmark store. Browser opening is mocked in automated tests.

## Architecture

- `main.py` starts the application or initializes storage.
- `launcher/models.py` defines bookmarks and validates input.
- `launcher/storage.py` reads and writes the versioned JSON store.
- `launcher/service.py` handles operations and search.
- `launcher/ui.py` provides the desktop interface.

System-wide shortcuts, browser extensions, cloud sync and executable packaging remain outside this initial setup.

## Build a Windows executable

On 64-bit Windows with Python 3.13 and Tcl/Tk installed, open PowerShell in this folder and run `./build.ps1`. The script creates a local build environment, installs the pinned PyInstaller version and writes `dist/QuickBookmarkLauncher.exe`. Building requires internet access.

The executable is distributed separately from the source. Windows application policies may restrict running unsigned executables. This project does not include a signing certificate.

## GitHub release

Upload the source files to a GitHub repository, keeping `.gitignore` in the repository. Create a release tagged `v1.0.0` and attach `QuickBookmarkLauncher.exe` as a release asset. Local bookmark files and build environments should remain outside the repository.
