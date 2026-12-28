# HASHOUT_LOG · frontend · FormDesign

Living log for the window. Source files stay comment-free; what they would have said lives here, indexed. Read it before editing `frontend/`.

Current build version: v1.0.0
Last updated: 2026-12-26 · 1.0.0: New Artwork and Edit Artwork in the shared drawing editor (#artwork), Send To, Edit In, arriving work and the page of a drawing (#form-link), a tab keeps its own page (viewport.ts) · 2026-12-23 · 0.99.1: right-click no longer opens the browser's menu (#browser-menu) · 2026-12-21 · 0.99.0: menus from the keyboard, Preferences' two panels, the dock tour once, 26 themes, Home in the family's order (#family-window) · 2026-12-17 · 0.98.1: an edit no longer counts as a change to the document list, Workflow and the Separations inks refresh once an edit settles, the rulers keep their colours between redraws (#edit-traffic) · after 0.98.0: Vite 8.3.8 for GHSA-p4f5-76q4-ffq7, no window change · 2026-12-15 · 0.98.0: the Print window (issue #24) · 0.97.0: providers in Preferences, AI; the dock's OpenCode, Ollama, Grok Build, Assistant and Termux tabs; FormDesign's own titlebar and macOS menus only in the menu bar; the window on Android · 2026-12-14 · 0.96.0: Quit asks about every unsaved document; files dropped on the desktop app open by their path; files the system opens reach the window; Autosave in Preferences; the recovery offer at start; four strings in every table · 2026-12-11 · 0.95.1: menus and submenus placed in the zoomed page's space and the title bar's folds at the zoomed width in a browser tab at 125% and 150%; keys.json collected from the source again, 82 new rows in every table; the three browser demos are rebuilt for 0.95.1 · 0.95.0: the shared dock 2.3.1 with Grok and Install buttons; Install commands; the applications menu notice and switch; the interface size in Preferences and under View; 26 themes with FORM-DARK, a true black AMOLED and readable text on the accent; the version in About; AMOLED Black translated; the three browser demos are rebuilt for 0.95.0 · 2026-12-09 · after 0.94.0: the window claims its key with the launcher code from the address, signs image and font URLs, sends the key on its plain fetches and ignores an answer in the second after the questions change · 2026-11-30 · 0.94.0: menu-bar menus and their submenus open under the bar, at most three quarters of the window tall; a cut-off menu shows a fade and a small pill at its bottom; right-click menus keep under the bar with the same cap and hint; the three browser demos are rebuilt for 0.94.0 · 2026-11-29 · no window change in 0.93.2 (the version string only); the browser demo carries 0.93.2 · no window change in 0.93.1 (the version string only); the three browser demos are rebuilt for 0.93.1 · the token file defines the seven FormVis names it lacked · the three browser demos are rebuilt for 0.93.0 · the program fields for Codex, Cursor and Antigravity · the three browser demos are rebuilt for 0.92.0 · the shared dock is module 2.2.1 · the three browser demos are rebuilt; 2026-11-19 · no window change in 0.90.0 (the version string only) · the shared dock is module 2.2.0 with Antigravity as its fourth agent tab · the terminal panel is the family's shared dock · the window takes the engine's key once and sends it on every write · a reload in development tries the kept key before asking the engine again · Agent Connect says in its own line that the saved agent permission was reset to Ask · AMOLED Black, a true-black theme for OLED screens · 2026-11-13 · keys on Home stay on Home · the window is revealed once the first document state is known · Back in the narrow row, the drop card lights, real demo covers, translated Home · the demos as browser pages that replay the engine · the family Home with a side panel that resizes and collapses · three demos open as new documents · the title bar Claude Code and Terminal buttons light with the dock · the unused two-star make glyph is gone · 2026-11-11 · core toast requests reach the screen · PNG and JPEG export pages count from 1 · 2026-11-10 · Find/Change follows the caret into another story · Publish Online waits for the list · Generate Alt Text shows only the latest answer · the Plugins setup lines quote the folder · each glyph preview font gets its own name · the Adjustments curve keeps drawing when two points share an input · pica lengths with a minus sign or a lone point · z-index on the layer scale, colours on real tokens · ticked stories stay with their own document · Claude Code's context names the open document · the Editor role hides its menus in every language · an empty object style stroke weight keeps the default · Make never reuses a removed file's content · margins and columns come from the page in view · Ctrl+J only on Show Terminal · Play Action works before the Actions panel is shown · every pixel ratio change resizes the canvases · tiles load after a tab change mid-request · a slot preview is never saved over the full story · a closed dropdown leaves nothing behind · Document Setup keeps a per-side bleed · a new animation starts from the preset's defaults · the Story Editor sends whole characters · a dropped Library item lands under the cursor · a cancelled file picker leaves no listener · a Text Options paragraph border draws · the panels follow a new selection or caret · a plug-in's panel title is set as text · copied objects without text paste as themselves · Save As and Open as layout pass the answer on · the Missing Fonts note takes the title as text · copy, cut and paste reach the system clipboard

---

## after v0.99.1 · New Artwork and Edit Artwork open the shared drawing editor (2026-12-26) {#artwork}

- refers-to: src/features/artwork.ts :: ArtworkEditor, Fonts, sizeOf; src/features/artwork/library.ts :: loadDrawing; src/styles/artwork.css; src/ui/shell.ts :: onRequest; src/ui/commands.ts :: Commands.hold; src/ui/dialogs.ts :: holdShortcuts; vite.config.ts; vite.demo.config.ts :: noDrawing; tsconfig.json; package.json; formvector.json; ../setup/formvector.py; ../setup/formvector_update.py; ../.github/workflows/formvector-update.yml; ../setup/notices_assets.py
- kind: feat
- logged: after v0.99.1 · 2026-12-26

formvector is pinned and installed the way FormPath does it (../.docs/wiki/Formvector.md). FormDesign calls one function of it, `openVectorEditor`, and the layout core does the rest (../native/HASHOUT_LOG.md#artwork). `library.ts` finds the editor with `import.meta.glob`, not a plain dynamic import: the editor came after 0.6.0, the newest published release when this was written, and a glob that matches nothing is an empty list where an import would fail the build. The pin is 0.8.0 now, which has it; the demo pages are still built without the library. It is one chunk of its own, asked for the first time an artwork is opened. The types it needs are written out there, so the type check does not walk the library, which has its own.

The editor works in points (`unit: 'pt'`), so the view box it writes is the frame's size. Its document is kept as text and handed back as it was; its shape is the library's business.

Fonts: the browser has none of the families the layout core lays out with, and the core outlines the text. `Fonts` gives the editor the core's family list and loads a family's faces from `/api/core/font` when it is picked or already in the drawing, under its real name, and takes them away on close.

While it is open the page behind must not move. `holdShortcuts` counts it as a dialog, so the canvas and the menu bar ignore keys. The macOS menu bar runs commands without any key event reaching the page, so `Commands.hold` answers first: Undo, Redo and the clipboard go to the drawing, everything else is dropped. The document is remembered by uid and made active again before Done writes to it, since an agent may have switched it.

Done without a change closes without an undo step. A failed write leaves the editor open with the drawing in it.

`onRequest` opened the generic parameter form for every `dialog` request even when a feature had taken the command over; it now runs the override with the request's parameters.

---

## after v0.99.1 · Send To, Edit In, arriving work and the page of a drawing (2026-12-26) {#form-link}

- refers-to: src/features/link.ts (new) :: Link, SendDialog, PageDialog; src/features/drawing-place.ts (new) :: DrawingDialog, readerReady; src/styles/link.css (new); src/engine/client.ts :: on; src/ui/shell.ts :: place; src/features/index.ts
- kind: feat
- logged: after v0.99.1 · 2026-12-26

The notices are a list of their own, not toasts: a toast goes after seconds, and the toast root drops its oldest child past four, which would lose a parcel's buttons. They sit at the right, above the status bar, on the toast layer, patched by parcel id, and only the four oldest show. One command per app is added the first time the app is seen and stays, so shortcuts and the palette keep it; the submenu's list is replaced, and on macOS the menu bar is rebuilt only when the set of apps changes. Edit in asks the engine which app fits 180 ms after the selection settles, because the picture's type is known only there.

The page pictures of a drawing are blob URLs in `<img>`, where an SVG runs no script and loads nothing from outside; they are revoked when the dialog closes.
Current build version: v0.99.2
Last updated: 2026-12-23 · 0.99.1: right-click no longer opens the browser's menu (#browser-menu) · 2026-12-21 · 0.99.0: menus from the keyboard, Preferences' two panels, the dock tour once, 26 themes, Home in the family's order (#family-window) · 2026-12-17 · 0.98.1: an edit no longer counts as a change to the document list, Workflow and the Separations inks refresh once an edit settles, the rulers keep their colours between redraws (#edit-traffic) · after 0.98.0: Vite 8.3.8 for GHSA-p4f5-76q4-ffq7, no window change · 2026-12-15 · 0.98.0: the Print window (issue #24) · 0.97.0: providers in Preferences, AI; the dock's OpenCode, Ollama, Grok Build, Assistant and Termux tabs; FormDesign's own titlebar and macOS menus only in the menu bar; the window on Android · 2026-12-14 · 0.96.0: Quit asks about every unsaved document; files dropped on the desktop app open by their path; files the system opens reach the window; Autosave in Preferences; the recovery offer at start; four strings in every table · 2026-12-11 · 0.95.1: menus and submenus placed in the zoomed page's space and the title bar's folds at the zoomed width in a browser tab at 125% and 150%; keys.json collected from the source again, 82 new rows in every table; the three browser demos are rebuilt for 0.95.1 · 0.95.0: the shared dock 2.3.1 with Grok and Install buttons; Install commands; the applications menu notice and switch; the interface size in Preferences and under View; 26 themes with FORM-DARK, a true black AMOLED and readable text on the accent; the version in About; AMOLED Black translated; the three browser demos are rebuilt for 0.95.0 · 2026-12-09 · after 0.94.0: the window claims its key with the launcher code from the address, signs image and font URLs, sends the key on its plain fetches and ignores an answer in the second after the questions change · 2026-11-30 · 0.94.0: menu-bar menus and their submenus open under the bar, at most three quarters of the window tall; a cut-off menu shows a fade and a small pill at its bottom; right-click menus keep under the bar with the same cap and hint; the three browser demos are rebuilt for 0.94.0 · 2026-11-29 · no window change in 0.93.2 (the version string only); the browser demo carries 0.93.2 · no window change in 0.93.1 (the version string only); the three browser demos are rebuilt for 0.93.1 · the token file defines the seven FormVis names it lacked · the three browser demos are rebuilt for 0.93.0 · the program fields for Codex, Cursor and Antigravity · the three browser demos are rebuilt for 0.92.0 · the shared dock is module 2.2.1 · the three browser demos are rebuilt; 2026-11-19 · no window change in 0.90.0 (the version string only) · the shared dock is module 2.2.0 with Antigravity as its fourth agent tab · the terminal panel is the family's shared dock · the window takes the engine's key once and sends it on every write · a reload in development tries the kept key before asking the engine again · Agent Connect says in its own line that the saved agent permission was reset to Ask · AMOLED Black, a true-black theme for OLED screens · 2026-11-13 · keys on Home stay on Home · the window is revealed once the first document state is known · Back in the narrow row, the drop card lights, real demo covers, translated Home · the demos as browser pages that replay the engine · the family Home with a side panel that resizes and collapses · three demos open as new documents · the title bar Claude Code and Terminal buttons light with the dock · the unused two-star make glyph is gone · 2026-11-11 · core toast requests reach the screen · PNG and JPEG export pages count from 1 · 2026-11-10 · Find/Change follows the caret into another story · Publish Online waits for the list · Generate Alt Text shows only the latest answer · the Plugins setup lines quote the folder · each glyph preview font gets its own name · the Adjustments curve keeps drawing when two points share an input · pica lengths with a minus sign or a lone point · z-index on the layer scale, colours on real tokens · ticked stories stay with their own document · Claude Code's context names the open document · the Editor role hides its menus in every language · an empty object style stroke weight keeps the default · Make never reuses a removed file's content · margins and columns come from the page in view · Ctrl+J only on Show Terminal · Play Action works before the Actions panel is shown · every pixel ratio change resizes the canvases · tiles load after a tab change mid-request · a slot preview is never saved over the full story · a closed dropdown leaves nothing behind · Document Setup keeps a per-side bleed · a new animation starts from the preset's defaults · the Story Editor sends whole characters · a dropped Library item lands under the cursor · a cancelled file picker leaves no listener · a Text Options paragraph border draws · the panels follow a new selection or caret · a plug-in's panel title is set as text · copied objects without text paste as themselves · Save As and Open as layout pass the answer on · the Missing Fonts note takes the title as text · copy, cut and paste reach the system clipboard

---

## v0.99.2 · typing, saving, picking files and export options (2026-12-25) {#bugfix-0992}

- Text editing takes input through a hidden textarea at the caret, so composed input works; `Dead` and `Process` keys are no longer sent. If focus is on a panel button, click in the text to compose again.
- Open, Place and Relink use the system dialog on the desktop and fall back to the browser picker if it fails. The Save dialog is unchanged.
- Removed export controls that did nothing: `pdfFlatten`, `pdfCompress`, `pdfSpreads`, `idmlEmbed`, and their translation rows.
- The slot and logo pickers use `PICTURE_ACCEPT`, so SVG and EPS are not offered.
- The package result strings are built from parts and have no translation rows.
- Help > Check for Updates and the check at start share `ui/updates.ts`: download, then the same unsaved-documents question as closing, then install. At start only a waiting update is mentioned.
- In a zoomed browser tab, dropdowns, the tool flyout and the Find and Spelling windows divide positions by the root zoom once.
- A right click on selected text offers the system menu. The agent dock is 2.4.2.

## v0.99.1 · right-click no longer opens the browser's menu (2026-12-23) {#browser-menu}

- refers-to: src/ui/browser-menu.ts (new, the family's file, kept identical in every Form app) :: hideBrowserMenu, keepsBrowserMenu; src/main.ts; public/splash.html
- kind: fix
- logged: v0.99.1 · 2026-12-23

The window is a web page in a Tauri web view, so a right-click on anything without a menu of its own opened the web view's menu: Back, Refresh, Save as, Print. One listener on `document` now cancels it. It runs in the bubble phase, after the panels, the tool rail and the canvas have had the event, so FormDesign's own right-click menus are not affected. The splash is a page of its own and has the line in its own script.

The menu stays only where text is typed, because there it offers Cut, Copy and Paste. `closest("input")` alone would also keep it on sliders, checkboxes and colour swatches, so the input types without text are left out by name. The terminal keeps it because xterm moves its text box under the pointer, so the menu there is Cut, Copy and Paste too. Android is skipped: a long press selects text there and no browser menu exists.

The browser demos run the same `main.ts` in other people's browsers, where right-click belongs to the visitor, so a page with `data-demo-id` on its root (written by `vite.demo.config.ts`) skips the call.

---

## v0.99.0 · the window as in the other Form apps (2026-12-21) {#family-window}

- refers-to: src/ui/menu-keys.ts (new) :: MenuBarKeys, standaloneKeys; src/ui/menu.ts; src/ui/prefs-frame.ts (new); src/features/document/prefs.ts; src/dock-tour.ts (new); src/dock-adapter.ts :: firstRun; src/features/agent-dock.ts; src/features/ai-settings.ts; src/ui/themes.ts; index.html; src/ui/home.ts; src/styles/panels.css, shell.css, dialogs.css
- kind: feat
- logged: v0.99.0 · 2026-12-21

Menus: Alt moves to the menu bar, Alt with a letter opens a menu, the arrows walk rows and submenus, Escape goes back one step; right-click menus take the same keys. When nothing had focus before a menu opened, Escape blurs the hidden row, or keys would go to a menu nobody sees.

Preferences: the wired pair is dragged by either head, the section rail takes the arrow keys, Tab stays inside, Mod+comma closes what it opened. The List models button in AI shared a class name with the Preferences head's button and was drawn over it; it is `fa-ask-models` now.

Tour: the dock module asks `firstRun` last, just before it draws the tour, so the flag is written at that moment and covers finishing, Skip and closing the dock. If the engine cannot be asked, no tour is shown. The old localStorage flag is carried over once.

Themes are held twice, in themes.ts and in index.html, because the boot script runs before any module. All 26 family themes are offered; FormDesign's own looks follow under "More looks".

Home's side panel: the brand block, open documents, Recent before the demos, Help and Preferences at the foot; the seam takes the arrow keys and a double click resets it.

---

## v0.98.1 · less work per edit while dragging and typing (2026-12-17) {#edit-traffic}

- refers-to: src/editor/editor.ts :: Editor.doSync (docsKey without `revision`, `docs` and `active` always kept current); src/features/assignments.ts :: installAssignments (the `change` listener); src/features/separations.ts :: SeparationsPanel constructor (a `change` listener); src/features/rulers.ts :: Rulers.color, theme, colors
- kind: fix

A viewer of a video said the window looks laggy. Measured with the window smoke's own setup: the built window, headless Chromium at 1440 by 900, the CPU throttled 4x. The document was the newsletter template plus 12 more pages with 40 frames each (16 pages, about 700 items). Five interactions were timed: a 60-step drag of an object; 30 wheel scrolls down and 30 up; 15 Ctrl+wheel zooms in and 15 out; drawing a text frame and typing 54 characters; 8 Next Page and 8 Previous Page. Each was run three times and the median taken. Long tasks came from a `longtask` PerformanceObserver and frame times from a requestAnimationFrame loop. Engine requests were counted at `WebSocket.send`, with the time to each reply, and plain fetches from resource timing. One DevTools timeline trace was taken per build.

Causes found:

1. The engine's `state` reply carries each document's `revision`, and `docsKey` included it. So every edit (each drag step, each keystroke) emitted `docs`, and its 23 listeners ran: tabs, title, Home, menus, Actions, the Pages, Links and Preflight panels, plug-ins, the Separations inks (`ink.list` through `editor.exec`, which also schedules another `state` sync) and the Workflow store (`/workflow`, 40 KB). Those requests queue on the engine in front of the next `pointer`, `key` and `tiles` replies. Now `revision` is left out of the key; `docs` and `active` are still replaced on every sync, so `editor.doc.revision` stays current for the animation panel's snapshot. Every list field that matters (title, dirty, path, pages, undo and redo labels) is still in the key. The Separations panel used to rely on that event to see new inks, so it now reloads them 400 ms after an edit settles.
2. The Workflow store fetched `/workflow` on every `change` with `docChanged`, back to back. It now waits for the edits to pause for 250 ms. Lock and assignment changes still arrive at once through the engine's `workflow` event.
3. The rulers redraw on every pointer move and read four colours each time by setting a probe's colour and calling `getComputedStyle`. That forced a style recalculation every time (764 to 768 forced recalcs per session, 441 to 478 ms). The colours are now kept until the root's style attribute, the root, body or stage classes, or `data-oled` change, which is everything a theme change touches.

Medians of 3 runs, before and after. `/workflow` fetches per drag went from 29 to 31 down to 5 to 8, and while typing from 18 to 24 down to 4 to 5. `ink.list` per drag went from 12 to 3 or 4. Drag steps the engine answered went from 23 to 25 up to 28 or 29, and canvas tile updates during the drag from 19 up to 21 to 23. The median pointer round trip fell from 295 to 363 ms to 243 to 270 ms. The median keystroke round trip while typing fell from 418 to 488 ms to 291 to 367 ms, and canvas updates while typing went from 10 or 11 up to 13 to 17. Forced style recalcs from script went from 764 to 768 down to 46 (the 46 left are the rulers' `fillText`, which needs fresh style when something else changed it in the same frame).

Not changed by this, and measured: long tasks and frame times stay within run-to-run noise. The largest main-thread cost in this setup is the compositor commit: 505 to 523 commits per session, 9.1 to 10.4 s, about 40 percent of main-thread time. Inside it, `GLES2::ReadPixels` took 4.4 to 4.6 s over 195 to 204 calls. That is the WebGL tile canvas read back for software compositing in headless Chromium without a GPU, and it is the same on the Canvas 2D path (8.4 s of commit). It says nothing certain about a desktop with GPU compositing, so nothing was changed for it. Two other changes were tried, measured and not kept: skipping the overlay canvas redraw when nothing changed (no change in readbacks or commit time), and spacing the Properties panel's refresh at least 150 ms apart (the engine round trips during a drag were already slower than that, so the request count did not move).

## after v0.98.0 · Vite 8.3.8, no version change (2026-12-17)

- refers-to: package.json (devDependencies vite); package-lock.json
- kind: fix
- logged: after v0.98.0 · 2026-12-17

GHSA-p4f5-76q4-ffq7 (critical): Vite 8.3.0 to 8.3.6 lets a dev server exposed to the network run code sent to it, and `npm audit` failed CI on 8.3.3. Vite moves to 8.3.8, still an exact pin (`npm install --save-exact vite@8.3.8`); 8.3.8 is the newest 8.3 release, so the window stays on the minor it was built and checked with. The dev server was never exposed (`server.host` is false) and Vite does not ship in the app. The lockfile is npm's output; it also moves rolldown 1.2.13 to 1.2.19 and @rolldown/pluginutils 1.0.1 to 1.1.2. Checked: `npm ci`, `npm audit --audit-level=low` (0 vulnerabilities), `npm run build`, `setup/notices.py --check`.

## v0.98.0 · the Print window (2026-12-15)

- refers-to: src/features/document/print.ts :: PrintDialog (Settings, DEFAULTS, PAPERS, POSITIONS, SECTIONS, ORIENTATIONS, show, loadPrinters, loadInks, write, read, sync, drawPreview, fillSummary, fillPresets, applyPreset, save, remove, params, run); src/features/document.ts :: feature.install (`file.print` override); src/styles/document.css (`.fd-print`, `.fd-prn-*`); src/ui/i18n/keys.json; src/ui/i18n/tables/*.json
- kind: feat
- logged: v0.98.0 · 2026-12-15

Issue #24: File > Print opened the generic parameter form, which shows a command's signature as fields, so people saw "bool", "[plate names]" and a JSON box. It is now a window of its own, laid out by task like the reference in the issue. A preset row and the printer list sit across the top. On the left are five sections (General: copies, collate, reverse order and the page range; Setup: paper size, the four orientations, percent or scale to fit, and the page position; Marks and Bleed: each printer mark with All printer marks, the mark type, weight and offset, and the document's bleed; Output: composite or separations with a check per ink; Summary: every setting in one list) and, under them, a preview of the sheet. The preview is one SVG with five shapes (sheet, bleed, page, text lines, marks) whose attributes are rewritten only when they change, so moving through the settings never rebuilds a node. It says when part of the page falls off the sheet.

Presets are kept in `localStorage` (`formdesign.printPresets`) by name, with [Custom] for unsaved settings and [Default] to start over; the last settings used are kept in `formdesign.printLast`, so the window opens as it was left. Save Preset and Delete use the window's own name and confirm dialogs, since a browser prompt does not show in the desktop shell. A preset that names a printer this computer does not have keeps the printer chosen now.

The printer list comes from `file.printers`. With none found, the first row reads "No printer found (saves a PDF)" with the full sentence as its title, rather than a note under the list: the list arrives after the window opens, and a note appearing then pushed the window down. Checked under 4x CPU and a slowed network with a hard reload: no layout shift from opening to printing. Print sends `file.print` with only the settings that differ from the queue's defaults (see the native log for the job options) and closes on success. If no print system exists, the toast names the PDF that was written instead.

`fd-prn-` is the window's own prefix because `fd-pr-` is Preferences'. Every visible string has a row in all 23 tables; the sentences built from values go through `tf()` with `{name}`, `{n}`, `{w}` and `{h}` so they translate whole.

---

## v0.97.0 · no desktop program commands on Android (2026-12-15)

- refers-to: src/features/agent-dock.ts :: installTerminal; src/features/claude.ts :: installClaude; src/dock-adapter.ts :: formdesignDock (android, agentStatus, install); src/styles/formdesign.css (Home items)
- kind: fix
- logged: v0.97.0 · 2026-12-15

Review finding. On Android the engine refuses terminals and has no agent programs, yet New Terminal, Claude Code, Chat with Claude and the seven Install commands were still registered, in Window and Help and in Search. On Android `installTerminal` now registers only Show Terminal (which opens the dock with its Assistant, Termux agents and Ollama tabs) and adds only it to Window; `installClaude` registers nothing, so there is no Chat with Claude command or chat pane. The adapter gives the dock no `install` and an `agentStatus` of null there, so the dock never asks the engine for programs or offers Install. Home's Claude Code and Ask Claude items are hidden by `:root[data-form]`, the attribute only Android sets, as the titlebar's two buttons already were.

---

## v0.97.0 · the Ollama tab on Android (2026-12-15)

- refers-to: src/features/android.ts :: ollamaPane, installAndroid; src/ui/i18n/keys.json; src/ui/i18n/tables/*.json
- kind: feat
- logged: v0.97.0 · 2026-12-15

Contract C3 lists Ollama on Android as "server by address". The dock on Android has no built-in program tabs, so Ollama is an own tab registered beside Termux agents. It shows the Ollama provider's address from `GET /api/assistant/settings`. List models calls `/assistant/providers/ollama/models`, the same route as Preferences, AI, so the address rules and the plain error come from the engine. Each model gets a Use button that posts `active: "ollama"` with that model and sends `fd:ai-changed`, so the Assistant tab picks it up. AI Preferences opens Preferences, AI to change the address. The buttons reuse the existing List models, Use and AI Preferences strings. The four new strings are in all 23 full tables.

---

## v0.97.0 · providers in Preferences, AI; the dock's new tabs (2026-12-15)

- refers-to: src/features/ai-settings.ts :: ProviderRow, AiSettings, MODEL_HINT, KEPT, AiPage (options, row, form, models, load, keyState); src/features/assistant.ts :: status, installAssistant (registerDockTab); src/dock-adapter.ts :: OwnKind, KINDS, NAMES, DOCK_TABS, strings (grok, tour bodies), tabs; src/features/agent-dock.ts :: INSTALLS, registerDockTab, ownTabs
- kind: feat
- logged: v0.97.0 · 2026-12-15

The Language model group keeps its rows and gains the provider list from the engine (presets in the family's order, then your own as "Name (your own)"), Name for your own, List models (the provider's `GET /models` into a datalist), Add a provider and Remove this provider. The select's options are patched in place. Changing the provider saves the shown one's fields first, then switches. The URL field is read-only for hosted presets. The key row says "Set, ends 1234" and a note says where keys are kept. The shared dock folder is unchanged: OpenCode and Ollama come in through the adapter's `builtin` list and status, Grok Build through the `grok` string, and the Assistant is an own tab (`registerDockTab`) holding a second AssistantPanel over the same engine conversation.

---

## v0.97.0 · FormDesign's own titlebar; macOS menus only in the menu bar (2026-12-15)

- refers-to: index.html (boot script); src/ui/caption-buttons.ts :: onLinuxDesktop, TitlebarState, titlebarControl, CaptionButtons (edges, ask, apply, useDesktopTitlebar); src/ui/shell.ts :: ui.desktopTitlebar, uiMenu View, syncTitle, buildMenus; src/ui/native-menu.ts :: wantsNativeMenus; src/features/document/prefs.ts :: titlebarGroup; src/app.ts (fd-tb-title); src/styles/formdesign.css, tokens.css (--z-window-edge)
- kind: feat
- logged: v0.97.0 · 2026-12-15

Contract C4. The desktop shell builds the main window undecorated on Linux and Windows and says so in `window.__FORMDESIGN_TITLEBAR` before any page script, so the boot script sets `has-own-titlebar` and `has-caption-buttons` (and `has-resize-edges` on Linux) before the first paint: the window buttons and the padding they need are there from the first frame, and nothing moves. On macOS the boot script sets `has-native-menus` and `has-overlay-titlebar` instead, so no menu row is drawn in a window there at any moment, also when building the menu bar fails (a toast says so). The opt-in "Custom Title Bar" and the macOS "Menus in Window" commands are gone. The title shows in the middle column of the titlebar's grid. Linux's "Use the desktop's titlebar" (Preferences, Interface, and View) calls `titlebar_set`, which stores it where the shell reads it before building the window and changes the decorations now; the window then puts the in-window bar back as a row under the desktop's titlebar.

---

## v0.97.0 · the window on Android (2026-12-15)

- refers-to: src/features/android.ts (new: onAndroid, call, savedPath, termuxPane, installAndroid); src/features/index.ts; src/ui/workspace.ts :: openPath; src/ui/shell.ts :: openPath (public); src/dock-adapter.ts :: tabs (none built in on Android); index.html (data-form); src/styles/formdesign.css (data-form rules, fd-termux)
- kind: feat
- logged: v0.97.0 · 2026-12-15

`data-form` on the root follows `__FORM_PLATFORM__.form` and the `form-platform` event. Tablet and phone get 40 px controls and a 52 px titlebar; the phone's single column is the existing narrow layout. On every Android form factor the menu row keeps all ten menus and scrolls sideways (`overflow-x: auto`, no scrollbar). The titlebar's Claude Code and Terminal buttons hide there because those tabs are desktop only. Files handed in by Android arrive as `?open=` on the first load and later through `__formdesignOpen`, both opened through `openPath`. Save a Copy to This Device and Send a Copy (File) pass the active document's saved file to the shell's bridge; the answer comes back through `__formdesignAndroidDone` by token. The Termux agents tab shows Allow and Check, the setup steps when Termux does not answer, and a Start button per agent Termux reports, patched in place.

---

## v0.96.0 · Quit asks about every unsaved document; files dropped on the desktop app open by path (2026-12-14)

- refers-to: src/ui/desktop-session.ts (new: inDesktop, DesktopHooks, LAYOUT_DOCS, quitDesktop, wireDesktop); src/ui/shell.ts :: wire (window drop ignored in the desktop app, the saved listener, wireDesktop), desktopHooks, confirmQuit, uiCommands (ui.quit), the File menu, openFile, openPath, opened; src/ui/native-menu.ts :: build (app menu Quit); src/ui/open-layout.ts :: openForeign, openForeignPath (new); src/features/make.ts :: the formdesign:opened listener; src/features/make/make-view.ts :: the zone's drop listener; src/engine/client.ts :: on, the saved event
- kind: fix
- logged: v0.96.0 · 2026-12-14

Dropping a .fdes on the desktop app either did nothing or opened a copy. Tauri's own drag-and-drop handler is on, and on Windows it replaces WebView2's, so the window's HTML5 `drop` never fired; where it did fire (macOS, Linux) the file went up through `/documents/upload` and lost its path, so Save asked where to put it and autosave could not write it; and dropped on Home with Make showing, the document opened behind the Make dialog. Now in the desktop app (`inDesktop`) `wireDesktop` listens to the webview's `onDragDropEvent`: over shows `.cv-drop`, leave hides it, and a drop sends layout files (`.fdes`, `.fdoc`, `.idml` and the foreign layouts) to `openPath`, which opens them through `/documents/open` with their real path, or through `openForeignPath` (probe and import by path) for the foreign ones; every other file goes to `POST /intake/paths` and Make (the `formdesign:make-pack` event). The window's and the Make zone's HTML5 drop listeners return early in the desktop app, so nothing opens twice. A document opened from a drop, Open or the system dispatches `formdesign:opened`, and Make closes its Home dialog. The browser keeps the HTML5 path unchanged.

`ui.quit` (Quit FormDesign, Mod+Q in the desktop app; the File menu's last item on Windows and Linux, the app menu's Quit on macOS) and the shell's `formdesign://quit-requested` both run `quitDesktop`: `confirmQuit` walks the documents with unsaved changes, activating each and asking Save, Don't Save or Cancel as closing its tab does; Cancel keeps FormDesign open with nothing closed; a save that fails asks Quit Anyway or stay. Then this session's recovery copies are cleared and `quit_now` closes the app. `wireDesktop` calls `window_ready` last and opens the files the system handed over at launch, and `formdesign://open-files` opens later ones. The browser's `beforeunload` warning is unchanged.

---

## v0.96.0 · Autosave in Preferences; the recovery offer at start (2026-12-14)

- refers-to: src/features/document/prefs.ts :: savingGroup (new), the General page; src/features/document.ts :: recover, the start-up offer; src/features/document/versions.ts :: what, Version kind auto; src/ui/i18n/keys.json and the 23 tables (Autosave, its note, Quit FormDesign, Recover)
- kind: feat
- logged: v0.96.0 · 2026-12-14

Preferences > General opens with Autosave: a select of Off, Every minute and Every 2, 5, 10 or 15 minutes. It shows 2 (the engine's default) from the first paint and takes the stored value from `GET /api/autosave` through `setValue`, which the enhanced dropdown follows, so nothing moves; a change is posted and the answer applied. Version History names an autosave "Autosaved". Recover Unsaved Documents now asks the engine (`POST /documents/recovery/open`) instead of reading the live recovery folder, and at start the window asks `GET /documents/recovery`; when the last session left copies, a toast names the document (or the count) and offers Recover. The four new strings were added to all 23 tables with `./formdesign i18n import`.

Checked in Chromium at 4x CPU slowdown and a 150 ms, 1.6 Mbit/s network, from a hard load: the recovery toast appears, Recover opens the document as a tab, Preferences > General shows Every 2 minutes, choosing Every 10 minutes stores 10 in `autosave.json`; cumulative layout shift 0 and no console errors. The window smoke tests (`frontend/tests/window`) pass. The desktop-only paths (drop events, quit, open-files) are type-checked and built, not run.

---

## v0.95.1 · menus and title bar at 125% and 150% in a browser tab (2026-12-11)

- refers-to: src/ui/ui-scale.ts :: cssZoom (is-css-zoom class), rootZoom (new); src/ui/menu.ts :: viewW, viewH, local, menuCap, barFloor, PopupMenu.showSub, openAt, openUnder, openBeside, MenuBar.open; src/styles/formdesign.css (fd-titlebar container rules)
- kind: fix
- logged: v0.95.1 · 2026-12-11

In a browser tab the interface size is CSS `zoom` on the root. `getBoundingClientRect`, `clientX/Y` and `innerWidth/innerHeight` are in viewport pixels, while `style.left/top`, `offsetWidth/Height` and `max-height` of a panel in `#overlay-root` are in the zoomed page's pixels, so at 150% a View menu opened half a button's width to the right of its title and below the bar, and its Interface Size submenu tested its room against the unzoomed width and opened past the right edge. Every measurement in menu.ts now goes through one space, the page's own: `rootZoom()` reads the root's computed zoom (1 in the desktop app, whose page zoom leaves the root unzoomed, and at 100%), rects pass through `local()`, the window size through `viewW()`/`viewH()`, and `openAt`/`openUnder` keep taking viewport coordinates from their callers and divide them once. A submenu with no room on either side is clamped inside the window. The title bar's tools fold at 1180 and 1020 px through media queries, which see the unzoomed width, so at 125% and 150% the tools kept their full width and the File to Help titles ran under them; with the root zoomed (`is-css-zoom`, set with the zoom before the first frame) the title bar is the `fd-titlebar` size container and the same folds apply at 1156 and 996 px of its content width (the media widths less its 12 px side padding), the same widths the desktop app reaches through its page zoom. At 100% and in the desktop app neither the class nor the container exists, so nothing there changes. Under 4x CPU and slow network a reload at 125% and 150% shows the folded title bar from its first visible frame.

---

## v0.95.1 · keys.json is collected from the source again (2026-12-11)

- refers-to: ../setup/i18n_keys.py :: TERNARY, GROUP, NAV, ROW, DOCK, DOCK_ADAPTER, ASIDE, block, dock_strings, collect (CALL now also reads `super(`); src/ui/i18n/keys.json; every table (82 rows)
- kind: fix
- logged: v0.95.1 · 2026-12-11

`./formdesign i18n keys` wrote keys.json only from what its patterns caught, so a regeneration dropped 17 live strings the tables translate, and keys.json had become a hand-kept list. The collector now reads: both arguments of the Preferences `group(title, note)` helper; both strings of a `toast(cond ? 'a' : 'b')` style call; `super('Dialog title')`; Home's `run(cmd, icon, label, title)` rows; text nodes that end in a capitalised aside such as "(AppImage)"; and the shared dock's `STRINGS` as the window shows them (`dock/strings.ts` overlaid with `dock-adapter.ts` `strings`, `{app}`, `{noun}`, `{example}` and `{start}` filled from its `words`, the `lead` added, sentences that keep a `{placeholder}` left out since the page translator matches whole text). `dock/strings.ts` is no longer scanned by the generic patterns, so the dock default the adapter overrides ("...with the agent button...") is not collected. A regeneration on a clean tree now holds every string the committed keys.json had, plus 85 live strings it lacked (Antigravity, Grok, Agent access, Unsaved Changes, Confirm, Path copied, the dock's tour, consent and status sentences and others); 82 of them had no rows, so each of the 23 full tables gained 82 rows through `./formdesign i18n import`, which also re-sorted eleven rows that had been added out of order. `./formdesign i18n check` reports 1945 of 1945 in every language.

---

## v0.95.0 · small fixes: AMOLED Black translated, an unused import (2026-12-11)

- refers-to: src/ui/i18n/keys.json and every table ("AMOLED Black"); ../setup/claude_launch.py (imports)
- kind: fix
- logged: v0.95.0 · 2026-12-11

The AMOLED Black theme's name was never in keys.json, so no table translated it and the swatch's title stayed English in every language; it now has a row in all 23 tables. `setup/claude_launch.py` imported `shutil` without using it. keys.json has drifted from what `./formdesign i18n keys` collects (it misses group notes and drops strings it cannot see); that is in the sprint's bug log rather than fixed here.

---

## v0.95.0 · the version in Preferences, About FormDesign (2026-12-11)

- refers-to: src/features/document/prefs.ts :: aboutGroup; src/styles/document.css (.fd-pr-version)
- kind: feat
- logged: v0.95.0 · 2026-12-11

Help > About FormDesign already said the version in its notice; Preferences > General > About FormDesign now shows "FormDesign <VERSION>" (from `version.ts`, so every release bump moves it) under its heading, above the licence texts. Home's side panel already carried the family header FormDeck has (the FormDesign mark, its name and "by nodemode.ai"), so Home is unchanged.

---

## v0.95.0 · 26 themes with FORM-DARK, a true black AMOLED, readable text on the accent (2026-12-11)

- refers-to: src/ui/themes.ts :: ThemeProfile.retired, THEMES (form-dark, amoled, paper, mist, sage, blossom; eight retired), DEFAULT_THEME, DEFAULT_ACCENT, PREVIOUS_THEME, PREVIOUS_ACCENT, accentInk, readChoice, applyTheme, themeSwatchesHtml; index.html (the boot script); src/styles/tokens.css (--text-on-accent); src/styles/panels.css (.cv-dock-marker::after, the tab-target label); src/styles/shell.css (.cv-vtl-clip); src/styles/formdesign.css (.cv-caption-btn.is-close:hover); src/features/document/prefs.ts :: ACCENTS, interfaceGroups, sync; src/ui/i18n/keys.json and every table (five rows)
- kind: feat
- logged: v0.95.0 · 2026-12-11

**The set.** The picker offers exactly 26 themes, 13 of them light. FormDesign's own 13 (90s, Duck, the four Pro greys, Classic, Solarized Dark, Adwaita Light and Dark, Breeze Dark, Soft Light and Dark) stay; the family set fills the rest with FORM-DARK first, Studio Dark, NodeMode Dark, Light, GitHub Dark, Midnight Blue, Forest, Sand, AMOLED Black and the new Paper, Mist, Sage and Blossom (all light). The family dark themes past those (Ember, Violet Haze, Slate, Mono Ink, Deep Ocean, Rose Noir, Terminal Green, High Contrast) are marked `retired`: the picker leaves them out, but they still apply, in the bundle and in the boot script, for anyone who has one saved. Graphite, Dusk, Fjord, Aurora and Cocoa were not added. FORM-DARK carries the greys AMOLED Black had until now (raised panels #141414); AMOLED Black is now #000000 for every background, panel and field (`--bg-tertiary` too), with #1f1f1f and #333333 lines.

**Defaults.** A person with no saved appearance gets FORM-DARK and `#ff6fae`, FormDesign's hue, which is also the first accent swatch. A saved record keeps exactly what it showed: generation 3 and 2 records fall back to the defaults before 0.95.0 (Studio Dark and `#f97316`, `PREVIOUS_THEME` and `PREVIOUS_ACCENT`) for any value they lack, and a generation 2 lavender still becomes orange. No storage key or generation changed. The inline boot script follows the same rules before the first paint. The Theme note names FORM-DARK as the family's own.

**Text on the accent.** `accentInk()` picks black or white by contrast for the accent, written as `--accent-contrast` by `applyTheme` and by the boot script (FormDesign already used `--accent-ink` for accent-tinted text). `--text-on-accent` now reads it, so primary buttons, highlighted menu rows, the Preferences rail tab, the timeline clip and the dock's drop labels are readable on a light accent such as the new pink (black text) and keep white on a dark one. The window close button's red hover keeps white, since it is not the accent.

---

## v0.95.0 · Interface Size in Preferences and under View (2026-12-11)

- refers-to: src/features/document/prefs.ts :: scaleSeg, scaleCustom, scaleGroup, showScale, sync, open; src/ui/shell.ts :: ui.scale.in, ui.scale.out, ui.scale.reset, uiMenu (View); src/styles/document.css (.fd-pr-scale); src/ui/i18n/keys.json and every table (three rows)
- kind: feat
- logged: v0.95.0 · 2026-12-11

Preferences > Interface has Interface Size: the presets 75, 90, 100, 110, 125 and 150% as a segmented control and a Custom percentage (50 to 200; out-of-range values are clamped by `setScale`, anything else puts the shown value back). Opening Preferences asks the shell for the kept value (`syncScale`), and the group follows `formai:ui-scale` from wherever the size changes. View > Interface Size holds Zoom In, Zoom Out (10% steps, greyed at the ends) and Actual Size (ticked at 100%); the palette finds them under that path. Ctrl or Cmd with `=`, `-` and `0` (and `1`) already zoom the page on the canvas, so `scaleChord` is not bound and the interface size items carry no keys. The new sentences are translated in the 23 tables; Zoom In, Zoom Out, Actual Size and Custom already were.

---

## v0.95.0 · the family's interface scale, booted before the first frame (2026-12-11)

- refers-to: src/ui/ui-scale.ts (new, the family's copy); src/main.ts (bootScale first)
- kind: feat
- logged: v0.95.0 · 2026-12-11

`ui-scale.ts` is the family's module unchanged: presets 75 to 150%, a custom 50 to 200%, saved as `formai.uiScale`. In the desktop app it calls the shell's `ui_scale_set` (page zoom, kept by the shell); in a browser tab it sets CSS `zoom` on the root. `main.ts` imports it first and calls `bootScale()` before anything else runs, in the same task as the window's modules, so a browser tab is zoomed before its first paint; the desktop shell has already applied its zoom as the page started. FormDesign had no interface scale of its own, so nothing is carried over.

---

## v0.95.0 · the applications menu notice and switch (2026-12-11)

- refers-to: src/ui/desktop-entry.ts (new: entryStatus, setEntry, announceEntry); src/ui/toast.ts :: toast (action); src/styles/panels.css (.cv-toast-act); src/app.ts :: startApp; src/features/document/prefs.ts :: menuEntryGroup; src/ui/i18n/keys.json and every table (six rows)
- kind: feat
- logged: v0.95.0 · 2026-12-11

Once the window is revealed, `announceEntry` asks the shell `desktop_entry_status` (only inside Tauri; in a browser it does nothing) and, when the outcome is `added`, shows one notice through the existing toast with a Remove button; `sessionStorage` keeps it to once per run of the window. `toast` takes an optional action: the notice then holds the text and a `cv-btn`, stays 15 s, and the button removes the notice and runs the action. Remove calls `desktop_entry_set(false)` and says whether it worked. Preferences > Interface has an Applications menu group with "Add to the applications menu (AppImage)", hidden unless the shell says it runs from an AppImage; its box reflects and changes the setting. The notice says "in Preferences", the dialog's name in FormDesign. All six new sentences are translated in the 23 tables.

---

## v0.95.0 · Install buttons and Install commands (2026-12-11)

- refers-to: src/dock-adapter.ts :: formdesignDock (install); src/features/agent-dock.ts :: INSTALLS, installTerminal; src/ui/i18n/keys.json and every table (five "Install <Program>" rows)
- kind: feat
- logged: v0.95.0 · 2026-12-11

The adapter gives the dock 2.3 `install(kind, {cols, rows})`, which posts `/api/agents/programs/install` and returns the tab's record, so a missing program's More agents row and Claude Code's not-installed note show an Install button; one click runs the maker's installer in a dock tab with the command shown, and the dock opens the program when the tab ends and it is found. The command catalogue has Install Claude Code, Codex, Cursor, Antigravity and Grok (`ui.agents.install.<kind>`, marked risky), which open the dock and call `Dock.install`. The five labels are translated in all 23 tables.

---

## v0.95.0 · Grok in the dock (2026-12-11)

- refers-to: src/dock-adapter.ts :: OwnKind, KINDS, NAMES, record, formdesignDock (tabs, agentStatus); src/features/agent-dock.ts (Dock<OwnKind>); src/features/document/prefs.ts :: claudeSection (grokBin); src/ui/i18n/keys.json and every table ("Grok program")
- kind: feat
- logged: v0.95.0 · 2026-12-11

The adapter's own kinds are `OwnKind = 'antigravity' | 'grok'`: `grok` is listed in `tabs().builtin`, named Grok in tab titles, and reported by `agentStatus()` from the engine's five programs. Preferences > Agents has a Grok program field beside the other four, translated in all 23 tables. Agent Connect's Set up buttons stay with the four programs `agents install` writes for.

---

## v0.95.0 · the shared dock is module 2.3.1 (2026-12-11)

- refers-to: src/dock/ (every file, from the family's reference copy); ../setup/agents.py :: DOCK; ../agents/manifest.json (dock.tabs)
- kind: feat
- logged: v0.95.0 · 2026-12-11

Every file of `src/dock/`, `MANIFEST.json` and `CONTRACT.md` included, is the family's module 2.3.1 unchanged. 2.3.0 adds Grok as a further program the adapter may offer, an Install button in a missing program's More agents row and in Claude Code's not-installed note when the adapter gives `install`, and Claude Code as the tab the dock opens on when it has none and Chat was not the last tab shown. 2.3.1 gives both Install buttons the adapter's base button class too, so they draw as `cv-btn cv-btn-primary`. An adapter written for 2.2.x compiles unchanged. FormDesign does not translate the module's own sentences, so its language tables gain none. `DOCK.tabs` in `setup/agents.py`, and so `agents/manifest.json`, lists `grok`; the adapter and the engine offer it in the next entries.

---

## after v0.94.0 · the launcher claim code, signed element URLs and a guarded answer (2026-12-09)

- refers-to: src/engine/window-key.ts (claimCode, loadWindowKey, loadSignKey, signed, canonicalQuery); src/engine/url-sign.ts (new: sha256, hmacSha256, fromBase64Url, hex); src/engine/client.ts :: connect; src/editor/editor.ts :: pageUrl; src/ui/home.ts :: thumb; src/features/glyphs.ts, find.ts, cloud-fonts.ts, claude.ts, animation.ts, document/versions.ts, make/api.ts :: thumbUrl, packImageUrl; src/features/artboards.ts, image-edit.ts, book.ts, plugins.ts; src/dock-adapter.ts :: RISKY_NOTE, ANSWER_GUARD_MS, subscribe, answer, consentAlwaysAll, tourAskBody; tests/window/test_window.py
- kind: fix
- logged: after v0.94.0, no version yet · 2026-12-09

**The key.** The desktop shell still hands the key in `__FORMDESIGN_WINDOW_KEY`. In a browser the window reads `#claim=<code>` from the address, keeps it in sessionStorage for a reload and removes it from the address with `history.replaceState` at once. It tries a key kept from earlier in this tab first (a ticket request proves it), and only then posts the code. The code is dropped from sessionStorage after the attempt, whatever the answer.

**Signed URLs.** After the key, the window fetches the per-start signing key (`POST /api/window/sign`) and signs, synchronously, every URL the browser loads without a header: page tiles and previews, fonts and glyph previews, thumbnails, motion snapshots, chat images, pack images. The signature is HMAC-SHA256 over the decoded path, the expiry and the sorted query as JSON, the first 32 hex digits, with the expiry rounded to the minute so repeated loads hit the cache. `url-sign.ts` has a plain SHA-256 because SubtleCrypto is asynchronous and these URLs are built in synchronous code. The signing key is fetched again whenever the engine socket reconnects, so a restarted engine's new key is picked up. The four fetches that sent no header (artboard export, image edit, book export, plug-in entry) now send the window key.

**Questions.** An answer given within a second of the question set changing is refused with a message, so a click meant for one question cannot land on the next. "Always" reads "Always allow this tool, for any outside agent, until FormDesign restarts". The tour and the risky note say what is asked now: every change by an outside agent and any file outside the agent folders. These strings are adapter overrides, so the i18n tables are unchanged.

**Seen.** The frontend build and `npm audit` pass; the window smoke opens `/#claim=<code>`, claims, loads with no refused request and leaves no code in the address. The JS HMAC was checked against Python's `hmac` for the same key and message.

---

## v0.94.0 · right-click menus keep under the menu bar, take the same cap and show the hint (2026-11-30)

- refers-to: src/ui/menu.ts :: barFloor (beside menuCap); PopupMenu.openAt
- kind: removed-code
- logged: v0.94.0 · 2026-11-30

FORM-MENU-OVERLAP-FIX 1.2.0, rule 5 and section 3b. Every menu opened at a point goes through `openAt`: the layers, pages and links panels' right-click menus and the panel group menus (`features/pages/shared.ts` `openMenu`, `PanelGroup.menuHost`) and the group head's right-click menu (`ui/shell.ts` `groupMenuFor`). `openAt` clamped its top to 4 px from the window top with only the stylesheet's `calc(100vh - 8px)` as a cap, so a long one could cover the bar. It now sets `floor` to `barFloor()`, the `.cv-menubar` bottom + 4 (4 when the bar is hidden for the macOS system menu, `height` 0), sets `max-height: menuCap(floor)` while hidden and before measuring, clamps the top to the floor and sets the hint before it shows. The pointer-corner placement (below and right, flipped above or left) is unchanged, and its submenus take the floor and cap through `root().floor`. `ui/dropdown.ts` (`.cv-dd-pop`) is a select list anchored to its button, not a menu opened at a point, and is left as it was.

Removed from `openAt`:

```ts
    const top = Math.max(4, Math.min(fitsBelow ? y : y - h, window.innerHeight - h - 4));
```

---

## v0.94.0 · a cut-off menu shows a fade and a small pill at its bottom while rows remain below (2026-11-30)

- refers-to: src/ui/menu.ts :: PopupMenu.list, the constructor's panel markup and scroll listener, setItems, showSub, openAt, openUnder, openBeside, showMore (new, after openBeside); src/styles/panels.css :: @property --menu-more, .cv-menu:not([hidden]), .cv-menu-list, .cv-menu-more, .cv-menu.has-more, .cv-menu.no-fade (after .cv-menu::-webkit-scrollbar)
- kind: removed-code
- logged: v0.94.0 · 2026-11-30

FORM-MENU-OVERLAP-FIX 1.2.0, rule 8 and section 3a. The menu card is glass, so a gradient over the rows would show as a band and a mask on the card would fade its border and shadow. The panel is now a card that does not scroll (`display: flex; overflow: hidden` while shown) holding `.cv-menu-list`, which scrolls and carries the mask, and `.cv-menu-more`, the 56 by 12 pill with the down chevron on `--glass-bg` and `--glass-border`. The inline `max-height` stays on the panel; rows, separators, `subTop` and every `scrollTop = 0` moved to the list. `showMore` sets `has-more` while the list has rows below; with `instant` it sets `no-fade` around the change and forces a style read, so a menu opens with the hint already in place. Fade out 160 ms (base rule), back in 490 ms (`has-more`), none under reduced motion. `--menu-more` is a registered property so the mask animates. The list hides its scrollbar as the panel did. `has-checks` stays on the panel; its rules are descendant selectors. Nothing outside menu.ts reads the panel's children or `scrollTop`. The hint shows only on a menu with a floor; right-click menus get one in the next entry.

Removed from the constructor:

```ts
    this.panel = el('<div class="cv-menu" role="menu" hidden></div>');
    this.panel.addEventListener('scroll', () => { if (this.panel.scrollTop !== this.subTop) this.closeSub(); }, { passive: true });
```

Removed from setItems, showSub, openAt, openUnder and openBeside (each line replaced by the same line on `this.list`):

```ts
    this.panel.textContent = '';
      if (item === '-') { const s = el('<div class="cv-menu-sep"></div>'); this.seps.push(s); this.panel.appendChild(s); continue; }
        this.panel.appendChild(node);
      this.panel.appendChild(node);
    this.subTop = this.panel.scrollTop;
    this.panel.scrollTop = 0;
```

---

## v0.94.0 · menu-bar menus open under the bar, at most three quarters of the window tall (2026-11-30)

- refers-to: src/ui/menu.ts :: MENU_SHARE, MENU_PAD, menuCap (top of file); PopupMenu.floor; PopupMenu.openUnder (new, after openAt); PopupMenu.openBeside; MenuBar.open
- kind: removed-code
- logged: v0.94.0 · 2026-11-30

FORM-MENU-OVERLAP-FIX 1.2.0, rules 1 to 3. `MenuBar.open` placed its menus with `openAt`, the right-click routine: a menu taller than the room under the bar was flipped above its point and clamped to 4 px from the window top, over the bar, and the stylesheet's `calc(100vh - 8px)` cap was bigger than that room. Bar menus now go through `openUnder`: the top is the button's bottom + 4 and nothing moves it up; the inline `max-height` is `menuCap(top)`, `min(75% of innerHeight, innerHeight - top - 4)`, set while the panel is hidden and before it is measured, so it never paints at the wrong size. The rest scrolls. The top is kept as the menu's `floor`; a submenu reads its root's floor, takes the same cap before measuring and is never placed above it. The menubar closes its menu on `resize`, so the cap follows the window height without recomputing.

Removed from `MenuBar.open`:

```ts
    m.menu.openAt(b.left, b.bottom + 4);
```

Removed from `openBeside`:

```ts
    this.panel.scrollTop = 0;
    const w = this.panel.offsetWidth, h = this.panel.offsetHeight, pad = 4;
    const right = row.right - 2, left = row.left - w + 2;
    const x = right + w <= window.innerWidth - pad ? right : Math.max(pad, left);
    const y = Math.max(pad, Math.min(row.top - pad, window.innerHeight - h - pad));
```

---

## after v0.93.1 · Preferences > General > About FormDesign shows the third-party notices (2026-11-29)

- refers-to: src/features/notices.ts (new) :: thirdPartyNotices; src/features/document/prefs.ts :: aboutGroup; src/styles/document.css :: .fd-pr-notices, .fd-pr-notices-text; src/ui/i18n/keys.json and the 25 tables (three rows)
- kind: feat
- logged: after v0.93.1, no version yet · 2026-11-29

General has an About FormDesign group between Settings Storage and Reset with a closed Third-party notices section. Opening it the first time fetches `GET /api/notices` and shows THIRD-PARTY-NOTICES.txt in a scrolling, selectable block that is never translated; a failed fetch says so, names the file beside the app, and tries again on the next opening. The three new strings have rows in every table.

---

## after v0.92.0 · the token file defines the seven FormVis names it lacked (2026-11-20)

- refers-to: src/styles/tokens.css
- kind: style
- logged: after v0.92.0 · 2026-11-20

The family's design alignment, FormVis's token names being the family's names. FormDesign shared 147 of FormVis's 154 token names with the same values (dark, light and AMOLED blocks alike), so the step is the seven it lacked, with FormVis Studio Dark's values: `--z-under` -1, `--z-local-2` 2, `--z-local-4` 4, `--z-local-5` 5 beside `--z-base`, `--cv-tabs-h` 34px, `--cv-action-blue` #3b82f6 and `--cv-action-violet` #8b5cf6. FormDesign's one own name in the file, `--shadow-ink`, has no FormVis counterpart and stays as it is; its local stacking is written as `calc(var(--z-base) + n)` in the rules, which this pass does not rewrite. No rule, literal, layout, accent, base font size or z value changed. Seen in headless Chromium at 1440 by 900 on the three demo pages, rebuilt by `npm run demo`: Studio Dark, Light and Sand give the same screenshots pixel for pixel before and after (9 of 9 pairs, 0 pixels differ); the resolved tokens go from 148 to 155 names, the seven above, with no value changed; a cold load under 4x CPU throttle paints #111111 on its first frame after the blank page, no white frame.

---

## v0.91.0 · the three browser demos are rebuilt from this tip (2026-11-20)

- refers-to: ../demo/index.html, ../demo/assets/demo.js, ../demo/assets/demo.css, ../demos/event/index.html, ../demos/report/index.html
- kind: chore
- logged: v0.91.0 · 2026-11-20

`npm run demo` was run on this tip, so the pages carry the window of now: the AMOLED Black theme in the pre-paint boot, the shared dock 2.2.1 with its four agent tabs and the guide that names them. The recordings (`assets/session.js`) are unchanged; they cannot be remade without the engine's recording run, so the status bar still shows the core version that was recorded. Each page was opened once from `file://` in headless Chromium (Playwright 1.63.0): each drew (`app-ready`, six canvases) and its console held no error.

---

## v0.91.0 · the shared dock is module 2.2.1: its guide names Codex, Cursor and Antigravity (2026-11-20)

- refers-to: src/dock/* (16 entries with MANIFEST.json, FormVis 23b01889, never edited here)
- kind: chore
- logged: v0.91.0 · 2026-11-20

Every file of `src/dock/` was copied unchanged from FormVis 23b018892caa30eae5654a2f98611bd81f0f77ad. Three differ from 2.2.0: `strings.ts` (the guide's two sentences for a computer with Claude Code now end "Codex, Cursor and Antigravity each get a button of their own here when they are on this computer."), `CONTRACT.md` (its 2.2.1 section) and `MANIFEST.json`. No adapter change is needed. FormDesign does not translate the module's own sentences (its language tables carry none of them), so there was nothing to translate again. No check here pins the module's version beyond the manifest itself; `tests/test_dock_manifest.py` (12 passed) and `setup/agents.py sync --check` ("in step") were run on the copy.

---

## after v0.88.0 · the shared dock is module 2.2.0, and Antigravity is its fourth agent tab (2026-11-19)

- refers-to: src/dock/* (16 entries with MANIFEST.json, FormVis ddc893ae, never edited here; agents.ts is new); src/dock-adapter.ts :: KINDS, NAMES, record, formdesignDock (its type, tabs, errors.kind); src/features/agent-dock.ts :: dock, installTerminal; src/features/connect.ts :: INSTALL; tests/window/test_window.py
- kind: feat
- logged: after v0.88.0, no version yet · 2026-11-19

**What changed.** The folder is copied whole again, at 2.2.0. The adapter is typed `DockAdapter<'antigravity'>`, lists `antigravity` in `tabs().builtin`, and maps a session whose preset is `antigravity` to that kind; the dock is held as `Dock<'antigravity'>`. `terminal.open` already posts the kind as the preset, and `agentStatus()` already returns what the engine answers, which now has the `antigravity` key. `errors.kind` also answers `notInstalled` for the finder's sentences ("was not found. Looked in", "but does not start"), which the engine now sends in place of "is not installed". Agent Connect's set-up row has a fourth button, Antigravity; its tooltip is the shared one and says skills are written too, which is not so for Antigravity (the MCP server only).

**The window test.** `test_a_core_toast_request_reaches_the_screen` takes the window's key from the page's own claim and sends it with its two posts (its own commit); not run here, no Playwright in this machine's virtualenv.

**Seen.** `tsc --noEmit` clean. Not looked at in a browser: the fourth button, the row in More agents and the tab were not seen in a window; the engine side was seen through the routes (see the backend log).

---

## after v0.88.0 · the terminal panel is the family's shared dock, module 2.1.0 (2026-11-19)

- refers-to: src/dock/* (15 files, FormVis 8bbdf61b, never edited here); src/dock-adapter.ts :: formdesignDock, oldHeight, consentRequest, channel, record, DOCK_KEY, DOCK_SIZES; src/features/agent-dock.ts :: installTerminal, registerChat, openChat, documentContext; src/styles/dock-tokens.css; src/styles/dock-layout.css; src/styles/columns.css (.fd-app .cv-main, is-panels-hidden); src/styles/shell.css (is-panels-hidden rows; the Home rule removed); index.html (second pre-paint block, stylesheet links); src/app.ts (SHELL); src/features/claude.ts :: ClaudePanel.send; src/features/connect.ts; src/ui/home.ts; src/ui/i18n.ts :: SKIP
- kind: feat
- logged: after v0.88.0, no version yet · 2026-11-19

**What it is.** FormDesign's own terminal dock (`features/terminal.ts`, `styles/dock.css`, the `section.fd-dock` markup in `app.ts`) is replaced by the family's module. The folder is another repository's: it is copied whole and checked by hash (`./formdesign agents sync --check`); a change to it is made in FormVis and arrives as a new version. Everything FormDesign-specific is in the adapter and the two stylesheets.

**Why the key is `formdesign.agentDock`.** `formdesign.dock` is the panel layout's key (`ui/dock.ts`) and `features/workspaces.ts` reads it to tell a first run. The old height lived under `formdesign.dock.height` as a bare number, which the module's JSON reader would have dropped, so `oldHeight` reads it and the module moves it once (with `seen`, since a person who resized the old dock does not need the first-time guide; Show me around is in the dock's menu).

**Layout.** The dock was the last child of `.cv-stage-col`. It is now a child of `.cv-main` with two grid areas: `termb`, a third row under the canvas column (the same box as before: 304, 592, 846 by 280 at 1440 by 900 with default panels), and `term`, a seventh column at the far right from the options bar down to the status bar. Both tracks are `--ft-dock-h` and `--ft-dock-w`, 0px unless `data-ft-dock="open"` on that side, so a closed dock takes no room and the two `is-panels-hidden` rules (both `!important`) had to learn the new tracks or the implicit ones would size to content. The right side is offered from 1200 px of window width and is at most 0.3 of it: a share of the window, not of the canvas column, because the pre-paint script has to compute the same number before any layout exists. Home is a fixed layer over the window: it stops above the dock at the bottom (`bottom: status + --ft-dock-h`) and left of it at the right (`right: --ft-dock-w`); the ResizeObserver that fed `--fd-home-dock` is gone. Full-screen mode sets both tracks to 0 and hides the dock.

**Pre-paint.** The second function in the head script reads the stored state (or the old height), clamps as `placement.ts` does (140 to 0.7 of the height; 320 to 0.3 of the width; right only from 1200 px) and sets `data-ft-dock`, `data-ft-dock-side`, `data-ft-dock-h`, `data-ft-dock-w`, `--ft-dock-size`, `--ft-dock-wsize`. Seen under 4x CPU, 40 ms latency, 200 kB/s, cache off, every animation frame sampled: remembered at the bottom (300), 2,122 frames, the canvas box `304,114,846,458` in every frame it exists; at the right (400), 2,121 frames, `304,114,446,758` in every frame. A side switch with a shell running: two layouts, the same `.ft-term` element, its output kept. AMOLED Black and back: one layout, dock `rgb(17, 17, 17)` to `rgb(0, 0, 0)` and back, terminal text `rgb(247, 247, 247)` to `rgb(237, 237, 237)` and back, same element.

**The chord stays the command's.** `ui.terminal.toggle` owns Mod+J, can be rebound and is a native menu accelerator, so the module must not listen for a fixed key everywhere. `isDockChord` is true only for an event from inside `.ft-dock` whose key is the one `commands.forEvent` maps to `ui.terminal.toggle` now; outside the dock the registry (or the native menu) calls `dock.toggle()`. `passKey` lets nothing else out, as the old dock did (`root.addEventListener('keydown', e => e.stopPropagation())`): Shift+Mod+J and Alt+Mod+J typed inside the dock still go to the terminal. On macOS Mod is Cmd, so Ctrl+J still reaches the shell. The Hide button's tooltip is filled once from the binding at start (the module has no relabel).

**The terminal stream.** `channel(id)` takes a one-time ticket per connection and opens `/api/term/{id}/ws?ticket=...&notices=1`: output arrives as bytes and goes to xterm as bytes, the end of a program is the typed `exit` notice (no more matching on the printed "Restart runs it again" line), input is sent as bytes and resize as `{"resize":[cols,rows]}`. Frames sent before the socket opens wait in a short list. Equal titles are numbered when a tab is first seen ("Terminal", "Terminal 2") and not renumbered when one closes.

**Chat stays FormDesign's pane** (`chat: { pane, ask: 'line' }`): Markdown, the meter, pictures, From Claude Code and the chips are not in the module's Chat. The module's line is Chat's input on the Chat tab and asks Claude Code on every other tab; the adapter adds the document, page and selection in both. `ClaudePanel.send` answers whether it sent, so the line keeps the text when Claude Code is missing or the request fails. A chip fills the line through `.ft-dock-ask input`.

**The question.** The engine's `approval` event becomes the module's request (`offers` from `answers`, `always: 'agent'`, `expires` from `expiresAt`, the arguments as a second note), `approvals` with `withdrawn` removes it, and the waiting list is read again from `GET /api/agents` on every engine connection, so a reload shows a waiting question again. The title is worded for one step ("to run this step in FormDesign") and a note says that only steps like it are asked about, because FormDesign does not ask before ordinary edits. Agent Connect's toast for a waiting question is removed (the dialog says it); the panel still opens on its Waiting for you card and still answers. The stored choice maps to the master switch: off is Blocked, on is Ask; there is no app-wide Allowed here and the module never sets one.

**Sentences.** `t` returns the English and the page translator translates it in place, so a language change still finds the English. The old dock's sentences are kept word for word where they exist in the tables (`empty`, `chatPlaceholder`, `consentChanged`); the module's new sentences show in English until the 25 tables get them as whole sentences. `keys.json` was not regenerated, so no table is half filled. `.ft-notranslate`, `.ft-consent-what` and `.ft-consent-notes` are on the translator's skip list.

**Known differences from the old dock.** The dock remembers being open, so a window that was closed with it open starts a shell at load if no session is running. Tabs that end are struck through by the module's `is-ended`. "Send to Claude" on the Chat tab's send button now reads "Send to Claude Code" on every tab. A missing Claude Code is a note in the dock with the install line and a Copy button, not a toast. New Terminal with the dock closed and sessions running opens the dock without adding a tab. Pixels at 1440 by 900 against the old dock: closed 0; on a shell 8,343 (8,336 inside the dock box: four new head buttons and a strip about 10 px high along the bottom of the terminal area that the old dock left the colour of the page behind it; 7 elsewhere, not explained); on Chat 873, all inside the dock box (the new head buttons).

**Removed code, quoted.** The whole of `src/features/terminal.ts` (448 lines; `git show df6ecd0:frontend/src/features/terminal.ts`) and `src/styles/dock.css` (34 lines). Its parts that had no other record:

```ts
const HEIGHT_KEY = 'formdesign.dock.height';
const isToggle = (e: KeyboardEvent): boolean => (isMac ? e.metaKey : e.ctrlKey) && !e.altKey && !e.shiftKey && e.code === 'KeyJ';
root.addEventListener('keydown', (e) => { e.stopPropagation(); if (isToggle(e)) { e.preventDefault(); this.hide(); } });
setClass(this.ws.root, 'is-dock-open', open);
const ws = new WebSocket(`${proto}://${location.host}/api/term/${encodeURIComponent(tab.id)}/ws?ticket=${encodeURIComponent(ticket)}`);
ws.onmessage = (e) => { const data = new Uint8Array(e.data as ArrayBuffer); tab.term.write(data); if (!tab.exited && /Restart runs it again\]/.test(new TextDecoder().decode(data.slice(-120)))) { tab.exited = true; this.paintTabs(); } };
setText(q(t.node, '.fd-dock-tab-title'), same.length > 1 ? `${t.title} ${same.indexOf(t) + 1}` : t.title);
if (p && !p.available) { toast(`Claude Code is not installed. Install it with: ${p.install ?? 'npm install -g @anthropic-ai/claude-code'}`, 'error'); return; }
{ id: 'ui.terminal.new', label: 'New Terminal', run: async () => { const made = await d.show(); if (!made) await d.open(); } },
```

```css
.fd-dock { position: relative; flex: none; display: grid; grid-template-rows: 34px minmax(0, 1fr) 40px; height: var(--fd-dock-h, 280px); min-width: 0; min-height: 0; background: var(--surface-0); border-top: 1px solid var(--line-1); }
.fd-dock-rsz { position: absolute; top: -3px; left: 0; right: 0; height: 6px; cursor: row-resize; z-index: var(--z-raised); }
.fd-term { position: absolute; inset: 6px 4px 0 10px; }
.cv-app.is-screen-full .fd-dock { display: none; }
.fd-app.is-dock-open .cv-home { bottom: calc(var(--cv-status-h) + var(--fd-home-dock, 280px)); }
```

From `ui/home.ts`: `new ResizeObserver(() => setStyleVar(this.root, '--fd-home-dock', `${dock.offsetHeight}px`)).observe(dock);`. From `features/connect.ts`: `if (e.what === 'approval' && e.client !== 'assistant') toast(`${e.client} asks to run ${e.tool}: it ${e.reason}. Approve or decline in Agent Connect.`);`.

## v0.88.0 · AMOLED Black, a true-black theme for OLED screens (2026-11-19)

- refers-to: src/ui/themes.ts :: ThemeProfile, THEMES['amoled'], applyTheme; index.html (critical style, OLED table, PROFILES['amoled'], pre-paint script); src/styles/tokens.css (:root[data-oled])
- kind: feat
- logged: v0.88.0 · 2026-11-19

A theme with id `amoled`, label "AMOLED Black", for screens where a `#000000` pixel is off. Surfaces (`--bg-primary`, `--bg-secondary`, `--bg-node`, `--canvas-bg`) are `#000000` and panels are told apart by borders alone (`#262626`, `#3a3a3a`); `--bg-tertiary` stays `#141414` because inputs, menus and selected rows use it as their only fill. Text is `#ededed`, `#a6a6a6` and `#858585` (17.9, 8.6 and 5.7 to 1 on black). The pasteboard dot grid is `#262626`. The accent is the person's own and is not touched. The profile has no `--node-shadow`, like the family's other additions of this kind.

The profile is in both tables, `THEMES` and the pre-paint `PROFILES` in `index.html`, because a theme present in one and not the other paints Studio Dark first and then switches. `ThemeProfile` gains `oled?: boolean`; `applyTheme` sets `data-oled` on `html` for an oled profile and removes it for every other, touching the attribute only when it changes, and the pre-paint script sets it beside the theme before first paint (an `OLED` table next to `LIGHT`). The critical inline style gives `body` `#000000` while `data-oled` is set, so the frame before `tokens.css` arrives is black too. The picker lists it with the others: the Preferences swatch grid and theme list are built from `THEMES`.

`tokens.css` hangs the true-black exceptions on `:root[data-oled]`, never on the theme id, so a later OLED profile only needs the flag: `--bg-hover` and `--border-soft` become 10% and 12% white (the usual 6% and 8% are too close to black to read), `--surface-1` (the mix that tints the title bar, rail, tabs and Home boxes) becomes `--bg-primary`, and `--line-0` (black on black) becomes `--border-color`. This app's tokens are the formvis ones, so the names are formvis's; the rail's accent glow rule that FormVis needed was not added here because it was not measured.

Checked in headless Chrome at 1440 by 900 against the Vite dev server and the engine, with 4x CPU throttling, 150 ms latency, 200 KB/s and the cache off: cold load with `amoled` saved, 26 frames from the first commit to the app being ready, every frame `#000000` at the four corners and at the title bar, sidebar (top, middle, foot) and main area of the Home view (the demo posters are document content and keep their colours). NOT checked: a hard reload as a second run, a live switch with node identity and bounding boxes compared, and every surface of the editor view (canvas surround, layers and inspector panels, rulers, review pages), because no document opens here (the layout core is not built). Those surfaces may still mix a tint or a hard-coded near-black and need a measurement with a document open.

## v0.88.0 · Agent Connect says once, in its own line, that the saved agent permission was reset to Ask (2026-11-19)

- refers-to: src/features/connect.ts :: ConnectPanel (the `.fc-seal` line, render); src/styles/connect.css (.fc-seal); src/ui/i18n/keys.json; src/ui/i18n/tables/*.json
- kind: feat
- logged: v0.88.0 · 2026-11-19

When the engine reports `sealBroken` (the stored agent choice was changed outside the app and has been reset to Ask), the first section of Agent Connect shows "The saved agent permission was changed outside FormDesign, so it is back to Ask." This replaces the toast the earlier 0.88.0 change raised from the same flag. The sentence is always in the panel's markup, so its line is reserved: it is hidden with `visibility` and shown by toggling one class (`is-on`) only when the flag differs, so no node is added, removed or rebuilt and nothing moves. The engine clears the flag at the next window write that confirms the choice, and the line empties then. The string is in `keys.json` (collected by `setup/i18n_keys.py keys`) and in all 23 complete language tables; the two regional variants fall back to their parent.

Checked: the engine side was run earlier (hand edit caught, `sealBroken` reported, a window write clears it); `setup/i18n_keys.py check` reports every complete table at 1833 of 1833. NOT checked in a page: Agent Connect only renders with a document open, and no document opens here because the layout core is not built, so the line was not seen on screen. A test plan is in /home/claude/form/out/test_plan/formdesign.md.

## v0.88.0 · a reload in development tries the kept key before asking the engine again (2026-11-19)

- refers-to: src/engine/window-key.ts :: loadWindowKey
- kind: fix
- logged: v0.88.0 · 2026-11-19

When the desktop shell has not set the key, `loadWindowKey` now tries the key kept in `sessionStorage` first, by asking for a socket ticket with it, and asks `POST /api/window/key` only when that fails. The engine hands out its development key once, so with the old order every reload asked again, was refused with 409 and the engine logged a second claim that never happened. The kept key is dropped (and the bootstrap asked) only when the ticket request is refused or cannot be made; after a refused bootstrap the kept value is still the last resort, as before.

Checked in headless Chrome against the Vite dev server and the engine on a fresh data folder: load, reload, reload. The engine saw one `POST /api/window/key` (200) and none after; each load then sent `POST /api/window/ticket` with the key header and was answered 200, and the terminal's `POST /api/term` from the page was answered 200.

## v0.88.0 · the window takes the engine's key once and sends it on every write (2026-11-19)

- refers-to: src/engine/window-key.ts; src/engine/client.ts :: api, EngineClient.connect; src/main.ts; src/features/terminal.ts :: connect, attachSocket; src/features/assistant.ts :: submit; src/features/assignments.ts :: form; src/features/connect.ts :: render
- kind: feat
- logged: v0.88.0 · 2026-11-19

`loadWindowKey` runs first in `main.ts`: it reads `window.__FORMDESIGN_WINDOW_KEY` (set before the page by the desktop shell, only for the engine's own origin), deletes the global and keeps the key in a module variable; from source it asks `POST /api/window/key` once and keeps the answer in `sessionStorage` so a reload of the tab still works. `api()` adds `X-Formdesign-Window-Key` to every request, and the two raw writes (the assistant stream and the assignment package upload) add it too. The two sockets ask `POST /api/window/ticket` first and open with `?ticket=`; the terminal no longer reads a token from `GET /api/term`. The other raw `fetch` calls are plain reads of pictures and files and need nothing. Nothing on screen changes; Agent Connect shows one notice, once, when the engine reports that the stored agent access was changed outside the app (or is protected for the first time).

Checked in headless Chrome against the Vite dev server and the engine: the page booted, took the key through the development bootstrap (the global was already gone and the key was in `sessionStorage`), opened the live socket and a terminal socket each with a ticket, `POST /api/term` from the page answered 200 with the key and the shell printed its prompt in the dock, and no write left the page without the header. The only failing request was `GET /api/workflow` (422), because the layout core was not built in that environment.

## Org-navi-map

```
frontend/
├── index.html                    critical style, the pre-paint theme boot, stylesheets in order
├── package.json                  Vite, TypeScript; @fontsource families (dev) feed the template font library
├── vite.config.ts                5196, host false, strictPort; /api (with sockets) and /mcp to 8196
├── tsconfig.json                 strict, bundler resolution
├── oc_install(.bat)              npm install
├── boot_frontend(.bat)           npm run dev
├── HASHOUT_LOG.md                this log
├── public/
│   ├── favicon.svg, favicon.ico, apple-touch-icon.png   the FormDesign mark
│   └── splash.html               the desktop splash while the engine starts
└── src/
    ├── main.ts                   entry
    ├── app.ts                    composition root: the SHELL markup, home screen, engine status
    ├── version.ts                VERSION
    ├── engine/
    │   └── client.ts             socket RPC to the engine, binary frames, change events, REST helper
    ├── editor/
    │   ├── editor.ts             the Editor singleton: docs, layout, selection, tools, exec, inspect
    │   ├── viewport.ts           512 px tiles, damage invalidation, overlays, zoom and pan
    │   └── input.ts              pointer and key routing to the core (wantsText from each pointer reply)
    ├── features/                 one module per feature, registered through ui/workspace.ts (index.ts lists them)
    │   ├── make*, properties*, pages*, document*   Make, Properties and text panels, Pages, Layers, Links, dialogs
    │   ├── properties/hub.ts     the Styles tab: paragraph, character and object styles behind one switch
    │   ├── rulers.ts             canvas rulers and drag-out guides (guide.add)
    │   ├── glyphs.ts, tabs.ts    the Glyphs and Tabs panels (fonts load from /api/core/font)
    │   ├── table.ts              the Table panel
    │   ├── object-styles.ts      the Styles tab's object view: apply, New, Options, Redefine, Delete (core objectStyles)
    │   ├── review.ts             the Review group: Changes, Notes, Conditions
    │   ├── separations.ts        Separations Preview and the ink limit (tile options), Overprint Preview
    │   ├── find.ts               the Find/Change window (findChange, /api/find/queries)
    │   ├── spelling.ts           Check Spelling, Dynamic Spelling, the document dictionary
    │   ├── pathtype.ts           Type on a Path Options (pathType, type.pathOptions)
    │   ├── floating.ts           drag and remembered position for floating windows
    │   ├── interactive.ts        Object States, Buttons and Forms (media options), Page Transitions
    │   ├── xml.ts                the XML Structure and Tags panels
    │   ├── library.ts            the Library panel over /api/libraries, drag onto the page
    │   ├── workspaces.ts         Window > Workspace and the title-bar switcher (/api/prefs/workspaces)
    │   ├── shortcuts.ts          Edit > Keyboard Shortcuts: sets, tool commands, Show Set (/api/prefs/shortcuts)
    │   ├── proof.ts              View > Proof Setup and Proof Colors (the tiles' proof option)
    │   ├── dictionaries.ts       Edit > Language Dictionaries (/api/dictionaries)
    │   ├── book.ts               the Book window over /api/books
    │   ├── clipboard.ts          the system clipboard around edit.copy, cut, paste and Paste without Formatting
    │   └── story.ts              the Story Editor (story.replaceRange of the changed span only; style column from story.paras)
    ├── styles/
    │   ├── tokens.css            family tokens (vendored, verbatim from formvis 1.65.0)
    │   ├── shell.css, panels.css, dialogs.css, light-mode.css, scrollbars.css, fonts.css   family sheets (vendored)
    │   └── formdesign.css        FormDesign's own rules, tokens only
    └── ui/
        ├── dom.ts, themes.ts     zero-flash helpers and the 14 profiles (vendored)
        ├── icons.ts              inline currentColor SVG set (vendored, grows with FormDesign's own)
        ├── menu.ts, commands.ts, toast.ts, dialogs.ts, dropdown.ts, panel-group.ts   family controls (vendored; panel-group adds startMin and border-aware tab fitting)
        ├── shell.ts, workspace.ts   the Shell implements the Workspace contract features install into
        ├── dock.ts               the two panel columns: order, hidden groups, heights, width, groups made from dropped tabs
        ├── tool-icons.ts         the tool rail glyphs
        ├── brand.ts              the FormDesign mark
        ├── browser-menu.ts       hides the browser's right-click menu outside text fields and the terminal (family file)
        ├── storage-migrate.ts    moves browser storage keys saved under the previous name to the `formdesign.` prefix once at start
        └── home.ts               the start screen
```

---

## Table of contents

- [index.html](#index)
- [src/app.ts](#app)
- [src/engine/client.ts](#client)
- [src/ui (vendored family files)](#vendored)
- [src/ui/brand.ts](#brand)
- [src/ui/home.ts](#home)
- [src/ui/shell.ts](#shell)
- [src/features (0.8.0 panels)](#panels080)
- [src/styles/make.css](#make-css)
- [src/features (0.9.0 windows)](#windows090)
- [src/features (0.10.0 panels)](#panels0100)
- [src/ui/dock.ts and the 0.11.0 features](#dock0110)
- [src/features/document: websites](#web0120)
- [src/features/clipboard.ts](#clip0180)
- [src/ui/command-form.ts](#cmdform0190)

---

## index.html {#index}

### index.html · theme boot
- refers-to: frontend/index.html :: inline script in head
- kind: rationale
- logged: v0.1.0 · 2026-10-07

Verbatim from formvis 1.65.0 (stylized-nodemode theme-boot.js, appearance generation 3, default profile `studio`, accent `#f97316`): the persisted profile and accent land on the root before the body paints, which is the whole mechanism behind no theme flash on reload. FormDesign shares the storage key `nodemode_ui_settings` with the family on purpose, so a theme chosen in formvis carries over. `formdesign.css` loads after the family sheets and before `scrollbars.css`, which stays last.

---

## src/app.ts {#app}

### app.ts · SHELL
- refers-to: frontend/src/app.ts :: SHELL
- kind: explainer
- logged: v0.1.0 · 2026-10-07

The shell is formvis's grid (title bar, options row, rail, stage column with document tabs, a properties column, a resizer and a dock column, status bar) mounted once. In FormDesign the options row is the Control panel, the rail holds the core's tool catalog, and the stage carries three canvases: `fd-tiles` (pixels from the core), `fd-hilite` (text highlight, blended as difference so selected type inverts) and `fd-overlay` (selection, guides, tool feedback).

---

## src/engine/client.ts {#client}

### client.ts · EngineClient
- refers-to: frontend/src/engine/client.ts :: EngineClient
- kind: explainer
- logged: v0.1.0 · 2026-10-07

One socket to `/api/ws`. Requests get increasing ids and resolve when their reply arrives; binary replies are split from their 4-byte length and JSON header. `changed` events (any source, agents included) and `hello` update `rev` and `selRev` and reach listeners. A closed socket rejects everything pending and reconnects with backoff from 250 ms to 4 s.

---

## src/ui (vendored family files) {#vendored}

### dom.ts, themes.ts, icons.ts, menu.ts, commands.ts, toast.ts, dialogs.ts, dropdown.ts, panel-group.ts · provenance
- refers-to: frontend/src/ui :: the files named
- kind: rationale
- logged: v0.1.0 · 2026-10-07

Copied verbatim from formvis 1.65.0 (Apache-2.0, the same owner; dom.ts, themes.ts and part of icons.ts are the NodeMode stylized design system, MIT). Their in-file comments are kept as they are upstream so a later family update can be diffed and taken whole; FormDesign's own files carry none. FormDesign adds icons by appending to `ICONS`, never by editing the family's glyphs. Local changes to take care of in a family update (0.11.0): `commands.ts` gains `released`, `menu.ts` refreshes each row's keys when a menu opens, `panel-group.ts` gains the `tabIds` and `minimised` getters. formvis's `dock.ts` was not taken: FormDesign's `ui/dock.ts` is its own, written for groups that features register.

---

## src/ui/brand.ts {#brand}

### brand.ts · MARK
- refers-to: frontend/src/ui/brand.ts :: MARK
- kind: explainer
- logged: v0.1.0 · 2026-10-07

The FormDesign mark in the family's construction (formvis's tile, rim and bloom, and its blue to violet to pink to amber paint gradient): an open spread, an image block and a headline bar in the paint gradient, text lines on paper. Ids are namespaced per copy so two marks on screen never share gradients. `assets/formdesign_icon.png`, the favicons and the splash are renders of this same SVG.

---

## src/ui/home.ts {#home}

### home.ts · HomeScreen
- refers-to: frontend/src/ui/home.ts :: HomeScreen
- kind: explainer
- logged: v0.1.0 · 2026-10-07

formvis's start screen recipe (the first action white as the call to action, the rest dark, shortcut key caps, a drop hint, recent documents below). FormDesign leads with Make a layout, then New document and Open. It shows with no document open, or when forced from the brand button; Esc leaves it while a document is open.

---

## src/ui/shell.ts {#shell}

### shell.ts · onKeyCommand
- refers-to: frontend/src/ui/shell.ts :: Shell.onKeyCommand
- kind: explainer
- logged: v0.8.0 · 2026-10-08

While the core wants text, a combo without Mod goes to the text so single letters type rather than switch tools. Function keys (F1 to F12, with any modifiers) are exempt because they never produce text; before 0.8.0 the Type tool swallowed F11, Shift+F11, Shift+F6 and Shift+F9. Escape is exempt so it can leave text editing.

---

## src/features (0.8.0 panels) {#panels080}

### separations.ts · SeparationsPanel
- refers-to: frontend/src/features/separations.ts :: SeparationsPanel
- kind: explainer
- logged: v0.8.0 · 2026-10-08

Modes are Off, Separations and Ink Limit. The panel only sets `viewport.opts.plate` and `viewport.opts.inkLimit` and invalidates the tile cache; formdesign-core renders the plate (0 to 3) as greys, or sums the four plates and paints red where the total passes the limit. The limit is clamped to 100 to 400. Overprint Preview is a separate tile option so it can be on in any mode; the View menu's checked state reads the same option.

### review.ts · ChangesPanel, NotesPanel, ConditionsPanel
- refers-to: frontend/src/features/review.ts
- kind: explainer
- logged: v0.8.0 · 2026-10-08

Three panels in the side column's Review group, each a keyed `patchList` over the core's lists (`changes.list`, `note.list`, `condition.list`) reloaded on document change. Track changes reads its checkbox from `editor.doc.trackChanges`, which formdesign-core adds to each entry of the document list, because `inspect` settings do not carry it. Accept and reject address a change by story and start offset.

### object-styles.ts · ObjectStylesPanel
- refers-to: frontend/src/features/object-styles.ts :: ObjectStylesPanel
- kind: explainer
- logged: v0.8.0 · 2026-10-08

The buttons act on the picked row, or on the selection's applied style when nothing is picked; the three bracketed built-in styles never enable Options, Redefine or Delete. Options sends one `objectStyles` edit with every field, where null means Not set; the core re-applies the style to every object that uses it, so the canvas changes without a separate apply.

---

## src/styles/make.css {#make-css}

### make.css · narrow layout and the sticky bar
- refers-to: frontend/src/styles/make.css :: .mk-layout, .mk-col-out, .mk-go
- kind: explainer
- logged: v0.8.0 · 2026-10-08

A sticky element cannot rise above the top of its containing block. In the narrow dock layout the output column started below the brief, so in a short Make group the Make layout bar was cut off until scrolled. The output column is `display: contents` there, making `.mk-layout` the bar's containing block; the column separator is the input column's bottom border, and `.mk-layout` carries the column gap. The container query restores the column as a flex box for the wide two-column layout.

---

## src/features (0.9.0 windows) {#windows090}

### find.ts · FindWindow
- refers-to: frontend/src/features/find.ts :: FindWindow
- kind: explainer
- logged: v0.9.0 · 2026-10-08

A floating window on `--z-companion`, not a Dialog: Dialog adds a scrim and counts as open in `anyDialogOpen`, which stops canvas keys, and Find/Change has to stay open while the person works on the page. All matching runs in the core (`findChange`); the window only builds the parameters. For the To End of Story and Selection scopes it snapshots the selection as `within` the first time a search runs and keeps it until a setting changes, because each Find Next moves the selection onto the match. Results are keyed by story, cell or note and start, patched in place; they clear on a tab change or a switch of document (by uid, since the `docs` event also fires on every edit). Find Next asks the viewport to `reveal` the match's canvas rect, which pans only when the match is off screen. Special-character menus are native selects shown through `enhanceSelect`, reset to `@` after each insert; codes with a gap (`()`, `(?<=)`, `[]`) leave the caret inside.

### find.ts · source text
- refers-to: frontend/src/features/find.ts :: visible, LINE_BREAK, MARKERS
- kind: rationale
- logged: v0.9.0 · 2026-10-08

The line separator and the private-use marker range are built with `String.fromCharCode`: written as escapes in a regex literal, an editing tool once turned them into raw characters, and a raw U+2028 ends a JavaScript regex literal.

### spelling.ts · SpellWindow
- refers-to: frontend/src/features/spelling.ts :: SpellWindow
- kind: explainer
- logged: v0.9.0 · 2026-10-08

Each step re-runs `spelling.check` without suggestions (cheap) and asks `spellSuggest` for the current word only. A cursor of story and byte offset marks where the check has got to; offsets are UTF-8 bytes, as the core counts them, hence `bytes()` after a change. The check goes round the document once from the cursor. Ignore All lasts until the window is reloaded; Add writes to the document's dictionary, so it travels with the file. Change All goes through `findChange` (whole word, case sensitive) so it is one undo step.

### viewport.ts · tiles belong to the document the core drew
- refers-to: frontend/src/editor/viewport.ts :: pump; ../native/formdesign-engine/src/view.rs :: tiles
- kind: fix
- logged: after v0.99.1 · 2026-12-26

The core draws its active document, and it changes before the window hears of it. Tiles asked for in between were kept under the old document as good, so going back to its tab showed the other one's page. The answer now names its document (`doc`), and tiles of another one are dropped and asked for again.

### viewport.ts · spelling marks and reveal
- refers-to: frontend/src/editor/viewport.ts :: fetchOverlays, drawOverlays, reveal
- kind: explainer
- logged: v0.9.0 · 2026-10-08

With `opts.spelling` on, each overlay fetch also asks the core for `spellMarks` in the visible rect, and the marks are drawn as a zigzag in `--danger` on the highlight canvas, under the frame edges, hidden in Preview. `reveal(rect)` does nothing when the rect is inside the view with a margin, fits it when it is bigger than the view, and otherwise centres it at the current zoom.

### document/preflight.ts · profiles
- refers-to: frontend/src/features/document/preflight.ts :: PreflightPanel
- kind: explainer
- logged: v0.9.0 · 2026-10-08

The panel calls the core's `preflight` with the chosen profile's checks rather than `preflight.run`. The working profile is a per-browser choice (localStorage), so two people sharing a document can check it for different destinations. Define edits a copy when the profile is built in.

## src/features (0.10.0 panels) {#panels0100}

### review.ts · LivePanel exported
- refers-to: frontend/src/features/review.ts :: LivePanel
- kind: rationale
- logged: v0.10.0 · 2026-10-08

The Review panels' base (load on show, reload on document change and selection, `run` that executes and reloads, errors as toasts) fits the Interactive and XML panels exactly, so it is exported and they extend it rather than carrying a copy each.

### interactive.ts · three panels
- refers-to: frontend/src/features/interactive.ts :: StatesPanel, InteractivePanel, TransitionsPanel, installInteractive
- kind: explainer
- logged: v0.10.0 · 2026-10-08

All three sit in one side-column group, `interactive`, which starts minimised. States reads `states.list` for the selected object and renames in place with an inline field (Enter keeps, Escape restores). The Buttons and Forms panel works on one selected object: one round of `button.list`, `form.list` and `media.get` decides its type and which rows show (`.fin-b` for buttons, `.fin-x` for fields), and changing the type clears the old button or field (`button.clear`, `form.clear`) before `button.set` or `form.set`, so an object is never both. The media block shows only when `media.get` answers for the object, so the panel has no media kinds of its own. Transitions lists only spreads with a transition, and the speed is in seconds.

### xml.ts · Tags and Structure
- refers-to: frontend/src/features/xml.ts :: TagsPanel, StructurePanel
- kind: explainer
- logged: v0.10.0 · 2026-10-08

Clicking a tag both picks it (for Delete) and applies it when something is selected: text when the selection has a range, otherwise the selected frames. Tag names are checked against XML's name rule before the core is asked. The style mapping list is built from the document's paragraph styles and patched in place; a select's options are replaced only when the tag list changes (`dataset.key`). Export builds the file in the window and downloads it, since the core already returns the text; Validate is enabled only while a DTD is loaded, and its problems are cleared when the DTD changes.

### library.ts · panel and drop
- refers-to: frontend/src/features/library.ts :: LibraryPanel
- kind: explainer
- logged: v0.10.0 · 2026-10-08

The panel is plain REST over `/api/libraries`; the chosen library is remembered per browser. A thumbnail card's key includes the thumbnail's length, so a rename patches the card and only a new picture replaces its image. Cards drag with their own MIME type, so the stage's capture-phase drop handler takes only library drags and leaves file drops to the workspace; the drop point goes through `viewport.toCanvas` and the engine places the snippet's top left there. Thumbnails sit on `--fd-paper`, because a snippet is drawn on transparency and dark type would vanish on the panel's surface.

### shell.ts · startMin
- refers-to: frontend/src/ui/shell.ts :: PanelGroup.startMin
- kind: rationale
- logged: v0.10.0 · 2026-10-08

`interactive`, `xml` and `library` join the groups that start minimised, so a first run shows the panels most layouts use and the specialist ones wait behind a tab click.

## src/ui/dock.ts and the 0.11.0 features {#dock0110}

### dock.ts · Dock
- refers-to: frontend/src/ui/dock.ts :: Dock
- kind: rationale
- logged: v0.11.0 · 2026-10-08

The columns hold `PanelGroup` sections that features register, so the dock works on group ids rather than formvis's fixed list: the starting order is read from the DOM after `mountPanels`, a saved order is merged over it (a group newer than the saved state takes its default place), and groups made by dropping a tab between groups (`g` plus a time code) are recreated empty before tab homes are restored, then dropped once empty. Sections move only when the order differs, by appending the same nodes, never rebuilt; splitters are kept in a map by the group above them and reused, so a drag keeps its pointer capture. A group is dragged by its header except its buttons and, when it has several tabs, its tabs (those move a tab instead); the click that ends a drag is swallowed. Width and heights are written during the drag and saved on release; a double-click returns either to its default. A minimised group ignores its height (CSS) and its splitter does nothing.

### shell.ts · layouts, areas, keys
- refers-to: frontend/src/ui/shell.ts :: layout, applyLayout, menuAreas, onKeyCommand, groupMenuFor, menuItems
- kind: rationale
- logged: v0.11.0 · 2026-10-08

`layout()` is everything a workspace needs: the dock's state, each group's tab and minimised flag, and which group each tab lives in. `applyLayout` creates any custom groups first, sends every tab home (the layout's home or the group its feature registered it in), removes custom groups the layout does not name, then sets tabs and minimised flags, so a built-in workspace needs to say only what differs. `menuAreas()` walks the built menus, which is how Keyboard Shortcuts knows each command's product area without a second list. A key that a command had by default but no command has now is swallowed, or the core would still act on its own copy of the shortcut. A core command whose cached state says disabled refreshes the states once and then runs: the states are fetched when a menu opens, so before 0.11.0 a shortcut after a selection change did nothing until a menu had been opened. Right-click on a group header opens Close Group and Minimise Group rather than a ••• button, which would have taken tab room in every header. Menu additions can go `top`, above the shell's own items (Window > Workspace).

### workspaces.ts · built-ins and your own
- refers-to: frontend/src/features/workspaces.ts :: BUILTIN, installWorkspaces
- kind: explainer
- logged: v0.11.0 · 2026-10-08

Built-in workspaces are written as columns, open groups, hidden groups and tabs, and turned into a layout when chosen; yours are whole layouts from `/api/prefs/workspaces`. Choosing one applies it; the arrangement you then make is kept as the live one, and Reset applies the chosen workspace again. The switcher is a select inserted into the title bar at install, before the window is revealed, and enhanced like every select; it and the Window menu's submenu are refreshed together, the select's options only when the list of names changes.

### shortcuts.ts · sets and tools
- refers-to: frontend/src/features/shortcuts.ts :: installShortcuts, ShortcutsDialog
- kind: rationale
- logged: v0.11.0 · 2026-10-08

A set is the difference from the defaults (`commands.overrides()`), so a set made today still gives new commands their default keys. The active set's keys are cached on this device and applied when the core's commands arrive, before the engine answers, then compared with the saved copy. The default set is read-only: a first change asks for a name and makes a set. Tools become commands (`tool.ID`) carrying the core's tool keys, so they are listed and rebindable; single-key commands are not matched while text is being typed, as before. New shortcuts are captured in a read-only field that takes every key but Tab (focus) and Escape (clears), and the field names the key's current owner before Assign moves it. Show Set writes the set as text by product area.

### proof.ts · Proof Setup and Proof Colors
- refers-to: frontend/src/features/proof.ts :: installProof
- kind: explainer
- logged: v0.11.0 · 2026-10-08

The setup (target, intent, paper) is remembered on this device; Proof Colors puts a copy on the viewport's options and redraws every tile, and turns itself off when no document is open. The custom dialog lists Working CMYK, every CMYK profile the core knows (`color.settings`), and the RGB and vision targets; Load Profile uploads the file and posts its path to `/api/prefs/profiles`, which keeps it. The status bar chip is empty (and takes no room) while proofing is off.

### dictionaries.ts, spelling.ts · languages
- refers-to: frontend/src/features/dictionaries.ts :: DictionariesDialog; frontend/src/features/spelling.ts :: SpellWindow.list, SpellWindow.next
- kind: explainer
- logged: v0.11.0 · 2026-10-08

Check Spelling asks the core's `spellCheck` (not the `spelling.check` command) so each word comes with its language; the window shows the language and asks `spellSuggest` with it. The dialog shows each language's state from the engine's listing: built in, installed, using another region's dictionary, or not installed; Get, Remove and the licence link follow from the same listing, and every action redraws from the listing it returns. Add Hunspell Files installs a picked pair for the language picked in the list.

## src/features/document: websites {#web0120}

### web-options.ts, export.ts · the Website format
- refers-to: frontend/src/features/document/web-options.ts :: WebOptions; frontend/src/features/document/export.ts :: ExportDialog.ext, syncName, options, run
- kind: rationale
- logged: v0.12.0 · 2026-10-08

One `WebOptions` block serves both Export and Publish Online, so the two never disagree about what a site option means. Empty fields are left out of the options (the engine reads title, description and language from the document); Edition is a three-way choice because its automatic default depends on the document. A website downloads as a .zip but goes into the Exports folder as a folder, so switching the destination renames the file field. A bad address stops the run before the engine is asked. Both dialogs give focus back to their main button after a run: the button is disabled while working, the browser moves focus to the page, and Escape then never reached the dialog.

### publish.ts · PublishDialog
- refers-to: frontend/src/features/document/publish.ts :: PublishDialog.refresh, fill, act, publish
- kind: rationale
- logged: v0.12.0 · 2026-10-08

The engine says which site belongs to the open document (`active`), because an unsaved document has no path the window could match. Rows are keyed by slug and patched in place, so a republish changes only the size and time text (checked under 4x CPU and a slow network: no rows added or removed). Unpublish needs a second click within three seconds rather than a confirm dialog, which would block the window. Links open through the engine (`/api/system/open`), which works the same in the browser and the desktop shell, and fall back to `window.open`.

## src/features/clipboard.ts {#clip0180}

### clipboard.ts · installClipboard
- refers-to: frontend/src/features/clipboard.ts :: writeSystem, readSystem, viewTarget, installClipboard
- kind: rationale
- logged: v0.18.0 · 2026-10-10

The layout core keeps the real clipboard (objects with their stories and pictures, formatted text); the window only mirrors its plain text onto the system clipboard after Copy and Cut, and hands the system clipboard's text to Paste so text copied in another app pastes in. Reading the system clipboard can prompt or hang in some browsers, so the read gives up after 600 ms and the paste goes ahead with FormDesign's own clipboard. With no text cursor, Paste sends the spread of the page in view and the view's centre in that spread's coordinates (the inverse of the slot transform from the layout), so pasted objects land where the person is looking. Mod+V reaches the command layer before the browser's paste event, which is why the old paste listener in shell.ts no longer sees canvas pastes.

## src/ui/command-form.ts {#cmdform0190}

### command-form.ts · dialogs from command signatures
- refers-to: frontend/src/ui/command-form.ts :: parseSig, kindOf, needsForm, openCommandForm, DYNAMIC
- kind: rationale
- logged: v0.19.0 · 2026-10-10

Every engine command carries a signature string (`{name?: a|b, n: pt, ...}`), so one form covers all of them instead of a dialog per command. `parseSig` splits the top level by commas and alternatives by `|` (a field after `|` starts a new alternative group, a bare word continues a choice list), and `kindOf` picks the control: a choice list, a JSON box for a value described as a list or object, then check boxes and numbers by name or unit word, file pickers for paths, and two special fields (TOC entries with style and level, OpenType feature check boxes). Choices that depend on the document (styles, swatches, anchors, variables, fonts, inks, lists, printers, profiles, hyperlinks, bookmarks, data fields) load from query commands through `DYNAMIC`, keyed `command.field`. A collapsed Parameters as JSON box is merged over the fields, so anything the form does not model can still be sent. A result carrying base64 is downloaded and a result message shows as a toast.

### shell.ts · menu shape
- refers-to: frontend/src/ui/shell.ts :: menuShape, prefixCache
- kind: rationale
- logged: v0.19.0 · 2026-10-10

Engine menu paths end with the item's own text (`["Object", "Pathfinder"]`), so the last element is the leaf label, unless that whole path is a prefix of another command's path, in which case it is a submenu and the command's own label is the leaf inside it. Without this, single commands showed as one-item submenus. Open menus refresh their enabled states when the core answers, because enablement depends on the selection the core reports.

### text-options.ts · Paragraph and Character Options
- refers-to: frontend/src/features/text-options.ts :: installTextOptions
- kind: rationale
- logged: v0.19.0 · 2026-10-10

The two dialogs are built from `type.attrsCatalog` (each model attribute's name, level, kind, description and the current value at the cursor) and send only the changed values through `type.attrs`, so the panels and the dialogs never disagree and a new attribute in the model appears here without window code. Attributes are grouped in collapsible sections, and list- or object-valued ones (tabs, nested and GREP styles, rules, shading) are JSON boxes.

## src/ui/dock.ts: the left column and the minirail {#cols0200}

### dock.ts · three columns, collapse and the minirail
- refers-to: frontend/src/ui/dock.ts :: DockState, merge, apply, setCollapsed, renderStrips, stripButton, placeCollapse
- kind: rationale
- logged: v0.20.0 · 2026-10-12

The family's interface standard (FormWeb 0.3.4, formvis 1.66.1) puts one minirail on the left and makes every panel column collapsible. The dock now has three columns, `left` (between the tool rail and the canvas), `side` and `dock`, and `collapsed` lists the folded ones. The left column folds into the tool rail's lower part (`.fd-minirail`), so the window keeps one rail; the right columns fold into the strips formvis uses (`.cv-props-strip`, `.cv-dock-strip`). A strip or minirail icon moves the group's own section into one flyout in `#overlay-root` and leaves a comment where it was, and closing puts it back, so nothing is rebuilt and a panel's scroll, inputs and selection survive. The left column's width is one variable (`--fd-left-w`, 252 px open, 0 folded or empty) and the right strips set `--cv-props-w` and `--cv-layers-w` to 46 px through classes on the app, so a collapse writes one grid track and moves no node. A saved dock state from before 0.20.0 has no `left` list; `merge` then moves the groups whose panels register `column: 'left'` (Pages and Make by default) out of the right columns once, and keeps the person's arrangement after that, including panels they dragged into or out of the left column. Workspaces carry `left` and `collapsed`; built-ins put Pages and Make on the left unless they hide them.

### columns.css · the grid with a left column
- refers-to: frontend/src/styles/columns.css
- kind: rationale
- logged: v0.20.0 · 2026-10-12

Loaded after formdesign.css and before light-mode.css and scrollbars.css. It redefines `.cv-main`'s tracks for six columns, keeps the options bar across rail, left column and canvas, and repeats the Hide Panels rule for six tracks; the five-track rules in shell.css stay for formvis parity and are overridden here.

### viewport.ts · resize draws in the same frame
- refers-to: frontend/src/editor/viewport.ts :: resize
- kind: rationale
- logged: v0.20.1 · 2026-10-12

Setting a canvas's width clears it, and a ResizeObserver callback runs after the frame's animation callbacks, so a redraw queued from it lands a frame late and the cleared canvas paints once. resize() therefore draws tiles and overlays synchronously from the tiles it already holds, then queues the normal pass. With a document open it shifts the view by half the size change in each direction so the point at the stage's centre stays put when a column folds or the window resizes.

### dock.ts · the left column's resizer
- refers-to: frontend/src/ui/dock.ts :: wireLeftResizer, merge (leftWidth)
- kind: rationale
- logged: v0.20.1 · 2026-10-12

The handle lives inside the left column (absolute, right edge) rather than as a grid track, so the grid keeps six tracks and folding still writes one variable. `leftWidth` is optional in DockState so layouts saved by 0.20.0 and the built-in workspaces stay valid; null means the 252 px default.

## src/features/terminal.ts {#terminal0210}

### terminal.ts · the Terminal panel
- refers-to: frontend/src/features/terminal.ts :: load, theme, installTerminal; frontend/src/styles/dock.css (terminal.css until 0.78.0)
- kind: rationale
- logged: v0.21.0 · 2026-10-12 · superseded in part at v0.78.0: the terminal moved from a panel group into the bottom dock, see the 0.78.0 entry

The owner chose a dockable panel over a drawer, so the terminal is an ordinary panel group (`terminal`, home column `left`, minimised at start) and gets folding, flyouts, workspaces and drag for free. xterm is imported on first show only, so the window's first paint does not pay for it. One `.ft-screen` per session stays mounted; a tab switch flips `hidden`, and the flyout moves the panel's own node, so a running CLI never loses its screen. Resize goes through one rAF-coalesced fit, and xterm's onResize sends the new size to the PTY. Colours come from the theme tokens at creation and on `nm:ui-settings-changed`, assigned to `term.options.theme`, which xterm applies without a remount. xterm 6 draws its own scrollbar elements inside `.xterm-scrollable-element`, which the global `::-webkit-scrollbar` rule cannot reach, so terminal.css hides them by class and the slider colours are transparent as well. Exit is detected from the engine's `[process exited with code N]` line, which strikes the tab through.

## src/features/connect.ts {#connect0220}

### connect.ts · the Agent Connect panel
- refers-to: frontend/src/features/connect.ts :: ConnectPanel, installConnect; frontend/src/engine/client.ts :: receive; frontend/src/ui/shell.ts :: publishActions, agentView
- kind: rationale
- logged: v0.22.0 · 2026-10-12

The engine announces agent activity as `{type: "agents", what}` events on the window's socket rather than sending the lists, so the panel refetches one snapshot (`/api/agents`, coalesced while a fetch is running) and patches its four keyed lists; nothing in the panel is rebuilt, and a select the person is using is not overwritten. An approval request opens the panel and raises a toast, because the agent is blocked until the person answers. Follow the agent listens to `changed` events from source `mcp` and reveals the union of their damage rectangles, skipping structural changes (no damage, or a damage box larger than the pasteboard). `view` events from the `show` tool go to the shell, which reuses showPanel, setTool, showPage and the zoom commands, so an agent can move the person's view only in ways a person could. The shell posts its own commands (ids, labels, keys, menu) to `/api/actions/window` once, after the menus exist, so the engine's catalogue includes window-only actions.

## src/features: row editors, colour tools, autocorrect (0.23.0) {#parity0230}

### attr-editors.ts · no JSON in dialogs
- refers-to: frontend/src/features/attr-editors.ts :: structuredEditor, listEditor, objectEditor, triple, gradientStops; frontend/src/features/text-options.ts :: open
- kind: rationale
- logged: v0.23.0 · 2026-10-12

The parity trace kept GREP styles, nested styles, rules, shading and gradients partial because they were typed as JSON. Each list or object attribute the catalogue reports now has an editor whose reader returns exactly the JSON shape the model parses (`grep: [{style, pattern}]`, `nested: [{style, through, count, inclusive}]`, `tabs: [{position, align, leader, alignOn}]`, rules `{on, weight, color, tint, width, offset, left, right}`, shading `{on, color, tint, top, bottom, left, right}`, spacing triples), so Paragraph Options still sends only changed values and the engine is unchanged. Percent fields scale on read and write (tints are 0 to 1 in the model). The nested delimiter list is the one the composer matches (`para.rs nested_ranges`), so nothing offered is ignored at composition; nested line styles are not offered because the composer has none yet. A structured field is a div, not a label, so clicking inside it does not activate its first control.

### colour-tools.ts and autocorrect.ts
- refers-to: frontend/src/features/colour-tools.ts :: gradientDialog, colourTheme; frontend/src/features/autocorrect.ts :: installAutocorrect
- kind: rationale
- logged: v0.23.0 · 2026-10-12

New Gradient Swatch is overridden with a stop list. Colour Theme from Image uploads the picture, asks the engine service for its palette (the same median-cut palette intake uses) and adds the ticked colours plus their colour group through `script.run`, one undo step. Autocorrect's list is the person's, kept in the browser and pushed to the engine on each `hello`, because the engine's settings are per session; the core's `edit.autocorrect` menu entry opens the dialog and a separate Enable Autocorrect entry toggles it.

## src/features: pdf-comments, review-share, word-import (parity pass 4c) {#review0250}

### pdf-comments.ts and review-share.ts
- refers-to: frontend/src/features/pdf-comments.ts :: PdfCommentsDialog; frontend/src/features/review-share.ts :: ShareDialog, ReviewPanel
- kind: rationale
- logged: v0.25.0 · 2026-10-12

Each dialog is built once and its lists are patched by key (imported notes by story and id, comments by id, replies by position), so a second import or a poll never rebuilds a row, and a reply being typed survives the three second refresh. The Review panel polls `/api/review` only while it is visible; a reviewer's comment also changes the document, so the Notes panel updates through its normal change event. The panel shows who and where; Go to selects the comment's Note through `note.list` (byte offsets, as `text.select` takes).

### word-import.ts
- refers-to: frontend/src/features/word-import.ts :: WordImportDialog, syncOptions; frontend/src/ui/shell.ts :: onPlaceFile
- kind: rationale
- logged: v0.25.0 · 2026-10-12

File > Place with one .docx offers it to `onPlaceFile` handlers before the plain Place; cancelling the dialog counts as handled. The two style tables are keyed rows whose select options are patched, not rebuilt; a Word style with the same name as a document style defaults to that style, otherwise to Use Word style, and a remembered pick wins. After a Place into the cursor the window asks the engine to finish the pending character styles and footnotes on each change for up to 30 minutes.

## src/features/properties: variable font axes (0.26.0) {#axes0260}

### axes.ts
- refers-to: frontend/src/features/properties/axes.ts :: VariationAxes; frontend/src/features/properties/textpanels.ts :: CharacterPanel
- kind: rationale
- logged: v0.26.0 · 2026-10-12

The Character panel's axis sliders are built once per set of axes (a signature of tag, minimum and maximum), not per selection: moving between two fonts with the same axes only rewrites the slider values and readouts, and a font without axes hides the block. `type.fontAxes` answers are cached per family and style, and a slow answer for an earlier selection is dropped. A slider's readout follows the pointer; the change is sent on release or a key step as `fontVariations` (only axes that differ from the named style's coordinates, plus any already set), and Reset sends null.

### features/claude.ts, ui/markdown.ts · the Claude Code panel
- refers-to: frontend/src/features/claude.ts :: ClaudePanel; frontend/src/ui/markdown.ts :: MarkdownStream; frontend/src/features/terminal.ts :: claudeTerminal
- kind: rationale
- logged: v0.26.0 · 2026-10-16

The panel shares the Terminal's group in the left column (Claude Code first), as formlit's dock puts its Chat tab beside the terminals; the group no longer starts minimised. It never rebuilds its log: a user line and a reply container are appended per turn, streamed text goes through MarkdownStream (finished blocks are rendered once and inserted; only the unfinished tail paragraph's text changes), tool chips are appended and only their class changes on completion, and images keep fixed 160 by 120 boxes. Clearing the log happens only on New chat and adopt, which are a deliberate reset. Events arrive on the engine socket (`claude` type) rather than a per-request stream, so a reload, a second window or a turn started from another window all show the same conversation. The open document, the page in view and the selected item ids are appended to the prompt in parentheses, with a short note under the message. Shift+Mod+J opens a connected Claude Code terminal, Alt+Mod+J the panel; neither was bound in the engine or the window.

### ui/i18n.ts, ui/i18n/ · 26 interface languages
- refers-to: frontend/src/ui/i18n.ts :: t, tf, setLanguage, startLanguage, startPageTranslator; frontend/src/ui/i18n/langs.ts; frontend/src/ui/i18n/tables/*.json; frontend/src/ui/i18n/keys.json; setup/i18n_keys.py
- kind: rationale
- logged: v0.26.0 · 2026-10-16

The API and the page translator are formvis 1.72.8's (same owner): English is the source text and the key, `t()` sets a trailing "...", "…" or ":" aside, a regional variant (es-MX, fr-CA) falls back to its parent and then to English, and a MutationObserver translates text nodes and title, aria-label and placeholder attributes by exact match before the browser paints, keeping each node's English so switching back restores it. Text the person owns is skipped: inputs, editable text, the canvas, the terminal, Claude's and the Assistant's messages, code, and anything under `data-no-i18n`. The language is stored in localStorage `formdesign.language`; main.ts loads that table before the window is built, so there is no English first paint. Tables are one JSON file per language, keyed by English, loaded lazily through `import.meta.glob`. `setup/i18n_keys.py keys` collects the strings from the window's templates, attributes, label and title properties, toasts, options and the engine's command labels, menu paths and help; it rejects code-shaped matches. At 0.26.0 the 1,405 strings of 40 characters or fewer are translated in every language (menus, commands, panel and dialog labels, buttons); the 114 longer help sentences show in English until the next pass, which `./formdesign i18n check` lists. "Type" is the typography menu in every table, not "kind". Menu names built in the shell from its own list (File, Edit, Help and the rest) are translated when they are keys; Help was not collected yet. At 0.27.0 the extractor reads the shell's MENUS list and every one of the 1,526 strings is translated in all 23 full languages.

### ui/commands.ts, ui/shell.ts · the window's half of the command catalogue
- refers-to: frontend/src/ui/commands.ts :: Command, CommandParam, Commands.call, onChange, blocked, why; frontend/src/ui/shell.ts :: publishActions, sendCatalogue, runForAgent
- kind: rationale
- logged: v0.27.0 · 2026-10-16

The registry has formvis's fields and methods (group, description, when, params, mutates, risky; run with parameters, call that awaits, onChange, a blocked reason). The shell re-sends the catalogue 400 ms after any registration change (plugins, workspaces and shortcut sets add commands after start) and again when the engine connection reopens; the older `/actions/window` post is kept for `./formdesign actions`. Commands an agent runs arrive on the engine socket and go through `call`, so a disabled command answers with its reason instead of running.

### editor/viewport.ts · corner handles
- refers-to: frontend/src/editor/viewport.ts :: drawSelection (corners)
- kind: rationale
- logged: v0.27.0 · 2026-10-16

The engine's overlay lists a handle per corner anchor of each item under Direct Selection (`corners`: handle point, vertex, radius, picked). The window draws a ringed dot there, pushed out to at least 14 screen pixels from the vertex so it never sits on the anchor square at low zoom; the engine hit-tests the same pushed-out point, so what is drawn is what is grabbed. Canvas-drawn, no DOM.

### features/actions.ts · the Actions panel
- refers-to: frontend/src/features/actions.ts :: ActionsPanel; frontend/src/editor/editor.ts :: onExec; frontend/src/ui/shell.ts :: runCore; backend/app/routers/actionsets.py
- kind: rationale
- logged: v0.27.0 · 2026-10-16

A most-requested missing feature after table and footnote fixes (UserVoice "Actions Panel", 432 votes). Recording hooks the two places the window runs engine commands (`editor.exec` and the shell's `runCore`, which menus, the palette and the parameter dialogs use) and keeps undoable commands with their parameters, skipping selection, undo and redo, view and file-writing commands. Saved actions live in the engine's data folder (`actions.json`, `/api/actionsets`), so every window and agent sees the same list. Playing sends the steps as one batch, so an action is one undo step and fails as a whole. The list is patched in place by key. Window commands `actions.record`, `actions.stop` and `actions.play {name}` put it in the catalogue for agents. Recorded steps keep the object ids they acted on; an action whose steps name no ids acts on the selection when played.

### features/drawmode.ts · drawing mode and isolation chip
- refers-to: frontend/src/features/drawmode.ts :: installDrawMode; frontend/src/editor/editor.ts :: doSync (drawMode, isolated, 'mode'); frontend/src/editor/viewport.ts :: drawOverlays (isolated veil)
- kind: rationale
- logged: v0.54.0 · 2026-10-17

The drawing mode (Draw Behind, Draw Inside) and the isolated group live in the engine's tool state and reach the window with the `state` the editor already polls; switching either bumps the engine's selection revision, so no new event is needed. The chip is created once at install and sits directly after the flexible hint, so when its text appears only the hint gives up room and nothing else in the status bar moves (placed before the version label it pushed the renderer chip 92 px, caught by the throttled check); it is hidden while empty. Clicking it leaves isolation, or returns drawing to normal. The isolation veil is painted on the highlight canvas from the overlay's `isolated` rectangle (the group's bounds), so entering and leaving costs no DOM work and selection handles stay above it.

### features/artboards.ts · artboard outlines and PNG export
- refers-to: frontend/src/features/artboards.ts :: installArtboards, exportArtboards; frontend/src/editor/viewport.ts :: drawOverlays (artboards); backend/app/routers/core_api.py :: artboard_png
- kind: rationale
- logged: v0.59.0 · 2026-10-17

Artboards are document data in the core (`artboard.*` commands); the window only draws what the overlay lists and asks the engine for pixels. Outlines and names are stroked on the highlight canvas with the guides (hidden in preview), so adding or moving an artboard costs no DOM work. Export asks `artboard.list`, then fetches `GET /api/core/artboard.png` per artboard at 2x and clicks a detached download anchor; nothing is inserted into the page, so the throttled check saw no layout change. It answers for the active document, so a window with several Untitled documents open exports the one in front (a probe that ran against a fresh document without artboards got the toast and no downloads, which first looked like a lost click).

PDF export (v0.60.0) goes through the socket rather than a REST route: `artboard.exportPdf` without a path answers with base64, which the window decodes into a Blob and downloads as `<title> artboards.pdf`. One engine call builds every page, so the throttled check made a single round trip instead of one fetch per artboard.

### features/appearance.ts · the Appearance panel
- refers-to: frontend/src/features/appearance.ts :: AppearancePanel, rowsOf, effectName; frontend/src/ui/dom.ts :: patchList; native/formdesign-engine/src/cmd/layout.rs :: item_json (appearance, effects)
- kind: rationale
- logged: v0.69.0 · 2026-10-17

The panel reads the cached `editor.inspect()` (the document's items now carry `appearance` with swatch names and `effects` when an object has them) instead of a new per-item call, and works from a signature of the selected object's rows: when the stack has not changed, a selection or document event costs one string compare and no DOM work. Rows are keyed (`a<i>` extra paints, `stroke`, `fill`, `e<i>` effects) and patched in place; the eye icon is swapped only when its state flips. Hiding and showing go through `{index, on}` on `object.appearance` and `object.effect`, which keep the entry's settings, so the panel never rebuilds an entry from what it displays. Effect names come from a function of literal `t()` calls because the key extractor only sees literals; a lookup table of strings passed to `t()` left them untranslated. The panel has no Window command of its own: the shell lists every registered panel in the Window menu, and a second command made a duplicate entry. Writing it found a flaw in the shared `patchList`: stale rows were removed after ordering, so a removed first row left the cursor on it and every later row was moved in front; stale rows now go first.

### features/image-edit.ts · the Edit Image dialog
- refers-to: frontend/src/features/image-edit.ts :: EditImage, tone, adjust, installImageEdit; frontend/src/styles/image-edit.css; backend/app/routers/core_api.py :: asset_bytes
- kind: rationale
- logged: v0.70.0 · 2026-10-17

The signature-built dialog took crop and levels as text arrays, which made the command usable but not a parity answer, so `image.edit` is overridden with a dialog of its own. It fetches the asset's bytes once from `GET /api/core/asset`, downsamples them to 480 px on the long side, and keeps that ImageData; `tone` and `adjust` are a line-for-line port of pixedit's tone curve, so what the preview shows is what the engine writes. Slider input schedules one `requestAnimationFrame` that re-tones the small copy and repaints two fixed-size canvases (the picture with the crop shaded, and the result turned and flipped); readouts change text only. Under 4x CPU, 1.6 Mbps and 150 ms a crop drag, a turn and three slider moves made 0 structural DOM mutations. The crop is drawn on the unturned picture because the engine crops before it turns. A flip after a quarter turn is the other axis's flip before it, which is why the result canvas swaps the flips when turned. OK sends only the fields that differ from no change, and closes only when the command succeeds (`editor.exec` toasts the refusal).

### features/image-retouch.ts · the Retouch Image dialog
- refers-to: frontend/src/features/image-retouch.ts :: Retouch, installImageRetouch; frontend/src/styles/image-retouch.css
- kind: rationale
- logged: v0.71.0 · 2026-10-17

Two stacked fixed-size canvases: the picture (the engine's `image.retouchPreview` of every stroke so far, fetched quietly after each stroke, a later ticket winning over an earlier answer) and an overlay for the brush ring, the source crosshair and the stroke being painted, redrawn in one animation frame per pointer move. Alt-click sets the source; the first stroke after it fixes the offset, and later strokes keep it (aligned, the default), so the crosshair follows the brush. Painting on the source itself is refused in the note rather than sent, because the engine refuses a zero offset. The window check found `q(b, 'span')` picking the icon's own `<span class="icon">` and writing the label over the SVG, which clipped the tool buttons; the label span has its own class now. It also found attribute writes on every tool pick and every stroke (`aria-pressed`, the warn class); both are now written only when they change, so painting under throttling changed no DOM beyond Undo and Clear enabling once.

### features/pages-import.ts · Insert Pages from Document
- refers-to: frontend/src/features/pages-import.ts :: PagesImport, installPagesImport
- kind: rationale
- logged: v0.75.0 · 2026-10-17

A dedicated dialog over `layout.pages.import`, because the signature dialog would have asked for `from` as a bare number or path. The source list (the other open documents with their page counts, then "A file on disk...") and the position list (At the start, After page n) are rebuilt with `replaceChildren` when the dialog opens and never while it is open; choosing the file source only toggles the path row's `hidden` and the Move box's `disabled` through the guarded setters. Move is off for a file because files are never written. Under 4x CPU, 1.6 Mbps and 150 ms, filling the dialog made no DOM mutation and OK inserted the pages with the story threaded across them.

### features/image-adjust.ts · the Adjustments dialog
- refers-to: frontend/src/features/image-adjust.ts :: Adjustments, curveAt, installImageAdjust; frontend/src/styles/image-adjust.css
- kind: rationale
- logged: v0.76.0 · 2026-10-17

The preview is the engine's (`image.adjustPreview`), so it cannot drift from what the page and the PDF show. Moving a slider bumps a counter; one request is in flight at a time and, when it returns, another goes only if the counter moved, so a fast drag under 150 ms latency sends a handful of requests rather than one per input event and always ends on the latest settings. Every request carries the whole stack, which the engine lays over the stored settings, so the dialog never depends on what was stored. The curve editor is a canvas: click adds a point, drag moves it (the end points move only up and down, so the curve always spans 0 to 255), double-click removes it; it is drawn with `curveAt`, a port of the engine's monotone cubic. Slider labels are produced by arrow functions around literal `t()` calls, because the key extractor only sees literals and two of them (Hue, Lightness) were new. Under throttling the sliders, the Black and White box and a curve drag made no structural DOM change; OK, reopen (settings restored, Remove enabled) and Remove all reached the page.

### features/terminal.ts and features/claude.ts · the bottom dock for Terminal, Claude Code and Chat
- refers-to: frontend/src/features/terminal.ts :: TerminalDock, installTerminal, registerChat, openChat, documentContext; frontend/src/features/claude.ts :: ClaudePanel, AdoptDialog, installClaude; frontend/src/styles/dock.css; frontend/src/app.ts :: SHELL
- kind: rationale
- logged: v0.78.0 · 2026-10-19

The Terminal and Claude Code panels left the left panel group for one resizable dock under the canvas, inside the stage column, because a person working with Claude needs the page and the conversation in view together and a panel group hid one of them. The dock is static markup in `SHELL` (hidden at start) and `TerminalDock` only wires it, so opening it creates no nodes and the canvas keeps its top edge; only its height changes, which the viewport already follows. The height is kept in localStorage (`formdesign.dock.height`, every access in try/catch) and written when a drag ends. Ownership: `terminal.ts` owns the dock, the shell and Claude Code tabs (xterm, loaded on first use, its token-authenticated socket and the theme tokens) and the four commands; `claude.ts` owns the chat view (`ClaudePanel`), which the dock hosts as its Chat tab through `registerChat`, so neither file imports the other's internals and the chat's events and replay are unchanged. The Ask line belongs to the dock and sends to the chat on the Chat tab and otherwise opens or reuses the Claude Code tab (`reuse: true`, the prompt typed into the live session), always with the open document, page and selected item ids from `documentContext`. A hand-off from the chat starts a new Claude Code tab with `resume` and no reuse. Keys typed in the dock stop at the dock, because the editor's key router ignores text fields anyway and a terminal must receive every key; the one exception is Mod+J, handled by the dock itself so it hides the dock from inside xterm. Mod+J was Go to Page (`pages.goTo` takes it only through `free()`); the toggle is registered after Pages and wins, and Go to Page is left without a key rather than shown with a key it no longer answers to. The old terminal stylesheet is gone with the panel; `connect: agent` is the one icon change in the panel dock.

### home.ts, workspaces.ts, dock.ts · everyday first run
- refers-to: frontend/src/ui/home.ts :: TILES, HomeScreen; frontend/src/features/workspaces.ts :: BUILTIN, installWorkspaces; frontend/src/ui/dock.ts :: apply (is-dock-empty); frontend/src/styles/columns.css; frontend/src/styles/formdesign.css (title bar under 1180 and 1020 px); frontend/src/features/make/gallery.ts :: open
- kind: rationale
- logged: v0.78.0 · 2026-10-19

A first launch used to show the panels where each feature registered them, three crowded columns with cut-off tabs, because a workspace was only applied when chosen. Now, when localStorage has neither a chosen workspace nor a dock layout, Essentials is applied in a microtask after the panels mount, before the first paint, so nothing moves on screen. Essentials keeps Pages and Make on the left and Properties over Swatches on the side, and hides the rest (Window brings any back). A column a workspace leaves empty folds to zero width (`is-dock-empty`, not while a group is being dragged). Working with Claude runs `ui.claude` after its layout through the spec's `then`, built-in workspaces only. The Home screen's Start with tiles open the template gallery on a category (`ui.templates` with `{category}`; without one the gallery keeps its last filter), the Recent section stays mounted with a quiet line when empty so the first document does not shift the screen, and the title bar drops the zoom controls under 1180 px and undo and redo under 1020 px instead of overlapping the menu names.

### brand.ts, splash.html, src-tauri/icons · the app icon redrawn as a tilted magazine spread
- refers-to: frontend/src/ui/brand.ts :: MARK; frontend/public/favicon.svg; frontend/public/splash.html; src-tauri/icons/*; assets/formdesign_icon.png, formdesign_icon_macos.png, formdesign_folder_icon.png; assets/icon_src/
- kind: rationale
- logged: v0.79.0 · 2026-10-20

The flat spread kept its idea but now matches the redrawn family (FormDeck's fanned deck, formpdf's signed page, FormSurface's painted cube): the same tile, bloom, rim and drop shadow, the pages curving into the spine over a dark cover edge with a shadowed gutter, tilted five degrees, and one gradient hero image running across both pages under a headline bar, the spread layout a page-layout app is for. The macOS .icns uses the 824 px tile inside a 1024 canvas with a 100 px margin; .ico, the PNGs and the Square*Logo set stay full bleed as before. Sizes 64 px and below drop the body text for two heavy lines and a larger hero so the spread still reads at 16 px. MARK, favicon.svg and the splash share one filter-free drawing with a rounded-rect tile, keeping the {p} id prefix. assets/icon_src/ regenerates every file (python3 gen.py, node render.mjs, python3 build.py; python3 compact.py PREFIX prints the inline mark); the tile shadow is its own layer under an unfiltered tile, because a filter on the tile made Chromium band the gradient. compact.py strips the root's width and height once only: stripping every occurrence also took the size off the bloom rect, so the inline marks drew no bloom while the PNGs had one.

### ui/storage-migrate.ts, main.ts · the formdesign rename
- refers-to: frontend/src/ui/storage-migrate.ts :: migrateStorage; frontend/src/main.ts
- kind: rationale
- logged: v0.80.0 · 2026-10-20

Browser storage keys, DOM events, the library drag type, console prefixes, the plugin global and the stylesheet (`styles/formdesign.css`) all use `formdesign` now. A person's saved panel layout, units, workspace, shortcuts and the rest sit under keys with the short prefix, so `migrateStorage` runs first in main.ts, before the language and the features read anything: each such key is copied to its `formdesign.` name unless that is already set, then removed. On the desktop the storage itself lives in the webview's folder for the app identifier, which the shell moves to the new identifier before any window opens (root HASHOUT_LOG); this module then renames the keys inside it. The theme boot script in index.html reads the family key `nodemode_ui_settings`, which the rename does not touch.

### splash.html, dom.ts revealApp, src-tauri reveal.rs and traffic_lights.rs · the formvis splash and concealed reveal
- refers-to: frontend/public/splash.html; frontend/src/ui/dom.ts :: revealApp; frontend/src/app.ts :: startApp; frontend/index.html (has-overlay-titlebar, preload); frontend/src/styles/formdesign.css; src-tauri/src/reveal.rs; src-tauri/src/traffic_lights.rs; src-tauri/src/main.rs; src-tauri/tauri.conf.json
- kind: rationale
- logged: v0.81.0 · 2026-10-22

The desktop app now opens as formvis does: a 360 by 200 transparent splash card (rounded natively to 16 px on macOS, because the web view paints a square behind a CSS radius alone) with the app icon, Starting FormDesign and a bar that fills over 2.6 s; the main window is built concealed (hidden elsewhere, on screen at alpha 0 and ignoring the mouse on macOS, because a hidden web view stops animation frames) and is shown at max(2.6 s from launch, the page's app_ready), with a 20 s fallback. The splash no longer closes when the window is built; only an engine or build failure closes it early. revealApp keeps its two frames to body.app-ready and adds one more frame before invoking app_ready in the desktop shell; startApp waits for the font faces or 2.5 s before calling it, once. The page is a remote 127.0.0.1 origin, so app_ready and set_window_title have allow permissions of their own. On macOS the window uses an overlay title bar and traffic_lights.rs centres the lights in a 38 px row; index.html adds has-overlay-titlebar before first paint (macOS inside the desktop app only), which makes the title bar 38 px with 78 px reserved on the left, and the title bar is a drag region (start-dragging and toggle-maximize are allowed in the capability). The main window keeps its transparent flag for the native canvas and gets the near-black background colour as well; if the native renderer shows black where its hole should be, the colour is the cause. The splash hook is formdesignSplashDone, named in splash.html and reveal.rs. The in-page brand mark is the owner's icon file (/formdesign-logo.png, preloaded, width and height reserved) rather than a redrawn vector.

### splash.html · the logo no longer moves when the rest of the card arrives
- refers-to: frontend/public/splash.html; frontend/tests/window/test_window.py
- kind: fix
- logged: v0.85.0 · 2026-10-26

FB-134. The body centred the logo, the line and the bar together, so a paint that landed after the logo but before the rest centred the logo alone and it jumped about 31 px when the rest arrived (layout shift 1.05e-4, 1 load in 15 under throttling). The stack now starts at a fixed top padding (50vh minus 64 px, half the 128 px stack) and the line has a fixed 16 px height, so the logo's place does not depend on later siblings. Reproduced on demand with a server that sends the page up to the line, waits 1 s and sends the rest: shift 1.05e-4 before, 0 after.

### ui/native-menu.ts, shell.ts buildMenus, src-tauri text_edit.rs · the macOS menu bar
- refers-to: frontend/src/ui/native-menu.ts :: NativeMenus, wantsNativeMenus, menusInWindow; frontend/src/ui/shell.ts :: buildMenus, uiCommands (ui.menusInWindow); frontend/src/styles/formdesign.css (has-native-menus); src-tauri/src/text_edit.rs; src-tauri/build.rs; src-tauri/capabilities/default.json
- kind: rationale
- logged: v0.82.0 · 2026-10-22

In the desktop app on macOS the in-window menus are also the system menu bar, built from the same `MenuDef` list and command registry as `MenuBar`, so labels, order, submenus and keys cannot differ; the list is read when each build starts, so it follows the core's command list, which arrives after the shell is built (`editor.on('commands')` rebuilds, overlapping builds fold into one). The `@tauri-apps/api/menu` import is dynamic so the web build never loads it. The app submenu is hand built (About, Preferences on `ui.prefs` with Mod+comma, Hide, Quit). The in-window bar hides only after a build succeeded (`has-native-menus`), so a failed build leaves the menus where they were; with it hidden the zoom group is pinned to its own grid column or it would slide into the bar's flexible column. Enabled, ticked and label states refresh 150 ms after a change; the core's enabled flags (which only `refreshEnabled` fetches) are re-read only for document, selection, tool and layout changes, not for every pointer and key event, to avoid a request per click. The six Edit commands (`ui.undo`, `ui.redo`, `edit.cut`, `edit.copy`, `edit.paste`, `edit.selectAll`) would take Cmd+Z, X, C, V and A from a focused text field, so while one has focus the item calls the shell's `text_edit`, which sends the standard AppKit action to the first responder; `text_edit` is allowed in build.rs and the capability as `app_ready` is, because the page is a remote origin. objc2 0.6 was already a macOS dependency and `text_edit.rs` uses only its runtime, so no feature was added. View > Menus in Window (`formdesign.menusInWindow`) applies at the next start. The comma, period and slash convert to accelerators so Preferences shows Cmd+comma; a combination the menu library rejects is rebuilt without its key.

### ui/caption-buttons.ts, shell.ts · View > Custom Title Bar on Windows and Linux
- refers-to: frontend/src/ui/caption-buttons.ts :: CaptionButtons, wantsCustomTitleBar; frontend/src/ui/shell.ts :: ui.customTitleBar; frontend/src/ui/icons.ts (capMin, capMax, capRestore); frontend/src/styles/formdesign.css (cv-caption); src-tauri/capabilities/default.json
- kind: rationale
- logged: v0.82.0 · 2026-10-22

Off by default (`formdesign.customTitleBar`); turning it on takes the system frame off with `setDecorations(false)` and shows Minimize, Maximize or Restore and Close at the right end of the title bar, built once and shown or hidden, with the Maximize icon swapped only when the window's state changes. Close goes through the window's close request. Unlike formvis, no pointer or double-click handlers are added: the title bar already carries `data-tauri-drag-region` from the overlay title bar work, and Tauri's own handler for it starts the drag and toggles maximize on a double click, so a second handler of ours would toggle twice and cancel itself. The group's own empty space (`.cv-menubar`, `.cv-zoom`) gets the attribute too, since Tauri acts only on the element that carries it and the buttons inside stay clickable. The glyphs are filled paths in the table's Material style rather than formvis's strokes. The page is a remote origin, so the window permissions (minimize, maximize, unmaximize, is-maximized, close, set-decorations) are listed in the capability beside start-dragging and toggle-maximize.

### ui/themes.ts, index.html · the family's 28 themes
- refers-to: frontend/src/ui/themes.ts :: THEMES; frontend/index.html :: theme-boot PROFILES, LIGHT
- kind: rationale
- logged: v0.82.0 · 2026-10-22

The theme choice is shared across the Form family (`nodemode_ui_settings`) and formvis offers 28 themes; FormDesign had 15, so a theme picked in formvis such as Pro Dark or Soft Light fell back to Studio. The 13 missing profiles are added with formvis's values to both tables, which must stay equal. Checked in headless Chromium with the store set to pro-dark, soft-light and nineties: the right `--bg-primary` at the first script turn and after start, `theme-light` on the light ones.

### features/document/prefs.ts, styles/dialogs.css, ui/icons.ts · the formvis Preferences dialog
- refers-to: frontend/src/features/document/prefs.ts :: PreferencesDialog; frontend/src/features/ai-settings.ts :: AiPage; frontend/src/styles/dialogs.css (cv-prefs block); frontend/src/ui/icons.ts (pfGeneral, pfInterface, pfUnits, pfPlugins, pfAssistant, pfFold)
- kind: rationale
- logged: v0.82.0 · 2026-10-22

Preferences is the formvis shell: a floating rail of section tabs (collapse state in `formdesign.prefsRailCollapsed`), one scrolling pane of foldable cards, a scroll spy, and an SVG wire and port from the active tab to the header, all built once and patched in place on open. The old four pages map to sections without renaming any stored key: Appearance to Interface, Units to Units & Rulers, Agents to Plugins, AI to AI; General is new and holds the read-only data folder and Reset All Preferences, which clears every `formdesign.` key and `nodemode_ui_settings` after a confirm. `open(page)` keeps its page ids and scrolls to the matching card. Workspace and Performance are not offered because the dialog has no rows for them yet; theme previews became the formvis swatch grid. New strings (section and group names, Reset text) are English only until the next translation pass.

### ui/status.ts, styles/formdesign.css · the formvis status bar structure
- refers-to: frontend/src/ui/status.ts :: StatusBar; frontend/src/styles/formdesign.css (fd-status block); frontend/src/ui/shell.ts :: setHint
- kind: rationale
- logged: v0.84.0 · 2026-10-22

The footer is built once in the SHELL markup and StatusBar prepends the history and zoom tools, the page size, the click-to-cycle info readout (pages, slots, selection, history; Shift reverses; kept in `formdesign.statusInfo`) and adds the Working indicator after the hint. Existing slots (engine, page label, hint, version and the proof, renderer and draw mode chips that other modules insert by class) keep their classes. Every slot has a fixed width so cycling or a state change never reflows the bar; the zoom field is never written while focused. The hint shows whole " · " segments only, with the full text in the tooltip, and Working appears through pendingClass so quick jobs never flash. FormDesign's engine has no job list, so no jobs popup. The title bar keeps its own undo, redo and zoom tools.

### features/cloud-fonts.ts · the Missing Fonts note takes the title as text
- refers-to: frontend/src/features/cloud-fonts.ts :: watchMissing (check)
- kind: fix
- logged: v0.85.5 · 2026-11-10

The Missing Fonts dialog built its note through `el()`, which parses HTML, with the document title placed in it raw; the title is the file name, so a shared file named like `a<img src=x onerror=...>.fdes` that uses an uninstalled Google Fonts family ran script in the window when the dialog opened. The note is now built empty and filled with `setText`. The dialog also gets `onClose` removing its scrim, as the other one-shot dialogs do; before, each one stayed in `#overlay-root`. Checked with `tsc --noEmit`; not run in a browser.

### ui/shell.ts, ui/open-layout.ts · Save As, Save of an untitled document and Open as layout pass the answer on
- refers-to: frontend/src/ui/shell.ts :: Shell.save, Shell.closeDoc; frontend/src/ui/open-layout.ts :: chooseDialog
- kind: fix
- logged: v0.85.5 · 2026-11-10

The path dialog of Save and Save As and the Open as layout dialog called `d.close()` before `resolve(...)` in their OK handlers. `close()` runs `onClose`, which resolves with null, so the promise was already settled and the answer was always "cancelled": Save As, Save of any document without a .fdes path (every new or imported one) and opening a PDF, .pub, .qxd/.qxp or .pmd from the window did nothing, with no message. Close on a changed document with "Save" then closed it anyway and the changes were lost. The OK handlers now resolve first and close after. `save()` returns whether the document was saved (false when the dialog is cancelled or the save fails) and `closeDoc` stops there when it was not. Cancel, Escape, the close button and a click on the scrim still settle once with null. Checked with `tsc --noEmit` and by reading every path of both dialogs; not run in a browser.

### features/clipboard.ts · copied objects without text paste as themselves
- refers-to: frontend/src/features/clipboard.ts :: writeSystem; native/formdesign-engine/src/cmd/clip.rs :: external
- kind: fix
- logged: v0.85.5 · 2026-11-10

Copy and Cut of objects with no text frame get `text: ""` back from the engine (only text frames' text is joined), and `writeSystem` skipped an empty string, so the system clipboard kept older text such as a URL copied elsewhere. Paste sent that text, `external()` took it as newer than the engine's own clip, and a text frame with the old text appeared instead of the copied or cut objects. `writeSystem` now skips only `undefined` and writes the empty string; `readSystem` already maps an empty clipboard to no text, so the engine pastes its own clip. If the browser refuses the clipboard write the old text can still win. Checked with `tsc --noEmit`; not run in a browser.

### ui/panel-group.ts · a plug-in's panel title is set as text
- refers-to: frontend/src/ui/panel-group.ts :: PanelGroup constructor; frontend/src/ui/shell.ts :: Shell.mountPanel; frontend/src/features/plugins.ts :: PluginHost.panelBody
- kind: fix
- logged: v0.85.5 · 2026-11-10

The group's label went into its `el()` template as `aria-label="${label}"`. Plug-in panels go to the `plugins` group, which no built-in panel uses, so the first one creates the group with the manifest's panel title (or the plug-in's name) as the label. A title like `x"><img src=x onerror=...>` was parsed into the main window and its handler ran with every engine route, outside the plug-in's sandbox and permission grants; a plain `"` broke the header. The template no longer has the attribute and the constructor sets it with `setAttribute`; tab buttons already used `setText`. Checked with `tsc --noEmit`; not run in a browser.

### features/properties/ctx.ts · the panels follow a new selection or caret
- refers-to: frontend/src/features/properties/ctx.ts :: Ctx.build (the `attrs` and `xf` memos); native/formdesign-engine/src/session.rs :: set_selection
- kind: fix
- logged: v0.85.5 · 2026-11-10

`type.selectionAttrs` and `transform.info` were memoised under the key `${rev}`. `engine.rev` is the document revision; a new selection or caret only bumps `selRev` (`set_selection`), so clicking from an object rotated 30° to one at 0°, or from a 24 pt paragraph into a 10 pt one, left Properties, Character, Paragraph, the Control bar, the Styles highlight and the swatch chips on the old selection's values. Two documents at the same revision also shared the answer. Both keys are now `${uid}:${rev}:${engine.selRev}`. Checked with `tsc --noEmit`; not run in a browser.

### features/attr-editors.ts · a Text Options paragraph border draws, unset borders and lists stay unset
- refers-to: frontend/src/features/attr-editors.ts :: fieldNode (number read), listEditor, objectEditor; native/formdesign-model/src/attrs.rs :: Border::from_value
- kind: fix
- logged: v0.85.5 · 2026-11-10

An empty number field without a default read as 0, so Paragraph Border with only a Weight sent `top`, `bottom`, `left` and `right` as 0; `Border::from_value` takes each side over `weight` and returns None when the sides sum to 0, so the border never drew and OK on a paragraph whose border had only a weight removed it. Such a field now reads as `undefined` and `objectEditor` drops undefined keys. An unset border, rule or shading used to read back as `{on:false}` and an unset list as `[]`, so every OK sent them as explicit overrides; now an object editor whose value was null and stays off reads as null, and a list editor whose value was null and has no rows reads as null, matching the starting value. A tab row with an empty Position is now left out by the engine instead of becoming a tab at 0 pt. An existing border or rule still reads back with the fields' defaults filled in, so OK after other edits can write it as an equal override. Checked with `tsc --noEmit`; not run in a browser.

### ui/shell.ts · a cancelled file picker no longer hands the next pick to the old action
- refers-to: frontend/src/ui/shell.ts :: Shell.pickFiles, Shell.endPick
- kind: fix
- logged: v0.85.5 · 2026-11-10

`pickFiles` reuses one hidden file input and listened only for `change`. Cancelling the system picker fires no `change`, so the listener stayed and the promise never settled; the next pick (Open after a cancelled Place, Relink, Load Profile, a plug-in from file) also reached the old listener, and that file was uploaded and placed too. Each cancel added one more stale listener. The input's `cancel` event now settles the pick with no files, both listeners go whichever fires first, and a new pick first settles any pick still pending (kept in `endPick`) with no files, for browsers that send no `cancel`. Every caller already returns on an empty list. Checked with `tsc --noEmit` and by reading every caller; not run in a browser.

### features/library.ts · a dropped Library item lands on the spread under the cursor
- refers-to: frontend/src/features/library.ts :: LibraryPanel.place; native/formdesign-engine/src/canvas.rs :: SpreadRef; native/formdesign-engine/src/cmd/swatch.rs :: snippet_place
- kind: fix
- logged: v0.85.5 · 2026-11-10

A layout slot's `spread` is a serialized `SpreadRef` (`{"kind":"doc","index":N}`) and `place` sent that object as `spread`. `snippet_place` reads it with `opt_u64`, got None and fell back to `snippetSpread`, the spread the item was copied from, so a drop on another spread put the item on the source spread at the drop's coordinates. `place` now sends the doc index (or a plain number), and the slot lookup skips parent-page slots as `viewTarget` in clipboard.ts does. Checked with `tsc --noEmit`; not run in a browser.

### features/story.ts · the Story Editor sends whole characters when emoji are edited
- refers-to: frontend/src/features/story.ts :: StoryEditor.flush
- kind: fix
- logged: v0.85.5 · 2026-11-10

`flush` finds the changed span by comparing the old and new text from both ends per UTF-16 unit. Next to a character outside the basic plane the cut could land between the halves of a surrogate pair (the letter x followed by U+1F600 becoming x, U+1F601, U+1F600, or U+1F600 replaced by U+1F601), so `story.replaceRange` got a byte offset inside a UTF-8 sequence and text with a lone half, which `TextEncoder` turns into U+FFFD; the engine refused the edit or damaged the story. After the two loops the prefix steps back one unit when it ends on a high surrogate and the suffix when it starts on a low surrogate; both only shrink, so the bounds still hold. Checked with `tsc --noEmit` and a scratch copy of the diff over nine cases (inserted, replaced and removed emoji, plain text): well-formed text, character-boundary offsets and the right result each time; not run in a browser.

### features/animation.ts · a new animation starts from the preset's defaults
- refers-to: frontend/src/features/animation.ts :: AnimationPanel.render, AnimationPanel.write
- kind: fix
- logged: v0.85.5 · 2026-11-10

With an object without animation selected, `render()` hid `.fan-body` but left the previous object's values in its fields, and `write()` read them when a preset was picked, so the new animation took the previous object's duration, delay, play count, event, speed, loop and end state; only `hideBefore` followed the preset. `render()` now resets those fields when the first selected object has no animation (event `load`, numbers empty, speed `preset`, loop off), and `write()` maps the empty fields to its defaults; the stale event no longer trips the "no button" check either. Checked with `tsc --noEmit`; not run in a browser.

### features/document/setup.ts · Document Setup keeps a per-side bleed
- refers-to: frontend/src/features/document/setup.ts :: DocumentSetupDialog.open, apply
- kind: fix
- logged: v0.85.5 · 2026-11-10

`layout.documentSetup` returns the bleed as `[top, bottom, inside, outside]` and the dialog shows `bleed[0]`. `apply` sent the field as one bleed whenever any side differed from it, so a document with bleed 9, 9, 0, 9 got 9 pt on every side after any OK, unseen. The bleed is now sent only when the field differs from the value it was filled with. Showing four fields would let the sides be edited apart; not done here. Checked with `tsc --noEmit`; not run in a browser.

### ui/dropdown.ts · a closed dropdown leaves no popup or document listener behind
- refers-to: frontend/src/ui/dropdown.ts :: enhanceSelect (open, close, outside)
- kind: fix
- logged: v0.85.5 · 2026-11-10

`enhanceSelect` put each list's `.cv-dd-pop` into `#overlay-root` and added a capturing `pointerdown` listener on `document` when the select was enhanced, and never removed either. Dialogs that build their selects per open (Table Style Options with about 25, Text Options, Object Style Options, Type on a Path, Proof Setup, Workspaces, command forms, Style Options) added one node and one listener per select per open, for the whole session. The popup is now appended and the listener added in `open`, and both removed in `close`; a closed list holds nothing outside its select and button. The popup is also appended last at each open, so it sits above a dialog made after the select. Checked with `tsc --noEmit`; not run in a browser.

### features/make/slots.ts · a slot preview is never saved over the full story
- refers-to: frontend/src/features/make/slots.ts :: SlotsView.beginEdit, SlotsView.commit, updateSlot (`dataset.partial`)
- kind: fix
- logged: v0.85.5 · 2026-11-10

A long text or flow slot shows a preview ending in "…" (`partial`), and `beginEdit` loads the full text with `story.get` on focus. Typing before the answer set `dirty`, so the answer was dropped; a failed call was swallowed. On blur `commit` then saved the preview with its "…" and the edit as the whole slot, deleting the rest of the story. The textarea is now `readOnly` while the full text loads, and `commit` refuses a slot still marked partial: it puts the preview back, clears `dirty` and shows "The full text did not load; edit not saved". Checked with `tsc --noEmit`; not run in a browser.

### editor/viewport.ts · tiles load for the new document when the tab changes during a tile request
- refers-to: frontend/src/editor/viewport.ts :: Viewport.pump
- kind: fix
- logged: v0.85.5 · 2026-11-10

A `tiles` reply for a document no longer shown hit `if (uid !== this.uid) return;` inside the `try`; `finally` cleared `inflight` but the `requestDraw()` after the block was skipped. The draws the tab switch asked for had already run `pump()` while `inflight` was true and given up, so the new document stayed blank paper until a pan, zoom or edit. The stale reply now calls `requestDraw()` before it returns; the draw runs at the next frame, after `finally` has cleared `inflight`. Checked with `tsc --noEmit`; not run in a browser.

### editor/viewport.ts · every change of the device pixel ratio resizes the canvases
- refers-to: frontend/src/editor/viewport.ts :: Viewport constructor (watchDpr)
- kind: fix
- logged: v0.85.5 · 2026-11-10

The constructor listened to `(resolution: Ndppx)` built once from the starting ratio. That query changes only when matching that one value toggles, so after a first change (1x to 2x) a second one (2x to 1.5x, or a second Ctrl+ zoom) was never seen and the tile, highlight and overlay canvases kept the old backing size. `watchDpr` now builds the query from the current raw ratio (not the value clamped to 1, which would miss a change from below 1 to above it), listens once, and builds it again after each change. Checked with `tsc --noEmit`; not run in a browser.

### features/actions.ts · Play Action works before the Actions panel is shown
- refers-to: frontend/src/features/actions.ts :: ActionsPanel.play, ActionsPanel constructor, fill; installActions (actions.play)
- kind: fix
- logged: v0.85.5 · 2026-11-10

`saved` was filled only by `onShow` → `load()`, so `actions.play` from an agent, a shortcut or the palette in a session where the panel had not been shown found nothing and returned quietly; a wrong name was quiet too. `play` now loads the list first when it is not loaded, and an unknown name shows an error toast and throws, so `commands.call` hands the error to the agent (the palette's `run` does not await, hence the toast). The Play buttons' disabled state came from `editor.docs.length` only when a row was drawn; the panel now draws again on `editor.on('docs')`. Checked with `tsc --noEmit`; not run in a browser.

### features/pages.ts, features/terminal.ts · Ctrl+J is shown only on Show Terminal
- refers-to: frontend/src/features/pages.ts (pages.goTo); frontend/src/features/terminal.ts :: installTerminal; frontend/src/features/shortcuts.ts :: apply (resetKeys)
- kind: fix
- logged: v0.85.5 · 2026-11-10

`pages.goTo` was registered with `free('Mod+J')`, which was still free when pages installed, and `installTerminal` then took Mod+J and filtered it out of `goTo.keys` directly. That edit did not change `Commands.defaults`, and `resetKeys()` runs on every `commands` event (each engine connect), so Go to Page got Mod+J back: its menu item showed Ctrl+J (Cmd+J) while the key opened the terminal, Keyboard Shortcuts listed it on two commands and the native macOS menus gave both a CmdOrCtrl+J accelerator. Go to Page now has no default key and the two stripping lines in terminal.ts are gone; the terminal is installed unconditionally, so nothing else wanted the key. A user's own shortcut set can still bind it. Checked with `tsc --noEmit`; not run in a browser.

### features/properties/props.ts, ctx.ts · margins and columns come from the page in view
- refers-to: frontend/src/features/properties/props.ts :: PropertiesPanel.curPage; frontend/src/features/properties/ctx.ts :: PageInfo; native/formdesign-engine/src/cmd/layout.rs :: inspect
- kind: fix
- logged: v0.85.5 · 2026-11-10

`curPage` compared `p.index`, the page's index within its spread, with `viewport.currentPage()`, the absolute page number. On any page but the first it found another page or none, so with nothing selected the T/B/I/O and Columns fields showed that page's values, and editing one unlinked edge sent `layout.marginsAndColumns` with the other three edges of the wrong page. The inspect pages already carry `abs` (0-based, as `currentPage`); `PageInfo` now declares it and `curPage` compares it. Checked with `tsc --noEmit`; not run in a browser.

### features/make/make-view.ts · Make never reuses a removed file's content
- refers-to: frontend/src/features/make/make-view.ts :: MakeView.analyse, MakeView.sync, MakeView.make
- kind: fix
- logged: v0.85.5 · 2026-11-10

With no files left, `analyse` PATCHed the brief onto `this.source || this.pack`; after the analysed files were removed that was the old pack, which still held their articles and images, so Make layout filled the page with removed content. With no input at all, Make layout stayed enabled and used the old pack. `analyse` now PATCHes only a loaded content pack (`this.source`) and otherwise POSTs `/intake` with the brief alone; Make layout is enabled only while there is input, and `make` returns when the pack is not fresh and there is nothing to analyse. The pack is kept, not cleared, so its facts stay on screen marked stale. Checked with `tsc --noEmit`; not run in a browser.

### features/object-styles.ts · an empty stroke weight keeps the default
- refers-to: frontend/src/features/object-styles.ts :: ObjectStylesPanel.options
- kind: fix
- logged: v0.85.5 · 2026-11-10

For a style without a stroke the weight field starts empty. Choosing a Stroke swatch and saving read it with `Number('')`, which is 0 and passes `Number.isFinite(weight) && weight >= 0`, so the style got `stroke: { swatch, weight: 0 }` and its objects showed no stroke. The field is now read as text first and an empty one becomes NaN, so the weight key is left out and the engine default applies. Checked with `tsc --noEmit`; not run in a browser.

### features/assignments.ts · the Editor role hides its menus in every language
- refers-to: frontend/src/features/assignments.ts :: installAssignments (applyRole), HIDE_MENUS; frontend/src/ui/i18n.ts :: translateText
- kind: fix
- logged: v0.85.5 · 2026-11-10

`applyRole` hid the Layout, Object and Table menus with `HIDE_MENUS.has(b.textContent)`, but `translateText` rewrites the menu buttons' text nodes, so in German or any other language the menus stayed visible in the Editor role. The test now uses a set of each English name and its `t()` translation and trims the button text. Checked with `tsc --noEmit`; not run in a browser.

### features/terminal.ts · the context sent to Claude Code names the open document
- refers-to: frontend/src/features/terminal.ts :: documentContext
- kind: fix
- logged: v0.85.5 · 2026-11-10

`documentContext` read `doc.name` through a cast, but `DocInfo` (and the core's `docs` JSON) has `title`, so the prompt from the dock's "Ask Claude Code" box always carried `open document: untitled`. It now reads `doc.title`, falling back to untitled only when the title is empty. Checked with `tsc --noEmit`; not run in a browser.

### features/assignments.ts · ticked stories stay with their own document
- refers-to: frontend/src/features/assignments.ts :: AssignmentsPanel.paint, picked, pickedDoc
- kind: fix
- logged: v0.85.5 · 2026-11-10

`picked` was cleared only after a successful Create or Set Stories, so stories ticked in document A and a Create in document B sent A's story ids, which can be unrelated stories in B. `paint` now clears the ticks when `docId` differs from the document they were ticked in (`pickedDoc`) and drops any id that is not in `d.stories`; the store repaints on every document switch. Checked with `tsc --noEmit`; not run in a browser.

### styles/motion.css, panels.css, pages.css, formdesign.css · z-index on the layer scale, colours on real tokens
- refers-to: frontend/src/styles/motion.css (.fan-layer, .fwf-layer); frontend/src/styles/panels.css (.cv-dock-split, .cv-props-col, .cv-props-resize); frontend/src/styles/pages.css (.pg-badge); frontend/src/styles/formdesign.css (.fd-report-h, .fd-link)
- kind: fix
- logged: v0.85.5 · 2026-11-10

Six rules set `z-index` to bare numbers (1, 2, 4, 5, 6, 7) against tokens.css's rule that every z-index is a `var(--z-*)`. They now read `calc(var(--z-base) + n)` with the same n, so every computed value and the stacking order stay exactly as they were; moving them onto `--z-raised` would have lifted them past `--z-rail` and changed the order. `.fd-report-h` used `var(--text)` and `.fd-link` `var(--accent)`, neither defined, so both inherited their colour and the .indd dialog's link was not accent-coloured; they now use `--text-primary` and `--accent-ink` (the token the window's other accent text uses). `.fd-report-row`'s `var(--border)` is undefined too and was left alone (not in the finding). Checked with a grep for `z-index` without `var(--z` under `src/styles` (none); not run in a browser.

### features/document/units.ts · pica lengths with a minus sign or a lone point
- refers-to: frontend/src/features/document/units.ts :: parseLength (picas branch); frontend/src/features/document/form.ts :: LengthField.commit
- kind: fix
- logged: v0.85.5 · 2026-11-10

`Number(picas[1] || 0)` is NaN when the picas part is `-` or `.`, so `-p6` and `.p` came back as NaN, not null; `LengthField` stored NaN, showed "NaN" and passed it on, and the engine got null. `-1p6` gave -6 pt because the sign applied to the picas only. The branch now strips the sign, returns null when either part is not finite, and negates the whole length. Checked with `tsc --noEmit` and the file compiled to a scratch folder: `-p6` -6, `-1p6` -18, `.p` and `3p.` null, `3p6` 42, `12` 12, `1in` 72.

### features/image-adjust.ts · the Adjustments curve keeps drawing when two points share an input
- refers-to: frontend/src/features/image-adjust.ts :: curveAt, Adjustments.move; native/formdesign-render/src/pixedit.rs :: curve_lut
- kind: fix
- logged: v0.85.5 · 2026-11-10

Two curve points with the same input made `curveAt` divide by a zero width, so the drawn curve was NaN everywhere and vanished while the preview, from the engine's de-duplicated `curve_lut`, still changed; a middle point dragged to x 0 or 255 also became an unremovable end. `curveAt` now drops points within 1e-6 of the last kept input, keeping the first, as `curve_lut`'s `dedup_by` does (and returns x for fewer than two points, as the engine's identity table), and `move` holds a middle point's input one step inside its neighbours (and inside 0 to 255). A new point clicked exactly on an edge still starts as an end, as before. Checked with `tsc --noEmit` and `curveAt` taken from the file with types stripped: `[[0,0],[100,80],[100,140],[255,255]]` gives finite values (80 at 100); not run in a browser.

### features/glyphs.ts, features/find.ts · each glyph preview font gets its own name
- refers-to: frontend/src/features/glyphs.ts :: GlyphsPanel.load, seq; frontend/src/features/find.ts :: GlyphPick.face, GlyphPick.seq
- kind: fix
- logged: v0.85.5 · 2026-11-10

The FontFace family name was `fd-glyph-${loaded.size + 1}` (and `fd-ff-${faces.size + 1}` in the Find glyph pickers), computed before `await face.load()` while the map grew only after it, so two loads in flight (arrowing through the Glyphs font menu, a saved query setting both Find and Change glyph fonts) registered two fonts under one name and one grid drew in the other's font. Names now come from a counter that is bumped before the load. Two loads of the same font at once still load it twice under two names, which is harmless. Checked with `tsc --noEmit`; not run in a browser.

### features/document/prefs.ts · the Plugins setup lines quote the folder and use formdesign.bat on Windows
- refers-to: frontend/src/features/document/prefs.ts :: PreferencesDialog.loadAgents; formdesign.bat (its `cd /d "%~dp0"`)
- kind: fix
- logged: v0.85.5 · 2026-11-10

The Claude Code, Codex and Cursor lines joined the folder unquoted with `/formdesign`, so `/Users/a b/formdesign` split at the space, and on Windows `cd C:\Apps\formdesign && ./formdesign agents install` neither changed drive nor named `formdesign.bat`. The folder is now quoted; when it contains a backslash the lines use `cd /d "..." && formdesign.bat agents install` and `"...\formdesign.bat" mcp`. `formdesign.bat` changes to its own folder first, so `mcp` and `agents` find `setup\`. The Windows lines are for cmd.exe; in PowerShell `cd /d` fails. Checked with `tsc --noEmit`; not run on Windows.

### features/ai-tools.ts · Generate Alt Text shows only the latest request's answer
- refers-to: frontend/src/features/ai-tools.ts :: AltTextDialog.open, AltTextDialog.seq
- kind: fix
- logged: v0.85.5 · 2026-11-10

`open()` wrote whatever `/ai/alt-text/propose` answered. Cancel while "Reading the images...", switch documents and open again, and the first, slower answer could fill the list (`update` is a no-op, so rows with the same id kept the old text) and Write Alt Text could apply the first document's proposals to frames of the second. Each `open()` now takes a number from `seq` and drops an answer or error that is not the latest. Checked with `tsc --noEmit`; not run in a browser.

### features/document/publish.ts · Publish Online waits for the list before it can update a site
- refers-to: frontend/src/features/document/publish.ts :: PublishDialog.open, PublishDialog.publish (`slug: this.current?.slug`)
- kind: fix
- logged: v0.85.5 · 2026-11-10

`this.current` kept the previous document's site until `refresh()` answered, with the Publish button live, so opening the dialog for document B right after publishing A and pressing Enter or Update sent A's slug and B overwrote A's site. `open()` now sets `current` to null and disables the button before `refresh(true)`, and enables it after (unless a publish is running). If the list fails to load the button comes back with no current site, so a publish then makes a new site. Checked with `tsc --noEmit`; not run in a browser.

### features/find.ts · Find/Change follows the caret into another story
- refers-to: frontend/src/features/find.ts :: FindWindow.withinFor, within, withinKey
- kind: fix
- logged: v0.85.5 · 2026-11-10

`within` (the To End of Story or Selection range) was reused while the settings JSON was unchanged and cleared only by an edit of the settings, a document switch or Change All, so Find Next in story A, a click into story B and Find Next again kept searching A. The cached range is now used only while there is no text caret or the caret's story is the range's story; otherwise it is built again from the caret. Left as found: a caret moved within the same story keeps the old range, and with Selection scope the cached `end` is not shortened after shorter replacements, so later Change/Find can reach past the original selection. Fixing that needs `findChange` to return the length change of each change op (or the window to rebuild the range without the replaced text selected); deferred. Checked with `tsc --noEmit`; not run in a browser.

### ui/shell.ts, engine/client.ts · the layout core's toast requests reach the screen
- refers-to: frontend/src/ui/shell.ts :: Shell.onRequest; frontend/src/engine/client.ts :: UiRequest
- kind: fix
- logged: v0.85.6 · 2026-11-11

The core queues `{kind: "toast", text}` when a tool fails where no command can answer with an error: the place gun with a file it cannot read or place (`tools/misc.rs` G::Place), a mesh past 12 by 12 and a failed mesh edit (`tools/misc.rs`), and a failed draw (`tools/draw.rs`). `onRequest` handled only pick, view and dialog, so these were dropped and a failed place looked like nothing happened. `UiRequest` now names `toast` with its `text`, and `onRequest` shows the text through `friendly` and `toast(..., 'error')` (every core toast reports a refusal or failure); an empty text shows nothing. Checked: the window smoke `test_a_core_toast_request_reaches_the_screen` loads the place gun with bytes that are not a picture, clicks the page and finds the error toast "cannot place broken.png: ..."; with 0.85.5's window it times out.

### features/document/export.ts · PNG and JPEG export send the page counting from 1
- refers-to: frontend/src/features/document/export.ts :: ExportDialog.options (png, jpg)
- kind: fix
- logged: v0.85.6 · 2026-11-11

The engine's `/api/documents/export` now counts `options.page` from 1 for PNG and JPEG as it does for SVG (backend log). The dialog's page picker holds the 0-based page index, so png and jpg send it plus one, as svg already did. Checked with `npm run build` (tsc and vite); export from the dialog was not clicked through in a browser.

### ui/home.ts, styles/shell.css, ui/shell.ts · the family Home with a side panel that resizes and collapses
- refers-to: frontend/src/ui/home.ts :: HomeScreen (constructor, show, sync, paint, fill, card, thumb, templates, sidePanel, followDock), NAV_KEY, HIDDEN_KEY; frontend/src/styles/shell.css :: .cv-home*; frontend/src/ui/shell.ts :: Shell
- kind: rationale
- logged: v0.86.0 · 2026-11-13

The centred start screen was replaced whole by the family Home, ported from formvis `ui/home.ts` (structure and sizes) and formdeck 0.26.1 `sidePanel()` (resizer and tabs). The side panel holds the brand block (the mark, then formdesign and by nodemode.ai in `.cv-home-brand-text`, which puts the credit under the name when the panel is too narrow for one line), the pages Start, Recent and Templates with counts, a Create group, an Agents group that runs `ui.terminal.claude`, `ui.claude` and `ui.terminal.toggle`, and a foot with Back to document, Preferences and Help. The panel drags between 180 and 420 px and collapses under 120 px or from its chevron tab; width and hidden state live in `formdesign.homeNav` and `formdesign.homeNavHidden` and are applied in the constructor while Home is still hidden, so first paint already has the saved size. Pages are built once and switched with `hidden`; the recent grids are patched by key (`listKey`), never rebuilt. `followDock` raises Home's bottom edge above the terminal dock while the dock is open so the Agents items stay reachable. Recent cards read the first-page thumbnail from `GET /api/home/thumb` (backend log); the picture is absolutely placed in a reserved 4:3 box with `object-fit: contain`, so a portrait page shows whole and nothing shifts when it loads. Known gap: the new Home strings are English only, they have no rows in the 25 language tables yet. Checked with tsc, a vite build and a headless Chrome run at 1440 and 760 px (hide, show, resize kept over a reload, Home above the dock); not run in the desktop shell or on Windows.

### features/demos.ts, ui/demos.ts, ui/home.ts · three demos open as new documents
- refers-to: frontend/src/features/demos.ts :: installDemos; frontend/src/ui/demos.ts :: DEMOS, DemoId; frontend/src/ui/home.ts :: HomeScreen (Demos section)
- kind: rationale
- logged: v0.86.0 · 2026-11-13

`installDemos` adds the commands `ui.demo.magazine`, `ui.demo.event`, `ui.demo.report` and `ui.demo.open` (its `id` is an enum of the three), a Demos submenu at the end of Help, and drives the three cards on Home > Start. A demo is built by the engine (`POST /api/demos/{id}`, backend log) and adopted as a new unsaved document; nothing open is changed. One demo opens at a time: `busy` holds the id, a second request gets a toast, and the card being built carries `aria-busy`. Each card has a reserved 16:9 picture box whose cover is the template's own rendered thumbnail, loaded the first time Home shows, so the cover is a template sample and not a picture of the finished demo. Ported from formdeck `ui/demos.ts` and `openDemo` and formvis Home cards.

### features/terminal.ts · the title bar Claude Code and Terminal buttons light with the dock
- refers-to: frontend/src/features/terminal.ts :: TerminalDock.syncLights
- kind: rationale
- logged: v0.86.0 · 2026-11-13

`syncLights` runs from `setOpen` and `select` and writes only two nodes: the title bar button with `data-cmd` claude gets `.is-active` and `aria-pressed` while the dock is open on a Claude Code tab, the one with `data-cmd` terminal while it is open on a shell tab. Ported from formvis `ui/titlebar-tools.ts` syncDock.

### ui/tool-icons.ts · the unused two-star make glyph is gone
- refers-to: frontend/src/ui/tool-icons.ts :: (removed) make
- kind: hashed-out
- logged: v0.86.0 · 2026-11-13

The `make` entry drew two four-point stars. No tool or panel used it (the Make strip draws `makeLayout`), and the family bans sparkle icons, so the entry is removed. `./formdesign counts --check` now fails if one returns (backend log, `setup/line_counts.py`).

### editor/input.ts, ui/shell.ts · keys on Home stay on Home
- refers-to: frontend/src/editor/input.ts :: Input.keysOff, onKey; frontend/src/ui/shell.ts :: Shell constructor (input.keysOff), ui.home run
- kind: fix
- logged: v0.87.0 · 2026-11-13

While Home was up, plain keys went to the editor behind it: Tab ran Hide Panels so focus never moved, Enter and Space were sent to the layout core so a focused Home button could not be pressed, and tool letters and Delete acted on the hidden document. The old start screen did the same. `Input.keysOff` is a hook the shell sets: it skips the editor while Home is shown and the key has no Ctrl, Cmd or Alt and is not a function key, so shortcuts such as Mod+O and Mod+J still run. The changed line in `onKey` was `if (anyDialogOpen() || this.typingTarget(e)) return;`. `ui.home` was `() => this.home.show()` and now also calls `void this.loadRecent()`, because the recent list was only read at start and when the last document closed.

### app.ts · the window is revealed once the first document state is known
- refers-to: frontend/src/app.ts :: startApp
- kind: fix
- logged: v0.87.0 · 2026-11-13

The reveal waited only for fonts, `Promise.race([document.fonts.ready, …2500])`. Two of six cold starts showed the empty workspace for 60 to 125 ms before Home, and a reload with documents open in the engine showed Home and then removed it. The reveal now also waits for the editor's first `ready` event, still capped at 2.5 s, so with the engine stopped the window reveals at the cap with Home shown. The browser demo pages' shim must send the engine's `hello` or they fall back to the cap.

### ui/home.ts, styles/shell.css, ui/demos.ts · Back in the narrow row, the drop card lights, real demo covers, translated Home
- refers-to: frontend/src/ui/home.ts :: sync, the narrow row `[data-back]`, TILES, HomeTile, paint, templates, onLanguage; frontend/src/styles/shell.css :: `.fd-app:has(.cv-drop:not([hidden])) .cv-home-hero`; frontend/src/ui/demos.ts :: demoCover, DemoDef.description; frontend/src/features/demos.ts :: installDemos.open; frontend/public/demos/*.png
- kind: fix
- logged: v0.87.0 · 2026-11-13

Below 900 px the side panel is hidden, so with a document open Esc was the only way back; the narrow tab row now has a `[data-back]` item and `sync()` updates every `[data-back]` (it was `setHidden(this.root.querySelector('[data-back]') as HTMLElement, docs === 0);`). Dragging files over Home showed nothing because the drop overlay sits under Home; one `:has()` rule gives the drop card the accent border and tint. `demoCover` was `` `/api/templates/${encodeURIComponent(d.template)}/thumb.png?size=640` `` (the template's sample) and is now `` `${import.meta.env.BASE_URL}demos/${d.id}.png` ``: each demo was built once with the real core and its first spread saved as a 400 px high PNG (256 KB for the three), inside the same reserved 16:9 box. For translation, tile lines became `note` and each tile has a literal `title` (the tooltip was built as `Show ${t.label.toLowerCase()} templates`, which no table could match), the greeting and the count go through `t()` (`t('{n} templates')`), `DemoDef.blurb` was renamed `description` so the harvester reads it, and `onLanguage` repaints them on a live switch. 65 keys were added through `i18n keys` and `i18n import`; the earlier note that the new Home strings are English only no longer holds. Still English: the demo commands' descriptions for agents. Open: the Event demo document has an empty second page, and the Report demo's blurb mentions a table and lists that do not appear in the two pages Make lays out.

### vite.demo.config.ts, ../demo · the demos as browser pages that replay the engine
- refers-to: frontend/vite.demo.config.ts; demo/src/shim/api.ts :: ReplaySocket, lookup, srcOf, tileWork; demo/src/shim/tiles.ts :: drawTiles; demo/src/session.ts :: openSession; demo/record.py :: Recorder, pictures, bake, Scrub
- kind: rationale
- logged: v0.87.0 · 2026-11-13

The layout core is native and cannot run in a page, so `demo/`, `demos/event` and `demos/report` replay a recorded session. `demo/record.py` drives the real window against the real engine: it opens the demo from its Home card, opens every panel tab in every workspace, keeps each `/api` request and socket call with its answer, and has the engine draw each spread at 100% and 200% once on black and once on white, which gives a transparent background so the pasteboard follows the page's theme. It replaces absolute paths, the user name and the port, and fails if a path remains. The shim answers `fetch`, image sources and the engine socket from the recording and cuts each 512 px tile the viewport asks for from the recorded spreads; zoom past 200% enlarges the 200% picture. Anything not recorded shows the needs-the-engine message in the window's own toast. The window script, stylesheet, fonts and covers are stored once in `demo/assets`. The recordings go stale when the engine, core, templates or demo material change; the steps to redo them are in `demo/README.md`. The cover plugin matches the exact `demoCover` text and stops the build if it changes. About 8 MB committed.

### features/document/prefs.ts · the program fields for Codex, Cursor and Antigravity
- refers-to: src/features/document/prefs.ts :: claudeSection; src/ui/i18n/keys.json; src/ui/i18n/tables/*.json
- kind: rationale
- logged: v0.92.0 · 2026-11-20

Preferences > Agents had one program field, for Claude Code. `Codex program`, `Cursor program` and `Antigravity program` follow it in the same list, saved through `/claude/prefs` one field at a time like the others and filled from `/claude/status`, which returns every stored field. The three keys were added to `keys.json` by hand (a full `i18n keys` run here also drops and adds rows unrelated to this change, so it was not committed) and to the 23 language tables, each built on that table's own `Claude Code program` row; `es-MX` and `fr-CA` inherit. No native speaker has read them.
