# FormDesign

FormDesign is the form family's page-layout application for magazines, newsletters, books, reports, print pieces, ads, websites and blogs. You (or an agent) drop in Markdown, PDFs, Word files, images and a brief in plain words; FormDesign picks one of its 71 templates, fills it, threads the article across pages, fits the copy and reports what is still sample text. The result is a real layout document you finish with professional layout tools in the window, or that an agent finishes over MCP.

**Current version:** v1.0.0 · **Stack:** Rust layout core (formdesign-core over FormDesign's own layout crates), Python and FastAPI engine, vanilla TypeScript and Vite window, Tauri 2 desktop shell, Kotlin and Chaquopy Android shell · **Platforms:** macOS, Windows, Linux, Android (experimental), web (from the source folder) · Apache-2.0.

## Status at a glance

| Area | State |
| --- | --- |
| Layout core: 399 commands, 41 tools, tiles, overlays, slots, threads, fonts | Stable |
| Intake (Markdown, Word, RTF, text, HTML, CSV, spreadsheets, PDF, images, briefs) | Stable |
| Templates (71), brand kits, the template checker | Stable |
| The Make pass (rank, fill, continue, fit, report) | Stable; swept across all 71 templates every release |
| MCP server (39 tools), stdio bridge, agent installers, CLI | Stable |
| The editor: canvas, tools, menus, Properties, Character, Paragraph, Make, Slots, Pages, Layers, Links, Swatches, Styles, Preflight, Info | Working; verified in the browser at v0.6.1 |
| Rulers, Glyphs, Tabs, Table, Book, Story Editor | Working; new at v0.7.0, verified once each |
| Separations and Overprint Preview, Track Changes, Notes, Conditional Text, Object Style Options | Working; new at v0.8.0, verified once each |
| Find/Change with saved queries, Check Spelling and Dynamic Spelling, Type on a Path Options, preflight profiles | Working; new at v0.9.0, verified once each, Find/Change under throttling |
| Object States, Buttons and Forms, media options, Page Transitions, XML Tags and Structure, Libraries | Working; new at v0.10.0, verified once each and under throttling |
| Workspaces, the movable dock, keyboard shortcut sets, soft proofing, spelling in twenty more languages | Working; new at v0.11.0, verified once each, the dock and workspaces under throttling |
| Website export (articles, pages or one page; the edition; sitemap and feed) and Publish Online | Working; new at v0.12.0, checked across eight templates at desktop and phone widths, the publish list under throttling |
| Grok Build, Install buttons, 26 themes, Interface Size (v0.95.0) | Working; window smoke tests in CI |
| Autosave, Version History autosaves, recovery offer at start, quit asks about unsaved documents (v0.96.0) | Working, **in testing** |
| Model providers and the Assistant tab, OpenCode and Ollama in the dock, own title bar on Windows and Linux (v0.97.0) | Working, **in testing** |
| The Print window with presets (v0.98.0) | Working, **in testing**; printing goes through lp or lpr |
| Artwork drawn in place, SVG placed as vectors, Send To another Form app (v1.0.0) | Working; not verified on macOS, Windows or Android |
| PDF viewing and editing | Moved to FormPDF, a separate app; FormDesign still makes layouts from PDFs, places them and exports them |
| Desktop app | Linux built and launched; macOS and Windows built only by formcompiler so far |
| Android app (v0.97.0) | **Experimental**: no device check recorded; Save and Export do not yet go through Android's save sheet (only Save a Copy to This Device does) |
| iPad | **Not built** |
| Publishing to a hosted service, hyphenation in languages other than English, cloud documents | Not built |

How FormDesign compares with professional layout applications, check by check and with sources, is on https://formai.tools/benchmarks/formdesign/. That comparison replaces this project's own count of v0.12.0 (93 of 170, 55 percent), which also held the PDF features that have moved to FormPDF.

## Where to go

**User Manual**, for the person laying out documents: [[User-Manual]] (the overview), then [[Manual-Getting-Around]], [[Manual-Menus]], [[Manual-Make]], [[Manual-Text]], [[Manual-Objects-and-Drawing]], [[Manual-Output]], [[Manual-Files]], [[Manual-Agents]], [[Manual-Android]], [[Manual-Keyboard]] and [[Manual-Tasks]]. They follow the repository's `docs/MANUAL.md` and bring it up to v0.98.0.

**Developer pages:**

| Page | What it covers |
| --- | --- |
| [[Getting-Started]] | Download, install, boot, build, every dispatcher command, ports, the data folder |
| [[Architecture]] | The three layers and how a change travels between them |
| [[Layout-Core]] | `native/formdesign-core`: the JSON-lines protocol and its methods |
| [[Engine-Service]] | `backend/`: documents, intake, templates, books, routes |
| [[Make-Pass]] | How files and a brief become a filled layout |
| [[Templates]] | The template library, brand kits, adding templates |
| [[Agents-and-MCP]] | MCP tools, transports, Agent Connect, the dock and the Assistant, the skills, the CLI, connecting Claude Code, Codex, OpenCode, Cursor, Antigravity and Grok Build |
| [[Editor]] | `frontend/`: the canvas, input, the feature modules, the zero-flash rules |
| [[Project-Format]] | `.fdes` documents and `.fdbook` books, entry by entry |
| [[Desktop]] | The Tauri shell, the title bar per platform, the frozen engine, building bundles |
| [[Android]] | The APK: the Chaquopy build, formcompiler's Android extra, what works, saving through ACTION_CREATE_DOCUMENT and its known gap, Termux |
| [[Keyboard-Shortcuts]] | Every shortcut |
| [[Verification]] | What every change is checked against before it lands |
| [[Development-Workflow]] | Conventions, the logs to read first, CI, version sites |
| [[Releasing]] | The release flow through formcompiler, the version sites, signing and the updater |
| [[Troubleshooting]] | Known problems and their fixes |

The branch model, pull requests and tags are in `.docs/BRANCHING.md`.

## Editing this wiki

The source of truth is `.docs/wiki/` in this repository. Edit pages there on a `docs/*` branch, in the same pull request as the code they describe. The `wiki` workflow (`.github/workflows/wiki.yml`) publishes the folder to the GitHub wiki on every push to `main` that touches it; edits made in the GitHub wiki editor are overwritten at the next publish. The GitHub wiki must have one page created by hand once before the first publish.

Write in full sentences, name real paths, and say what is untested. No emoji and no em dash; use the interpunct where a dash would go. Versions are written `vX.Y.Z` with dots; times are US Eastern.
