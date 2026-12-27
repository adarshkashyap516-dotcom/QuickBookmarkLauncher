# Quick Bookmark Launcher 1.0

## Included

- Desktop bookmark creation, editing, search, favorites, deletion and browser launching.
- Local JSON persistence and keyboard controls.
- Windows desktop layout with a scrollable list and empty states.

## Release verification

- 15 automated tests passed on the Windows development environment.
- Bookmark data survived a separate-process write and read check using temporary storage.
- A real browser launch opened the example.com test page in Chrome.
- The desktop window was visually reviewed in its empty state. Resize behavior was checked automatically.

## Run

Install Python 3.13 with Tcl/Tk if needed, then run `python main.py` from this folder. See README.md for usage and test instructions.

The Windows executable is built separately with `build.ps1`. The build completed on the development laptop, but Windows Application Control blocked the launch test. Executable runtime behavior remains unverified in that environment. A system-wide launcher shortcut is not included.
