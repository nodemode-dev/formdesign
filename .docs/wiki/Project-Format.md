# Project Format

FormDesign saves two kinds of file: `.fdes` documents and `.fdbook` books. Both are designed to be opened by other tools: a `.fdes` is a zip whose layout is FormDesign's own `.fdoc` format, and a `.fdbook` is plain JSON.

## .fdes documents

A zip archive. The first entry is stored uncompressed so a file sniffer can recognise it.

| Entry | Compression | What it holds |
| --- | --- | --- |
| mimetype | stored | application/vnd.formdesign+zip |
| formdesign.json | deflated | FormDesign's metadata (below) |
| document.fdoc | stored | the layout itself, as the core serialises it (formdesign-model's zip: mimetype, doc.json, assets): pages, spreads, parents, stories, styles, swatches, links |
| content/pack.json | deflated | the content pack the layout was made from, when it was made by the Make pass |
| thumbs/page-1.png | stored | a 512 px thumbnail of the first page for file browsers and the home screen |

These entries are inside the package, not files in the repository. formdesign.json:

| Field | Meaning |
| --- | --- |
| `format`, `version` | `"formdesign"`, `1` |
| `app` | the FormDesign version that wrote it |
| `title` | the document title |
| `template`, `brand` | the template id and brand kit it was made with, or null |
| `brief` | the brief text it was made from |
| `pack` | the content pack id |
| `slots` | slot and flow names (`title`, `flow:body`) to the ids of the frames that hold them when the layout was made |
| `created`, `modified` | seconds since the epoch |

Opening a `.fdes` sends `document.fdoc` to the core with `file.openBytes`, named `<stem>.fdoc`, and keeps the rest as the document's metadata. Saving rebuilds the zip (`serialize_fdes` in `backend/app/engine/documents.py`). A bare `.fdoc` file opens and saves too (Save As to `.fdoc` writes one), without FormDesign's metadata; `.idml` opens and exports through the core.

Documents saved by FormDesign before v0.17.0 hold the previous engine's document instead of `document.fdoc` and no longer open; the error asks for an IDML export of the document instead.

### Artwork in document.fdoc

Artwork is an ordinary group in `doc.json`, so every reader of the format draws it. The group's `shape` is its frame (`[0, 0, width, height]` in points), its first child is that frame without paint, named by `extra.clipMask`, and the rest are the drawn shapes. `extra.artwork` marks it: `{"doc": 41, "width": 360, "height": 240}`. The number is the asset that holds what the drawing editor opens again: `doc` is the editor's own document (`application/vnd.formvector+json`), `svg` the SVG it came from (`application/vnd.formvector+svg`) when there is no such document. Both are stored like placed files, under `assets/<id>`, and neither is a link.

A placed `.svg` is not artwork. It is a graphic frame like a placed picture, with the file's own bytes as an `image/svg+xml` asset. A FormDesign before artwork cannot draw one: the frame is empty there and stays whole when it saves.

`format` stays 1. A FormDesign without artwork opens the file, shows, moves and exports the drawing as a group, and keeps the mark and the asset when it saves; double-clicking enters the group there, and shapes changed that way are drawn over the next time the artwork is edited. A document without artwork is written as before.

## .fdbook books

JSON, kept under `~/FormDesign/Projects/Books/`:

```json
{
  "format": "formdesign-book",
  "version": 1,
  "documents": ["/home/me/FormDesign/Projects/Chapter 1.fdes", "/home/me/FormDesign/Projects/Chapter 2.fdes"],
  "styleSource": 0
}
```

`documents` are absolute paths in chapter order; `styleSource` is the index of the chapter whose styles and swatches Synchronize Styles copies to the others. Numbering, synchronising and exporting copy each chapter's `document.fdoc` into a temporary core book, run the core's book command there, and write changed documents back into their `.fdes` packages, keeping every other entry (`backend/app/services/books.py`).

## File associations

The desktop app registers `.fdes` (FormDesign Document, application/vnd.formdesign+zip) and `.idml` (application/vnd.adobe.indesign-idml-package) in `src-tauri/tauri.conf.json`. The Android app accepts the same files opened or shared from other apps (`android/app/src/main/AndroidManifest.xml`).

## Contract

- Readers ignore entries they do not know; writers keep entries they do not change.
- A change to formdesign.json adds fields; renaming or removing one bumps `version` and keeps reading the old one.
- The layout is always the core's own serialisation (formdesign-model's `.fdoc`), never a re-encoding, so the core and other tools can open it directly.
