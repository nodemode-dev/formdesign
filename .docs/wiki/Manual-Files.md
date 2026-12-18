# Files, saving and recovery

How FormDesign keeps your work. Part of the [[User-Manual]]; the file format is on [[Project-Format]].

## Saving

- **File > Save** (`Ctrl+S`) writes a `.fdes` file to the Projects folder of your data folder unless you choose another place. A `.fdes` keeps the layout, the slot names and the content it was made from, so it can be made again in another template.
- **File > Save As...** (`Shift+Ctrl+S`) can also write `.idml` for an IDML package or a bare `.fdoc` layout.
- **File > Save a Version...** keeps a named version; **File > Version History...** lists versions and autosaves and brings one back.
- **On Android**, File > Save writes into the app's own storage. To put a copy where other apps see it, save first, then File > Save a Copy to This Device... (Android's save sheet) or Send a Copy... ([[Manual-Android]]).

## Autosave

Since v0.96.0, every 2 minutes, each open document that has a file and unsaved changes is saved to that file, including documents in background tabs. Preferences > General > Autosave sets the interval (every 1, 2, 5, 10 or 15 minutes) or turns it off. A document on a drive that is not connected is skipped until the drive is back. Every autosave is kept in Version History, marked Autosaved; the last 30 are kept apart from your own saves and named versions.

## Recovery

FormDesign also keeps a recovery copy of documents with unsaved changes every minute. When FormDesign closed without saving (a crash, a forced quit, a power cut), the next start offers to recover the unsaved changes, including documents that were never saved. File > Recover Unsaved Documents reopens the recovery copies at any time; they open unsaved, so save each one to keep it.

## Quitting

Closing the window, `Cmd+Q` or `Ctrl+Q`, the Dock's Quit and logging out ask Save, Don't Save or Cancel for each unsaved document, as closing a tab does. Windows and Linux have File > Quit FormDesign.

## Opening files

| File | What happens |
| --- | --- |
| `.fdes`, `.fdoc` | opens as a FormDesign document |
| `.idml` | opens as an editable document |
| PDF | rebuilt as an editable layout with a report, or placed as graphics with File > Place |
| `.pub`, `.qxd`, `.qxp` (format versions 3.1 to 4.1), `.pmd`, `.p65` | rebuilt as an editable layout through LibreOffice, with a report of what carried over |
| `.dxf` (ASCII or binary) | one page of shapes and text, with its layers and scale in the report |
| `.dwg` | refused, with a request for a DXF export |
| Markdown, Word, RTF, text, HTML, CSV, spreadsheets, images | material for Make ([[Manual-Make]]), or placed with File > Place |

Double-clicking a `.fdes` or `.idml`, Open With FormDesign, dropping one on the window or the Dock icon all open it, even when FormDesign is not running yet; a dropped file opens from where it is and saves back to the same file. Documents saved by FormDesign before v0.17.0 no longer open; open an IDML export of them instead.

## Where files live

Everything you make lives in `~/FormDesign` (or `FORMDESIGN_DATA_DIR`). On Android it is the app's private storage, with the same folders.

| Folder | What it holds |
| --- | --- |
| Projects | saved documents; Projects/Books holds `.fdbook` books |
| Templates, Brands | your own templates and brand kits |
| Libraries | your `.fdlib` libraries (or `FORMDESIGN_LIBRARIES_DIR`) |
| Exports | exported files and book PDFs |
| Queries, Preflight, Workspaces, Shortcuts, Profiles, Dictionaries | saved Find/Change queries, preflight profiles, workspaces, shortcut sets, ICC profiles and dictionaries |
| Intake | the material layouts were made from |
| Fonts | fonts you add |
| Agent | where Claude Code starts, unless you choose another folder |
