---
name: formdesign-skillset
description: "Develops FormDesign itself across its three layers. Use whenever the task is to change, fix, extend or explain FormDesign's code: the Rust layout core (formdesign-core over formdesign-model, -text, -render, -interchange and -engine), the FastAPI engine (intake, template compiler, Make pass, slots, documents, MCP, CLI), the TypeScript editor (tiled canvas, overlays, input, shell, panels) or the setup scripts; a bug in the canvas or a panel, a new MCP tool, a compiler or Make pass change, a new core method, setup or build scripts, versions and release zips; the Android app and its build, language model providers and keys, the agent dock, the titlebar and menus. Not for making layouts with FormDesign (formdesign-harness) or authoring templates (formdesign-template-creator)."
license: Apache-2.0
metadata:
  author: nodemode-ai
  compiled: "2026-12-15"
  version: "0.7.0"
---

# FormDesign skillset

FormDesign is three processes with one owner of the truth. The Rust layout core owns every document and its 399 commands; the Python engine supervises it and adds what a layout core does not have (intake, templates, Make, slots, documents, MCP, CLI); the window is a thin client that renders tiles and overlays from the core and sends input to it. Most bugs come from putting logic in the wrong layer, so the first question for any change is which layer owns it.

## Map

| Layer | Folder | Owns |
| --- | --- | --- |
| Layout core | `native/formdesign-core/src`, `native/formdesign-*` | formdesign-core is a thin shell: `proto.rs` JSON lines with binary payloads; `core.rs` dispatch, `rev` and `selRev`, requests, `docs.*`, fonts; `damage.rs`; `find.rs`; `spell.rs`; `textloc.rs`; `preflight.rs`; `slots.rs`; `thumb.rs`; `web.rs` the document as structured content for website export. The engine is FormDesign's own and changes go there directly: formdesign-model (document model, `.fdoc`), formdesign-text (shaping, composer, hyphenation, frames, tables, footnotes), formdesign-render (raster, PDF), formdesign-interchange (IDML, text import, HTML, EPUB), formdesign-engine (session, undo, batches, 399 commands, 41 tools, `view.rs` tiles and page images, `overlays.rs`, `input.rs`, `tools/`) |
| Engine | `backend/app` | `engine/core.py` the core process and change events; `engine/documents.py` .fdes, open, save, export, autosave; `routers/*` REST, WebSocket and `/mcp`; `intake/*` content packs; `services/pdfread.py`; `services/website.py` website export and Publish Online over the core's `web`; `templates/*` spec, compile, registry, brands, samples, check; `autolayout/*` content, rank, make, slots, fill, tagged; `cli.py` |
| Window | `frontend/src` | `engine/client.ts`; `editor/editor.ts` state sync, `viewport.ts` tiles and overlays, `input.ts`; `ui/shell.ts` menus, panels, tabs, rail, open and save; `ui/dock.ts` the two panel columns (order, sizes, width, layouts); `ui/workspace.ts` the feature contract; `features/*` one module per feature: Make, Properties, Pages, Document, Find/Change, spelling and dictionaries, interactive, XML, Library, proofing, workspaces, shortcuts and the rest (`features/index.ts` lists them); `features/artwork.ts` opens the shared drawing editor, formvector, pinned in `frontend/formvector.json` and unpacked into `frontend/vendor/` (never edited; `.docs/wiki/Formvector.md`) |
| Setup | `formdesign`, `formdesign.bat`, `setup/*` | one script per task with a .bat twin; `setup/agents.py` and `setup/mcp_stdio.py` for agents |

`references/workflows.md` has the change recipes (a new MCP tool, a new core method, a new panel, a new template feature, a release), `references/laws.md` the rules every change keeps, and `references/android-providers-menus.md` the parts shared with the Form suite: the Android build and what stays desktop only, the language model providers and where keys are kept, the agent dock, and the titlebar and menus on each system.

## Procedure

1. Read the folder's `HASHOUT_LOG.md` (`backend/`, `frontend/`, `native/`) before editing.
2. Decide the owning layer with the map; follow the matching recipe in `references/workflows.md`.
3. Edit by hand, one region at a time; no scripted edits.
4. Verify for real: `npx tsc --noEmit -p frontend`, import the backend (`venv/bin/python -c "import app.main"`), `cargo build --release -p formdesign-core` for core changes, `python -m app.templates.check` for compiler changes, and a browser run with screenshots for UI (look at them; throttle CPU 4x for zero-flash checks).
5. Commit one coherent change per commit; bump versions last. nodemode-ai's own work carries the nodemode-ai identity. A contributor, and any chat or agent working for one, commits under the contributor's own name and GitHub email; nobody re-authors, re-signs, squashes or rebases another person's commits.

## Gates

- Type check, import and build pass; the changed behaviour was exercised (screenshot, MCP call or CLI run) and its result looked at.
- `./formdesign agents sync --check` passes after any MCP tool or template library change.
- No emoji anywhere, no em dash in markdown, no raw hex or raw z-index in component CSS, no icon libraries, no comments that should be in a HASHOUT log.

## Reference files

- `references/workflows.md`: recipes for the common kinds of change.
- `references/laws.md`: the build rules (surgical edits, zero DOM flash, tokens, versions, commits, hand-back).
- `references/android-providers-menus.md`: Android, providers and keys, the agent dock, menus and the titlebar.
