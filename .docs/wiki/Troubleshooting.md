# Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| The status bar stays on "Connecting to the engine" | the engine is not running, or not on 8196 | `./formdesign backend` in a terminal shows why; `./formdesign doctor` checks the ports |
| "the layout core is not built: run ./formdesign install-core" | formdesign-core was never built | `./formdesign install-core` (cargo build, a few minutes the first time) |
| `install-core` stops and says cargo was not found | the core is built from source and nothing is downloaded | install Rust from https://rustup.rs and rerun `./formdesign install-core` |
| Templates render in fallback fonts | the font library was not converted | `./formdesign install-fonts` |
| Port 5196 or 8196 is busy | another FormDesign, or another program | stop it, or set `FORMDESIGN_UI_PORT` and `FORMDESIGN_ENGINE_PORT` (dev) or `FORMDESIGN_PORT` (engine) |
| `install-desktop` stops on Linux | the webview libraries are missing | `sudo apt install libwebkit2gtk-4.1-dev librsvg2-dev patchelf build-essential libssl-dev` |
| The bash scripts fail on Windows | they expect venv/bin; Windows virtual environments use `venv\Scripts` | use `formdesign.bat`, which every command has a twin for |
| The macOS app will not open | it is unsigned | right-click the app, Open, then Open again |
| The desktop app shows "The FormDesign engine failed to start" | the frozen engine crashed before it reported a port | run `src-tauri/binaries/formdesign-engine-[triple] --selfcheck`; a `false` means a missing `--add-data` in the freeze |
| The first letters typed into a new frame go missing | fixed in v0.6.1 | update |
| A chapter will not number or sync in a book | it is open with unsaved changes | save it (the message names it), then run again |
| Before v0.11.0: panels or tools went blank after a window closed in the middle of a call, and answers looked like the previous request's | the engine read the closed request's reply as the next one's | fixed in v0.11.0 (replies are matched by id); restart the engine on older versions |
| A language is not checked for spelling | no dictionary for it in the data folder's Dictionaries folder | Edit > Language Dictionaries > Get, or add a Hunspell `.aff` and `.dic` pair |
| Proofing against a printer's profile shows no change after a restart | the profile was loaded before v0.11.0 kept profiles | load it again in View > Proof Setup > Custom; it is kept in the data folder's Profiles folder from now on |
| The Linux AppImage crashed at start on Wayland | its bundled Wayland libraries | fixed in v0.95.0: it uses the system's; `FORMDESIGN_BUNDLED_WAYLAND=1` keeps the bundled ones |
| A Claude Code tab, Chat or `./formdesign claude` would not start on Windows | cmd.exe refused the words passed to it | fixed in v0.95.0; update |
| The Windows installer stopped on a file in use | FormDesign was running | fixed in v0.95.0: the installer stops the engine and layout core first |
| A dragged `.fdes` opened as a copy, or did nothing on Windows | before v0.96.0 | fixed in v0.96.0: dropped files open from where they are and save back to the same file |
| "Not shown on Android" or a command says it is desktop only | terminals, the desktop agent programs, the stdio MCP bridge, movie export and word processor conversion need programs Android does not run | use the desktop app for these ([[Android]]) |
| On Android, a saved document or an export cannot be found in Files | Save and Export write into the app's private storage; only File > Save a Copy to This Device goes through Android's save sheet (ACTION_CREATE_DOCUMENT) | save the document, then File > Save a Copy to This Device, or Send a Copy (a known gap, see [[Android]]) |
| Printing finds no printer | no printer through lp or lpr | since v0.98.0 the Print window says so and Print saves the pages as a PDF |
| An agent sees "unknown core method" | the method is not listed in `JSON_METHODS` | add it in `backend/app/routers/core_api.py` |
| CI fails on `agents sync --check` | an MCP tool or a built-in template changed without a sync | run `./formdesign agents sync` and commit the result |
| CI fails on the em dash or emoji scan | one slipped into tracked text | replace it (an interpunct, a colon, a comma, or a rewrite); in code, use a `\N{EM DASH}` name |

## Logs

| Process | Where |
| --- | --- |
| Engine | its terminal, prefixed `[formdesign]`; the core's warnings arrive there prefixed `[formdesign-core]` |
| Window | the browser's developer console |
| Desktop app | run it from a terminal to see the engine's output |

## Recovery

If FormDesign stops with unsaved work, the next start offers to recover the unsaved changes (v0.96.0), and File > Recover Unsaved Documents reopens the recovery copies kept in the data folder's .cache/recovery folder. They open unsaved; save each one to keep it. Since v0.96.0 autosave also saves every open document that has a file every 2 minutes (Preferences > General > Autosave), and each autosave is kept in File > Version History.
