# HASHOUT_LOG · backend · FormDesign

Living log for the engine service. Source files stay comment-free; what they would have said lives here, indexed. Read it before editing `backend/`.

Current build version: v1.0.0
Last updated: 2026-12-26 · 1.0.0: work handed between the Form apps, .cdr and .cmx drawings through a separate reader, the send_to tool (#form-link) · 2026-12-23 · no engine change in 0.99.1 (the version string only) · 2026-12-21 · 0.99.0: no WMI question at start, formdesign-engine run mcp, the one-folder Windows engine (#family-start); key status from keys.json (#key-index); the dock tour's flag · 2026-12-17 · no engine change in 0.98.1 (the version string only) · 2026-12-15 · 0.98.0: file.print's meta line names the new print settings · 0.97.0: the family's providers with keys in the keychain or a sealed file; OpenCode and Ollama in the dock; the engine on Android; formdesign-engine mcp · 2026-12-14 · 0.96.0: autosave to each document's own file every 2 minutes by default, kept as autosave versions; recovery copies set aside at start so the next session cannot overwrite them, with routes to list, open, discard and clear them · 2026-12-11 · no engine change in 0.95.1 (the version string only) · 0.95.0: the family finder 1.2.0; Grok as the fifth agent program with its own .mcp.json; Claude Code's note in a file, short names and a typed first message on Windows; Chat's message on standard input; the Windows shell tab starts a shell that exists; install tabs for the five programs · 2026-12-09 · after 0.94.0: /mcp needs the agent key; signed element URLs; the launcher claim code; agents read and write only granted folders, never overwrite by default; a question per call and per tool with every argument; tool titles and hints from one refusing helper · 2026-11-30 · no engine change in 0.94.0 (the version string only) · 2026-11-29 · 0.93.2: the agent finder is 1.0.2 and starts Windows programs more strictly; recovery, book and document saves write safely and ask first where an agent acts; shared pages and website slugs kept apart · no engine change in 0.93.1 (the version string only); the Windows freeze stops when a sidecar cannot be copied · no engine change in 0.93.0 (the version string only) · a stored path for Codex, Cursor and Antigravity under the agents seal · the Windows engine is frozen with no console window · a leftover engine that has ended but was not collected counts as gone on macOS; 2026-11-19 · the desktop engine keeps a log, holds a lock on its data folder, leaves when its app has gone and serves nothing when started alone · the family's finder 1.0.1 for the four agent programs · an Antigravity tab and agents install antigravity · the tests find only stand-in agent programs · the engine starts with no output streams · only the app window can change what agents may do, open a terminal or answer an approval; the stored agent choices are sealed; the command line is an agent like any other; agents/manifest.json says what the app offers agents; the use_tool description says 41 layout tools; the engine side of the shared dock's contract; 2026-11-13 · no engine change in 0.87.0 (version string only; the demo covers and browser demo pages are in the frontend log); a recent document's first-page thumbnail; three demos built on demand by Make; counts --check fails if a sparkle icon returns; the desktop extension, attach mode and the plugin manifest; 2026-11-11 · engine commands run in the active document; Save to a folder that cannot be made answers 422; a tools/call name that is not a string gets a JSON-RPC error; PNG and JPEG export count pages from 1; the in-app token reaches Claude Code in a private file; 2026-11-10 · Claude chat keeps only the screenshots its messages still show; Claude chat history is found under a non-ASCII agent folder; a prompt that starts with "-" reaches Claude Code as a prompt; text with a non-ASCII style name is placed; bad input to open, pack edits, make, tabs and media answers 4xx; LibreOffice gets a well-formed profile URL; links found in contact and footer text keep their query strings; fixed-layout EPUB marks every animated page as scripted; images from different sources with the same name stay distinct; book operations run one at a time; malformed agent, plug-in, package and book input gets an error message; Edit Original opens only image, vector and PDF files; counts --check reads only the MCP tool count; Windows Node check and install --lite; clean.bat --all removes each folder on its own; build_frontend.bat restores its caller's folder; agents install codex writes valid TOML on Windows; the MCP stdio bridge runs under Python 3.9; every window socket request gets an answer; a Claude Code launch is quoted for the login shell that runs it; a failed thumbnail leaves no document open; a video's poster file is used only when it is a real image; only the window installs, enables and removes plug-ins; PDF, DXF and PDF comment imports run off the event loop; one-column CSV files are read; a bad or empty zip becomes an intake warning; a wrong-shaped template spec answers problems; phone photos are measured and placed upright; a long paste reaches the terminal whole; intake and PDF reading by agents no longer freeze the engine; review comments posted at the same time all stay; a failing tool or a malformed MCP request gets a JSON-RPC answer; names without Latin letters get their own file; downloads with non-Latin names arrive; an engine on a fallback port tells everyone its real port; non-Latin names save on Windows; save_document asks before overwriting the file it will really write; an uploaded file name cannot leave the pack folder; a website export never deletes files it did not write; published sites and placed assets run sandboxed; a plug-in's fetch checks every redirect hop; document text stays inside a published page's JSON-LD block; run_commands asks for approval wherever run_command does; a template is saved only inside the template library; only the in-app token makes a client the in-app Claude Code; 2026-10-31 · .js, .mjs and .css keep their types on Windows; formdesign-core links the C runtime statically on Windows; 2026-10-30 · the Windows desktop build stops on a failed bundle step; 2026-10-26 · fixes the test suite found (FB-045 to FB-049); 2026-10-25 · LocalGuard; 2026-10-23 · full fonts for the Reserved Font Name families; the ICC profile in the frozen engine

---

## after v0.99.1 · work handed between the Form apps; .cdr and .cmx (2026-12-26) {#form-link}

- refers-to: app/services/link.py (new); app/services/drawingdoc.py (new) :: pack, unpack, size; app/routers/link.py (new); app/routers/drawings.py (new); app/services/vectorimport.py (new, the family's client copied unchanged from formai-binaries/vectorimport/client); app/main.py :: lifespan; app/routers/mcp.py :: _send_to; formlink.json (new); ../setup/formlink.py (new, the family file unchanged), ../setup/install_link(.bat), ../setup/freeze_backend(.bat)
- kind: feat
- logged: after v0.99.1 · 2026-12-26

formlink is fetched into `vendor/` by its pin and is optional: without it the import fails quietly, Send To stays empty and the routes say what to run. The window does not use formlink's own FastAPI routes, because here the document lives in the engine: bytes would travel to the window and back for nothing.

Presence starts after the core does and is withdrawn before it stops. The inbox is read every 2 s; the list of apps every 6 s and only while a window listens, since it opens a socket to each app. A `link` event goes out only when something changed.

A parcel is taken, used, then dropped; any failure puts it back, so a refused Replace leaves the notice there with Place still possible. `Choose` uses the same road for a PDF with several pages: the parcel goes back and the window asks for the page.

The return address is a random token; `sent.json` in the data folder maps it to the document's uid, path and object. The other app never learns a path, and what comes back can only fill the object this app wrote down, not one a parcel names. The uid counts only within one run of the engine (`SESSION`), then the saved path does. Return addresses for documents opened here are kept in memory only, so they are not written into a `.fdes` that may be shared.

A JPEG, GIF, WebP or BMP goes out as PNG with its density and profile, not turned upright by its EXIF tag, because the core draws it as stored and the crop would no longer fit. A placed PDF page has no Edit In: the reply could not say which page it was. Word and Markdown parcels have no Send Back, because FormDesign cannot write those formats. Place takes a copy with no way back; the frame it lands in is not known until the click.

Artwork goes as two files, its SVG and an `.fpth` that `drawingdoc.pack` makes of the drawing editor's document, for a target that takes both. The two formats hold the same document; they differ in the pictures, which the editor keeps as data addresses and an `.fpth` as files under `images/`. An answer has both files too, and formlink lets an answer hold formats this app does not announce, so `fpth` is not in `ACCEPTS`: alone it could not be drawn here. `_best` picks the file this app reads, whatever the order. `replace_parcel` asks what the object is now, not what was sent: artwork gets `artwork.edit` with the SVG, the document and the artboard's size, one undo step; anything else, a placed .svg among them, gets `frame.replaceContent`. An answer with the SVG alone still leaves artwork, opened from that SVG the next time.

`.cdr` pages are kept as SVG under `.cache/drawings` between the scan and the choice. The preview is served sandboxed. `vectorimport.json` is the family's install record, unchanged, and goes into the frozen engine. Since 2026-12-29 it is the file of the published release `vectorimport-0.1.0`, with macOS on both processors, Linux x64 and Windows x64; the one before named Linux x64 only, from a test build whose hash the release does not have. On a computer it does not name, the window says there is no reader yet and offers nothing.
Current build version: v0.99.2
Last updated: 2026-12-23 · no engine change in 0.99.1 (the version string only) · 2026-12-21 · 0.99.0: no WMI question at start, formdesign-engine run mcp, the one-folder Windows engine (#family-start); key status from keys.json (#key-index); the dock tour's flag · 2026-12-17 · no engine change in 0.98.1 (the version string only) · 2026-12-15 · 0.98.0: file.print's meta line names the new print settings · 0.97.0: the family's providers with keys in the keychain or a sealed file; OpenCode and Ollama in the dock; the engine on Android; formdesign-engine mcp · 2026-12-14 · 0.96.0: autosave to each document's own file every 2 minutes by default, kept as autosave versions; recovery copies set aside at start so the next session cannot overwrite them, with routes to list, open, discard and clear them · 2026-12-11 · no engine change in 0.95.1 (the version string only) · 0.95.0: the family finder 1.2.0; Grok as the fifth agent program with its own .mcp.json; Claude Code's note in a file, short names and a typed first message on Windows; Chat's message on standard input; the Windows shell tab starts a shell that exists; install tabs for the five programs · 2026-12-09 · after 0.94.0: /mcp needs the agent key; signed element URLs; the launcher claim code; agents read and write only granted folders, never overwrite by default; a question per call and per tool with every argument; tool titles and hints from one refusing helper · 2026-11-30 · no engine change in 0.94.0 (the version string only) · 2026-11-29 · 0.93.2: the agent finder is 1.0.2 and starts Windows programs more strictly; recovery, book and document saves write safely and ask first where an agent acts; shared pages and website slugs kept apart · no engine change in 0.93.1 (the version string only); the Windows freeze stops when a sidecar cannot be copied · no engine change in 0.93.0 (the version string only) · a stored path for Codex, Cursor and Antigravity under the agents seal · the Windows engine is frozen with no console window · a leftover engine that has ended but was not collected counts as gone on macOS; 2026-11-19 · the desktop engine keeps a log, holds a lock on its data folder, leaves when its app has gone and serves nothing when started alone · the family's finder 1.0.1 for the four agent programs · an Antigravity tab and agents install antigravity · the tests find only stand-in agent programs · the engine starts with no output streams · only the app window can change what agents may do, open a terminal or answer an approval; the stored agent choices are sealed; the command line is an agent like any other; agents/manifest.json says what the app offers agents; the use_tool description says 41 layout tools; the engine side of the shared dock's contract; 2026-11-13 · no engine change in 0.87.0 (version string only; the demo covers and browser demo pages are in the frontend log); a recent document's first-page thumbnail; three demos built on demand by Make; counts --check fails if a sparkle icon returns; the desktop extension, attach mode and the plugin manifest; 2026-11-11 · engine commands run in the active document; Save to a folder that cannot be made answers 422; a tools/call name that is not a string gets a JSON-RPC error; PNG and JPEG export count pages from 1; the in-app token reaches Claude Code in a private file; 2026-11-10 · Claude chat keeps only the screenshots its messages still show; Claude chat history is found under a non-ASCII agent folder; a prompt that starts with "-" reaches Claude Code as a prompt; text with a non-ASCII style name is placed; bad input to open, pack edits, make, tabs and media answers 4xx; LibreOffice gets a well-formed profile URL; links found in contact and footer text keep their query strings; fixed-layout EPUB marks every animated page as scripted; images from different sources with the same name stay distinct; book operations run one at a time; malformed agent, plug-in, package and book input gets an error message; Edit Original opens only image, vector and PDF files; counts --check reads only the MCP tool count; Windows Node check and install --lite; clean.bat --all removes each folder on its own; build_frontend.bat restores its caller's folder; agents install codex writes valid TOML on Windows; the MCP stdio bridge runs under Python 3.9; every window socket request gets an answer; a Claude Code launch is quoted for the login shell that runs it; a failed thumbnail leaves no document open; a video's poster file is used only when it is a real image; only the window installs, enables and removes plug-ins; PDF, DXF and PDF comment imports run off the event loop; one-column CSV files are read; a bad or empty zip becomes an intake warning; a wrong-shaped template spec answers problems; phone photos are measured and placed upright; a long paste reaches the terminal whole; intake and PDF reading by agents no longer freeze the engine; review comments posted at the same time all stay; a failing tool or a malformed MCP request gets a JSON-RPC answer; names without Latin letters get their own file; downloads with non-Latin names arrive; an engine on a fallback port tells everyone its real port; non-Latin names save on Windows; save_document asks before overwriting the file it will really write; an uploaded file name cannot leave the pack folder; a website export never deletes files it did not write; published sites and placed assets run sandboxed; a plug-in's fetch checks every redirect hop; document text stays inside a published page's JSON-LD block; run_commands asks for approval wherever run_command does; a template is saved only inside the template library; only the in-app token makes a client the in-app Claude Code; 2026-10-31 · .js, .mjs and .css keep their types on Windows; formdesign-core links the C runtime statically on Windows; 2026-10-30 · the Windows desktop build stops on a failed bundle step; 2026-10-26 · fixes the test suite found (FB-045 to FB-049); 2026-10-25 · LocalGuard; 2026-10-23 · full fonts for the Reserved Font Name families; the ICC profile in the frozen engine

---

## v0.99.0 · the engine's start, `run mcp` and the one-folder Windows engine (2026-12-21) {#family-start}

- refers-to: engine_start.py, engine_mcp.py (new, family files copied unchanged); formdesign_engine.py :: main, mcp; ../setup/freeze_backend(.bat); ../setup/agents.py :: packaged_launch; ../agents/manifest.json :: mcp.launch; ../src-tauri/tauri.windows.conf.json
- kind: fix
- logged: v0.99.0 · 2026-12-21

**The pipe from the window (2026-12-21).** `own_stdin()`, called by `prepare()`, moves stdin to a private descriptor and gives 0 the null device before anything loads. On Windows the C runtime locks descriptor 0 while a read waits; NumPy's OpenBLAS (its Fortran runtime looks at stdin as it loads), or a program that inherits the pipe, then waits for ever. This, not WMI, is what stopped FormWav 2.48.5: no report has shown the WMI hang described below, so that part is a precaution. GFORTRAN_STDIN_UNIT=-1 is set with `os.putenv`, so programs given a copy of `os.environ` do not get it. Checked on Linux with a shim that adds Windows' lock; not run on Windows.

Python 3.12's `platform` asks WMI with no time limit, so on a PC whose WMI never answers the engine hung before its first log line. `prepare()` is the entry's first call, before any `app` import. The bridge answered only while the window was open; now the lists come from the MCP route inside the engine when no app runs, and a tool call opens the app. The app ships two sidecars, `formdesign-engine` and `formdesign-core`; only the engine speaks MCP, so `packaged_launch` picks it by name. On Windows the engine is one folder, because a one-file engine unpacks into %TEMP% at every start.

---

## v0.99.0 · key status without opening the keychain; the dock tour's flag (2026-12-21) {#key-index}

- refers-to: app/services/providers.py :: _known, _asked, _index, _note, key_set, key, key_view; app/routers/claude.py :: /claude/tour; app/services/claude_code.py :: tour_seen, keep_tour
- kind: rationale
- logged: v0.99.0 · 2026-12-21

`key_view` read every key to show its last four characters. `keys.json` now says which keys are saved, where, and their last four. A provider it does not list, or lists as having none, is looked up once per run, so keys saved before this version show without opening Preferences first and a keychain that was away does not leave a key missing for good. A key put in the keychain is read back before the write counts; if it does not come back the sealed file takes it.

`dock-tour.json` holds the tour's flag, since the page's own storage does not survive a change of port in a browser.

---

## v0.97.0 · provider keys sealed with AES-GCM, failures reported (2026-12-15)

- refers-to: app/services/providers.py :: _key_dir, _broken, _android_vault, _data_key, open_store, _sealed, _seal_keys, kept; app/services/ai.py :: _keep_key, _migrated, settings, update; app/main.py :: _provider_failed; formdesign_android.py :: _environment, start; requirements.txt, requirements_macos.txt, requirements_android.txt (cryptography)
- kind: fix
- logged: v0.97.0 · 2026-12-15

Review findings on the first key store, which replaces the entry below where they differ. Contract C5 (KEY STORAGE). The system keychain still comes first on the desktop. Without one, `provider-keys.sealed` (0600, in the data folder) is AES-GCM from `cryptography`, now a required dependency (50.0.2 on the desktop, the version keyring's secretstorage already shipped, so the notices are unchanged; 42.0.8 from Chaquopy on Android). The HMAC keystream and its salt file are gone; that format never shipped. The file is `fdg1`, a 12-byte nonce, then the ciphertext with `fdg1` as associated data. Its 256-bit key is `provider-keys.key` (0600) in the user config folder: `$XDG_CONFIG_HOME/formdesign` (or `~/.config/formdesign`), `%APPDATA%\FormDesign`, `~/Library/Application Support/FormDesign`, or `FORMDESIGN_KEY_DIR`; a key folder that is the data folder is refused. On Android the key is `provider-keys.wrapped` in `files/keys`, wrapped by the Keystore key of `Secrets.kt`, and there is no fallback: if `Secrets` cannot be reached the call fails with a plain sentence. A key is made only when neither the key nor the sealed file exists. A sealed file whose key is missing, unreadable, will not unwrap or will not decrypt raises `ProviderError` naming the file and saying nothing was changed, so no later write can replace the store and drop other keys. A keychain that fails to read raises too, instead of reading as no key. `formdesign_android.start` opens the store before serving, so a key that will not unwrap stops the engine's start with that sentence. `main.py` answers any `ProviderError` as a 400 with its message, so the window shows it. `ai._keep_key` reports whether it sealed: a plain `apiKey` found in `ai.json` (the old top-level one, kept as `apiKey` plus `apiKeyFor`, and the image one) stays there until it is sealed, and is retried on each read; a new key typed for that provider replaces it.

---

## v0.97.0 · the family's provider setting, keys out of ai.json (2026-12-15)

- refers-to: app/services/providers.py (new: PRESETS, normalised, check, find, key_set, key_clear, kept, key_view, headers, address, models, wire, answers, the sealed file); app/services/ai.py :: _migrated, settings, active, public, update, list_models, configured, _image_target, _anthropic, _openai, _to_responses, _responses, complete; app/routers/assistant.py :: provider_models
- kind: feat
- logged: v0.97.0 · 2026-12-15

Contract C2: FormDesign already had a provider path (Anthropic, OpenAI compatible, Ollama's native API) with the key in `ai.json`. It keeps its Preferences page and loop and gains the family's presets and custom entries. `ai.json` now holds `providers` (active id and list) and `assistant.enabled`; the first read of an older file moves it over (OpenAI compatible with a non-default address becomes a custom entry, Ollama moves to its `/v1` OpenAI-compatible address) and moves its keys, the image key included, to the key store, rewriting the file without them. Keys go to the system keychain (`keyring`, service "FormDesign model providers"); where there is none (no Secret Service, Android) to `provider-keys.sealed`, mode 0600: on Android sealed with AES-GCM under an Android Keystore key (`Secrets.kt` through Chaquopy), elsewhere with an HMAC-SHA256 keystream and tag keyed from a per-install salt (`provider-keys.salt`, 0600) by PBKDF2, standard library only. That keeps a key out of a copied or synced file; someone who can read the whole data folder can still recover it, which is why the keychain comes first. `wire()` picks the API per model: Anthropic on Messages, OpenCode's `gpt-` models on Responses and the models its list marks Anthropic-compatible on its `/inference/anthropic/v1/messages`, everything else on chat completions. A stored OpenCode address of `https://opencode.ai/zen/v1` keeps working. `headers()` refuses to send a key over plain http except to this computer. The native Ollama path (`/api/chat`) is gone: the Ollama preset uses its OpenAI-compatible `/v1`, which takes images and tools too.

---

## v0.97.0 · OpenCode and Ollama in the dock (2026-12-15)

- refers-to: app/services/claude_code.py :: OVERRIDES, the agent_lookup.register calls, Grok Build; app/services/pty.py :: PRESETS, Terminals.create (OWN_FOLDER); app/services/agent_programs.py :: OWN_FOLDER, status (the Ollama server note), _ollama_provider, _ollama_argv, _servers, _table, tab_file, _tab_entry, write_tab_entry, remove_tab_entry, launch; app/services/agents.py :: OWN_TABS; ../setup/agents.py :: DOCK; tests/test_dock_contract.py, tests/test_dock_manifest.py (expectations)
- kind: feat
- logged: v0.97.0 · 2026-12-15

Contract C3. `agent_lookup.py` is the family's hash-locked finder, so OpenCode and Ollama are added with its own `register()` at import of `claude_code.py`, and Grok's title is set to "Grok Build" there; the file itself is unchanged. OpenCode tabs run in `AgentTabs/opencode` with `formdesign_tab` under `mcp.servers` in `opencode.json` (OpenCode's V2 shape, `oauth: false`, the tab token in the header), removed when the tab closes. An Ollama tab runs `ollama run` with the model chosen for the Ollama provider, or the first model `ollama list` shows; with no model it says how to pull one. When the program is missing but a server answers at the provider's address, the status says so. The "Grok in FormDesign" client name stays, so saved Agent Connect choices keep matching. The two dock tests pinned to the old program list now expect OpenCode, Ollama and the new tab order (changed on purpose).

---

## v0.97.0 · the engine on Android; formdesign-engine mcp (2026-12-15)

- refers-to: formdesign_android.py (new: start, stop, wait); requirements_android.txt (new); app/core/config.py :: notices_path (FORMDESIGN_NOTICES), ANDROID; app/services/pty.py :: ANDROID_NOTE, Terminals.create, Terminals.install; formdesign_engine.py :: mcp, main; ../setup/freeze_backend, ../setup/freeze_backend.bat (mcp_stdio.py in the bundle)
- kind: feat
- logged: v0.97.0 · 2026-12-15

On Android Chaquopy imports `formdesign_android` and calls `start(home, dist, notices, native)`: the engine runs in a thread of the app's process on a free loopback port (h11 and wsproto, no uvloop), its data in the app's `files/FormDesign`, `FORMDESIGN_CORE` pointing at `libformdesign_core.so` in the native library folder, and the address and window key returned for the WebView. `config.ANDROID` turns terminals and the dock's agent programs into a plain sentence (they need a PTY and programs Android does not run); the rest of the engine is unchanged. The installed desktop engine now answers `formdesign-engine mcp [--attach]` by running the stdio bridge `setup/mcp_stdio.py`, which `freeze_backend` adds to the bundle; frozen, it always attaches (it cannot start the app), so with no app running it offers only `ping` and says so, and the full list once the app is up. formcompiler's `apps/formdesign.json` needs `agents.mcp_launch` naming the engine sidecar with `mcp` for `form-app.json` to say how to start it.

---

## v0.96.0 · autosave to the document's own file, with each copy in its version history (2026-12-14)

- refers-to: app/services/autosave.py (new: CHOICES, DEFAULT_MINUTES, minutes, set_minutes); app/engine/documents.py :: RECOVERY_SECONDS, serialize_fdes (index), save (docs.saved by uid), _autosave_loop, autosave_files, _old_thumb, _tell_window; app/services/versions.py :: KEEP_AUTOSAVE, the prune; app/routers/documents.py :: autosave_get, autosave_set
- kind: feat
- logged: v0.96.0 · 2026-12-14

Before, FormDesign never wrote a document's file on its own: the engine kept a recovery copy every 60 seconds and nothing else, so a crash or a quit without saving lost everything since the last Save, and nothing reached the version history. Now `_autosave_loop` runs every 30 seconds (`RECOVERY_SECONDS`) and, every `autosave.minutes()` minutes (Preferences > General > Autosave: Off, 1, 2, 5, 10 or 15; 2 by default; stored in `DATA_DIR/autosave.json` so it holds whether or not a window is open), `autosave_files` writes each open document that is dirty and has a `.fdes` path whose folder exists. It serializes by index (background documents too, without switching the active one), writes with `write_atomic`, marks saved by uid (see the native log: an edit made during the write stays unsaved) and keeps the bytes as a version of kind `auto`. A document whose folder is gone (a drive that is not connected) is skipped with a log line; a failed write is logged and tried again next round. The window hears `{"type": "saved", "paths", "auto": true}` and refreshes its tabs. A background document's thumbnail is the file's existing `thumbs/page-1.png`, since only the active page is rendered. Never-saved documents still go to the recovery folder only. `GET /api/autosave` answers `{minutes, choices}`; `POST /api/autosave {minutes}` stores it and answers the same, or 400 naming the choices.

Version history keeps the last 30 autosaves (`KEEP_AUTOSAVE`) apart from the 40 saves (`KEEP_AUTO`), and named versions as before, all inside `KEEP_ALL`, so autosaves never push out the person's own saves.

---

## v0.96.0 · recovery copies survive the next start until they are recovered (2026-12-14)

- refers-to: app/engine/documents.py :: recovery_dir, _left_dir, _entries, set_aside_recovery, left_recovery, open_left_recovery, discard_left_recovery, clear_recovery, _autosave_loop; app/routers/documents.py :: recovery_list, recovery_open, recovery_discard, recovery_clear
- kind: fix
- logged: v0.96.0 · 2026-12-14

The core names recovery copies by document uid (`1.fdoc`, `1.json`), uids start at 1 in every session, and `file.recovery.save` removes every copy that is not a dirty document of its own session. So the first recovery save after a crash (30 seconds into the next session with anything unsaved) overwrote or removed the copies the crash had left, before anyone could recover them. Now the engine moves the copies it finds at start, once (`set_aside_recovery`), into `.cache/recovery-left/<time>/`; this session writes to `.cache/recovery` as before, and `file.recovery.save` now runs every round whether or not anything is dirty, so a copy goes as soon as its document is saved or closed. `GET /api/documents/recovery` lists the set-aside copies (`{documents: [{title, dir}]}`); `POST /api/documents/recovery/open` opens them through `file.recovery.open` (they open with unsaved changes, so they are offered for saving on close and quit and are autosaved once saved to a file) and removes each emptied folder; `POST .../discard` removes them all. `POST /api/documents/recovery/clear` removes this session's copies; the window calls it after the person has answered for every unsaved document on quit, so a document let go with Don't Save is not offered back at the next start.

---

## v0.95.0 · install tabs: each program's official installer in a dock tab (2026-12-11)

- refers-to: app/routers/agents.py :: InstallTab, agents_program_install; app/services/pty.py :: Session.on_exit, found_again, Terminals.install, Terminals._exit; app/services/agent_programs.py :: REPORTED, launch
- kind: feat
- logged: v0.95.0 · 2026-12-11

`POST /api/agents/programs/install {kind, cols, rows}` (the window only: window key and a window origin, like the other agent-access routes; `/api/agents/install` stays the user-wide MCP setup) opens a terminal tab of preset `shell` titled "Install <Program>" that runs `agent_lookup.install_argv(kind)`: PowerShell with the maker's line on Windows, the login shell with `-l -c` elsewhere, so no command interpreter reads words of FormDesign's. The line itself is the first thing in the tab. An unknown kind answers 404, a program with no line for this system 409. When the tab's program ends, `found_again` clears the finder's caches and both status caches, so the dock's next `agentStatus()` looks again and opens the program if it is there now. The status and the not-found sentence give each program's install line from the finder (Claude Code keeps its npm line), so Cursor's line on Windows is PowerShell.

---

## v0.95.0 · Chat hands the person's message to Claude Code on standard input (2026-12-11)

- refers-to: app/services/claude_chat.py :: _argv, _launch, _hand, _run; tests/test_reported_fixes.py (the new _argv signature)
- kind: fix
- logged: v0.95.0 · 2026-12-11

Chat's message (with the document context) was the last word of `claude -p ... -- <text>`, so on Windows any parenthesis, ampersand or percent sign in it made cmd.exe refuse the start of `claude.cmd`, and everywhere it was visible to any process that lists command lines. `claude -p` with no prompt word reads the prompt from standard input: the process now starts with `stdin=PIPE` and `_hand` writes the text (UTF-8) from a small thread and closes the pipe, so a long message cannot block the reader of the stream. The command line holds only FormDesign's own words, which take the note-file route of the entry above when refused.

---

## v0.95.0 · the Windows shell tab starts a shell that exists (2026-12-11)

- refers-to: app/services/pty.py :: shell_argv
- kind: fix
- logged: v0.95.0 · 2026-12-11

On Windows the shell tab runs `COMSPEC` when it names a file that exists, else PowerShell (`powershell.exe`, then `pwsh.exe` on PATH), else `cmd.exe`. It is started with no words of FormDesign's: the tab's folder (the repo, or the data folder when frozen, either of which may hold spaces) is the process's working folder handed to the pseudo console, never a `cd` line or an argument, so cmd.exe parses nothing the app made. Before, an empty or stale `COMSPEC` left the tab dead at once.

---

## v0.95.0 · no Claude Code start fails on cmd.exe: a note file, short names, files beside the folder, a typed first message (2026-12-11)

- refers-to: app/services/claude_code.py :: FILES, BESIDE, PASTE, revoke, _forget_file, sweep, argv, _private_file, note_file, spaced, beside, windows_words, launch; app/services/pty.py :: Terminals.reuse, create, type_when_ready, paste; app/services/claude_chat.py :: _argv, _launch; ../setup/claude_launch.py :: private_file, main
- kind: fix
- logged: v0.95.0 · 2026-12-11

On Windows Claude Code installed by npm is `claude.cmd`, which the finder starts through `cmd.exe /c` only when no word holds a character the interpreter acts on. FormDesign's note to Claude Code, the dock's first message (it carries the document context in parentheses) and a spaced data folder made it refuse the start. The tab now follows formpdf: the plain words first; when they are refused on Windows, the note goes into a private file (`AgentTokens/note-*.txt`, 0600) passed with `--append-system-prompt-file`, the program, the MCP settings file and the note take their short names, and when a space still remains both files are copied 0600 into `.formdesign-tab` inside the working folder and passed by relative path. If only the first message is still refused, the tab starts without it and `type_when_ready` types it as a bracketed paste once the tab's output has been still for 1.5 s (at most 45 s, only while the same run is alive). A message sent to a running Claude Code tab is a bracketed paste too, so its own line breaks do not send it early. Every file belongs to the tab's token: `revoke` removes them (and the folder when empty) when the tab closes or fails to start, the settings copies go with the settings file once the tab has used its token, and `sweep` clears stale note files at start. Chat's `claude -p` takes the same note route. `./formdesign claude` (`setup/claude_launch.py`) passed its MCP settings as inline JSON and its note, which has parentheses, as words; both now go in private temporary files (`--mcp-config FILE`, `--append-system-prompt-file FILE`), removed when Claude Code ends, so the finder can start `claude.cmd` with short names. Codex, Cursor, Antigravity and Grok tabs are started with the program path alone.

---

## v0.95.0 · Grok is the fifth agent program (2026-12-11)

- refers-to: app/services/pty.py :: PRESETS, Terminals.create; app/services/agent_programs.py :: tab_file, write_tab_entry, remove_tab_entry, launch; app/services/agents.py :: OWN_TABS, PATHS, LATER; app/services/claude_code.py :: OVERRIDES, PATHS; tests/test_dock_manifest.py, tests/test_dock_contract.py (five programs)
- kind: feat
- logged: v0.95.0 · 2026-12-11

`grok` is a preset beside Codex, Cursor and Antigravity, so `GET /api/agents/programs` answers five programs and `POST /api/term {preset: "grok"}` opens its tab. It is found by the finder 1.2.0 (`FORMDESIGN_GROK_BIN` first, then the `grokBin` path, which joins `PATHS` and `LATER`: `LATER` keys count in the agents seal only when set, so seals written before stay valid). Grok Build reads a project's `.mcp.json` in Claude Code's format, so its tab works like Antigravity's: in `<data>/AgentTabs/grok`, where `write_tab_entry` puts `formdesign_tab` (`type: http`, the engine's `/mcp`, the tab token in `x-formdesign-inapp`) into `.mcp.json`, written 0600 through a renamed part file with other entries kept, and `remove_tab_entry` takes it out on close only while it still holds that tab's token. The tab's calls are named "Grok in FormDesign". `./formdesign agents install` stays with the four programs whose user-wide MCP files it knows.

---

## v0.95.0 · the shared finder is 1.2.0 (2026-12-11)

- refers-to: app/services/agent_lookup.py (the family's 1.2.0, never edited here); ../setup/agents.py :: LOOKUP_HASHES
- kind: feat
- logged: v0.95.0 · 2026-12-11

`agent_lookup.py` is the family's finder 1.2.0 byte for byte (sha256 `83cce4f6826747d70ade7f0340e69602187ca27b8e386e0f913ac06b5bfd911b`), recorded as `LOOKUP_HASHES["1.2.0"]` beside every older hash. It adds Grok (`grok`, `~/.grok/bin`, on Windows `%USERPROFILE%\.grok\bin` and `%LOCALAPPDATA%\Programs\grok`) with its install lines, Cursor's Windows install line (PowerShell), `install_argv` for the install tabs, and `short_name`: when a spaced program path and another spaced word would make cmd.exe refuse the words, `start_argv` tries the 8.3 short names first and refuses only when that is not enough. The Windows tests here name programs under folders that do not exist, so their refusals stand on Windows too.

---

## after v0.94.0 · the family's MCP standard: agent key, signed element URLs, granted folders, per-call questions, tool hints (2026-12-09)

- refers-to: app/core/window_key.py (whole file); app/core/agent_key.py (new); app/services/agent_paths.py (new); app/services/agents.py :: ALWAYS_TOOLS, folders, set_folders, shown, ask_name, describe_args, question, too_long, full, ask, decide, snapshot; app/routers/agents.py :: set_folders; app/routers/mcp.py :: HINTS, _tool, TOOLS, READ_ONLY, _bad_args, _nested, _touched, _write_plan, _decide, _always_offered, call_tool, _kept_logo, _write_file; app/routers/system.py :: claim, sign; app/intake/pack.py :: Intake.take, base, expand; app/engine/documents.py :: open_path; app/services/ai.py (own=True); app/services/books.py :: _run, _inner, _write_back; app/autolayout/slots.py :: image_path; app/services/claude_code.py :: is_inapp, _forget_file; app/main.py :: lifespan, WindowKeyGuard; app/live_cli.py :: _auth; ../setup/mcp_stdio.py :: agent_key, agent_headers, --headers; ../setup/agents.py (approval_gated); ../setup/boot_all, boot_all.bat; ../.github/workflows/ci.yml (keyed probes); tests/test_mcp_standard.py (new); tests/conftest.py :: fresh_consent_memory, CHANGING_TOOL; tests/test_window_key.py, test_window_key_default.py, test_dock_contract.py, test_consent_controls.py, test_f2_consent.py
- kind: fix
- logged: after v0.94.0, no version yet · 2026-12-09

**Who may call.** `WindowKeyGuard` now guards `/mcp` as well as `/api/`. A request passes with the window key header; on `/mcp` also with `Authorization: Bearer <agent key>` or a verified in-app tab token; a GET or HEAD of one of `SIGNED_READS` with a valid `fdsig`; or, with the agent key, a GET of `AGENT_READS` (commands, actions, capabilities, templates). Health, version, the claim, the prompt hook and the public review comment routes stay open. A path that normalizes differently from what was sent (empty segments, `.`, `..`) takes only the window key. Refusals are 403, never 401, so an MCP client does not start an OAuth flow. The agent key is a fresh random value per engine start in `<data>/mcp-agent.key` (0600, written to a temp file with O_EXCL then renamed); only its SHA-256 is kept in memory, and the file is removed at shutdown only when it still holds this engine's key. The stdio bridge reads the file on each request; `mcp_stdio.py --headers` prints the header for clients that take a headers helper. No client config ever holds the key.

**The claim.** `/api/window/key` hands the window key only for the launcher's code (`FORMDESIGN_WINDOW_CLAIM_CODE`, removed from the environment at import). The engine prints `formdesign window: open <url>/#claim=<code>` only to a terminal or with `FORMDESIGN_WINDOW_CLAIM_PRINT=1`; otherwise the route answers 404, in stdout mode too. A wrong code is 403 and a second right one 409. `window-session.json` keeps the key's digest and an HMAC of it keyed by the claim code (which the launcher holds across a reload and the file never does), with no digest of the code itself; it is read only when the engine was given a launcher code and the file is a regular, single-name file owned by this user with no group or other permissions, so a record planted in the data folder cannot set the key. `boot_all` makes a code only when its output is a terminal, and hands it to the engine alone, not to the frontend dev server.

**Signed element URLs.** The window cannot put a header on `<img>`, `@font-face` or `FontFace` loads, and a cookie would be sent to every localhost port, so these loads carry `fdsig=<expiry>.<hmac>`. The key is random per engine start, never written, and given only to the window (`POST /api/window/sign`, window key required). The HMAC covers the decoded path, the expiry and the sorted query without `fdsig`; expiry must fall within now and now plus 360 s; the comparison is on ASCII bytes, so a non-ASCII value is a 403; the access log shows `fdsig=-`. Only the image, font and thumbnail routes in `SIGNED_READS` take a signature, never a JSON read or a write.

**Folders.** Agents read and write without a question in `<data>/Agent` (0700, made on demand), the Exports folder and the folders the person adds under Agent Connect (`POST /api/agents/folders`, window only, absolute paths, at most 50, kept under the agents seal). Paths are compared after `realpath`. Any other path is asked about each time (deny or once); with no window open it is refused. A path the person approved is recorded by device and inode, so a link swapped in afterwards is still refused. Reads open with O_NOFOLLOW, refuse files with more than one hard link, and go to a private copy under the cache, removed after the call; intake copies files and zips the same way and skips links inside a folder. A relative path with a separator in a keyed nested argument is refused. Writes take the exact final name: when the file exists, export, save and book export take the next free `Name (2).ext` unless `overwrite: true`, which is asked every time and never remembered. Saving over the document's own file is asked each time too. A logo an agent names is copied into the brand library rather than referenced. Commands that read or write files by path, or run other commands (`FILE_COMMANDS`: the file, export, data, link, style, profile and script commands), are refused to outside agents in `run_command` and `run_commands`; the dedicated tools do that work. A path argument must be the full path exactly as given: no `~`, no `..` parts, no spaces around it. A picture in `set_slots` must be an absolute path, and `image_path` itself enforces that while a call's gate is active: it takes the value exactly as given and places a checked copy (O_NOFOLLOW, no hard links) kept under the cache's `agent-pictures` folder, so no form of the value reaches a file outside the folders. A book's chapters are checked against the folders when it is paginated, synced or exported, and read through the same checked reader. `save_template` refuses a spec from an outside agent that holds any string shaped like a path (absolute, `~`, a separator or a file extension), whatever its key and whether or not the file exists, since a stored path would be used later without a question; pictures go in as pack or intake ids. A path the person approves is recorded by device and inode before the question is shown. Paths the layout core opens itself (pictures placed by `set_slots`, exports) are checked before the call but opened by the core by name.

**Questions.** Every call that changes something is asked in the window unless that tool was given "always" since this engine started (`ALWAYS_TOOLS`, in memory, for any outside agent). The answers are deny, once and always; only deny and once for paths outside the folders, overwrites, publishing, review sharing and commands Undo cannot reverse, and never "always" for `run_command`. A per-agent "allow" no longer skips questions, since an agent names itself; "deny" is still honoured. The question shows every argument in full, with control, format, separator, private-use, surrogate and unassigned characters written as `\u{...}` (combining marks too in paths); an argument with a secret name (`secret_name`: the name split on `_`, `-`, `.` and camelCase; any word among token, secret, password, passwd, credential, auth, bearer, cookie, apikey, or api, access, secret, private or signing followed by key; or any of those words, and the joined key names, inside the lowercased name with separators removed, which catches accesstoken, APIToken and clientsecret; a bare key too in the activity list) is shown as a short fingerprint of its whole JSON value, and such a call never gets "always"; a call whose arguments would pass 20,000 characters is refused. The asker is "Outside agent: <name>" (NFKC, 60 characters); only a verified tab token or the in-app assistant skip the per-change question, never the folder or overwrite questions. 90 s wait, at most 4 waiting, a declined tool is refused for 120 s without asking again. The in-app tab's token file is deleted once the tab has used its token.

**Tools.** Every tool comes from `_tool(name, title, description, props, required, *, readOnlyHint, destructiveHint, idempotentHint, openWorldHint)`: all four hints are keyword-only booleans, the title must differ from the name, read-only and destructive together raise, every required name must be a property, and the schema has `additionalProperties: false`. A call with an unknown argument or a wrong type gets a tool error that names what the tool takes. The approval list in `agents/manifest.json` is every tool that is not read-only.

**Seen.** `tests/test_mcp_standard.py` fails on main and passes here; the backend suite, `agents.py sync --check`, the template lint, the frontend build and audit, and the window smoke pass (counts in the commit message). Not run: Windows, a frozen engine, a real outside agent.

---

## after v0.93.1 · the shared finder is 1.1.0; THIRD-PARTY-NOTICES.txt holds the full licence texts and the engine serves it (2026-11-29)

- refers-to: app/services/agent_lookup.py (FormVis 1.1.0, never edited here); app/services/agent_programs.py :: launch; app/services/pty.py :: Terminals.create; app/services/claude_chat.py :: _run; app/core/config.py :: NOTICES_NAME, notices_path; app/routers/system.py :: NOTICES_CAP, notices; ../setup/agents.py :: LOOKUP_HASHES; ../setup/notices.py, notices_render.py, notices_crates.py, notices_wheels.py, notices_assets.py; ../setup/freeze_backend, freeze_backend.bat; tests/test_agent_lookup_windows.py; tests/test_notices.py
- kind: fix
- logged: after v0.93.1, no version yet · 2026-11-29

**The finder.** `agent_lookup.py` is FormVis's 1.1.0 byte for byte (sha256 `313fcd40541199c920314516026a0b225aeb4915e9a5dc26bf51d1ba05f1da8e`), recorded in `LOOKUP_HASHES`. On Windows it reads a program name as Windows opens it (any letter case, trailing dots or spaces, a `::$DATA` stream name), follows npm, pnpm and bun shims to their runner and script, and starts everything else through `cmd.exe /c` only when no word holds a character the interpreter acts on. A refusal is now `CommandLineRefused`, an OSError, in place of `StartRefused`, a ValueError. So `agent_programs.launch` turns it into a `ProgramError` before a token is issued (a Codex, Cursor or Antigravity tab answers the sentence), `pty` catches the new name for the Claude Code tab, and Chat's `OSError` clause already covers it. macOS and Linux behave as before. The launcher tests moved from `tests/test_reported_fixes.py` to `tests/test_agent_lookup_windows.py`: FormVis's 1.1.0 tests, the Claude Code shim with typed text, node found on PATH, and the refused tab.

**The notices.** `setup/notices.py` writes `THIRD-PARTY-NOTICES.txt` at the repo root: the Python runtime's LICENSE.txt, every Python package the engine freezes (the closure of `requirements.txt` and the macOS twin for macOS, Linux and Windows, with the `uvicorn[standard]` extras, licence files from importlib.metadata), PyInstaller (only its bootloader ships), the window's production npm packages, the crates of the desktop shell and the layout core (the closure of each Cargo.lock; licence files from the cargo registry, or the SPDX id and repository when a crate ships none), the template font library, the core's fonts, the en_US dictionary and the ICC profile. Texts that repeat are printed once at the end. A package that ships only on another platform (pywinpty, pywin32-ctypes, SecretStorage and what it needs) comes from `--wheels FOLDER`, or is kept from the previous file. `--registry-only` reads the crates' manifests without running cargo. `--check` (CI, test job) fails when a pin, a shipped package, an npm package, a crate, a font or a data file has no notice, or a notice names something that no longer ships. The freeze adds the file at the bundle root, `notices_path()` reads it there when frozen and at the repo root otherwise, and `GET /api/notices` answers it as text (404 when absent, at most 16 MiB). The installers carry it beside `LICENSE` and `NOTICE.md`.

**Seen.** `setup/notices.py --check` passes; `tests/test_notices.py` and `tests/test_agent_lookup_windows.py` pass. Not run: Windows, a frozen engine, an installer.

---

## v0.93.1 · the Windows freeze stops when a sidecar cannot be copied into src-tauri\binaries (2026-11-20)

- refers-to: setup/freeze_backend.bat (the two `copy /y` lines)
- kind: fix
- logged: v0.93.1 · 2026-11-20

Found by reading the PyInstaller command line of `setup/freeze_backend.bat` token by token against `setup/freeze_backend`: with `!WINDOW!` and `!DATA!` expanded (and the fonts folder present), both give PyInstaller the same 42 arguments in the same order, every `--add-data` pair separate, no glued token, no double space or tab, every line CRLF. The difference was after it: the Unix script runs under `set -e`, so a failed `cp` of the engine or the core ends it, but the `.bat` copied both with `copy /y ... >nul` and went on. A copy onto a sidecar that a running FormDesign still holds fails on Windows; the script then ran `--selfcheck` on the old engine left in `src-tauri\binaries`, passed, and said the sidecars were ready. Both copies now end with `|| exit /b 1`, as the Unix twin stops. Read again token by token after the edit; not run (no Windows here).

Other differences between the twins, left as they are: the `.bat` takes the target triple only from `rustc -vV` (the Unix script also takes `FORMDESIGN_TARGET`), looks for the core only at `native\target\release\formdesign-core.exe` (the Unix script also takes `FORMDESIGN_CORE` and `native/bin`), and says nothing when the font install fails (the Unix script says the bundle falls back to the core's fonts); in each case the Windows build does what the default Unix build does.

---

## v0.91.0 · the Windows engine is frozen with no console window unless FORMDESIGN_ENGINE_WINDOWED=0 (2026-11-20)

- refers-to: setup/freeze_backend (`window`); setup/freeze_backend.bat (`WINDOW`)
- kind: feat
- logged: v0.91.0 · 2026-11-20

The owner's decision for every app of the family: a Windows engine opens no console window of its own, as FormWeb's does. The freeze scripts had no switch, so both now give PyInstaller `--noconsole` on Windows, and `FORMDESIGN_ENGINE_WINDOWED=0` leaves it out for someone who wants to watch the engine in a console. The Unix script adds it only when `fd_os` says windows; macOS and Linux freezes are unchanged. The entry script already replaces each missing stream with the null device before anything else (the 0.90.0 entry above), so `--selfcheck`, which the scripts run right after freezing, still runs and still answers by its exit code; what it prints goes nowhere in such a build. The shell reads the engine's address and key from pipes it gives the engine, which a windowed build still has. Checked with `bash -n` and by running the switch's two lines under each value; the `.bat` was read, not run. No Windows build has shown it.

---

## v0.91.0 · a leftover engine that has ended but was not yet collected counts as gone on macOS (2026-11-20)

- refers-to: app/core/startup.py :: finished, gone_by; tests/test_startup.py
- kind: fix
- logged: v0.91.0 · 2026-11-20

FormCut's macOS job found it in the family's start-up file: ending a leftover engine waits until it is gone, `_alive_posix` asks `kill(pid, 0)`, and a process that has ended and whose parent has not collected it still answers that. It is told apart only by reading `/proc`, which macOS does not have, so the wait ran out and the start was refused with "could not stop an engine that was left running". In the app it can happen when the leftover engine's own parent is alive and slow to collect it.

`finished(pid)` asks `ps -o stat= -p <pid>` where there is no `/proc` (never on Windows, never on Linux) and answers true for a state that starts with `Z`. `gone_by` stops waiting when the process is not alive or is finished. `alive` itself is unchanged, so the two second watch on the app starts no program. Carried by hand from FormCut's fix; keep the two files the same here.

Seen on Linux with `PROC` pointed at a folder that does not exist: before the change `claim` on a lock whose engine is a child of the caller and whose shell had gone was refused with that sentence after 10.1 seconds; after it the claim succeeded at once. The test does the same. Not run on macOS.

## v0.90.0 · the desktop engine keeps a log, holds a lock on its data folder, leaves when its app has gone, and serves nothing when started alone (2026-11-19)

- refers-to: app/core/startup.py; app/core/runtime.py; formdesign_engine.py :: watch_shell, serve, main; tests/test_startup.py
- kind: feat
- logged: v0.90.0 · 2026-11-19

The family's pattern for starting and stopping cleanly on Windows, as FormTools 0.10.0 has it. It lives in the entry the desktop app freezes, `formdesign_engine.py`; an engine started with `uvicorn app.main:app` (boot scripts, `./formdesign mcp`, the tests' own engines) is untouched and takes no lock.

**startup.py** is FormTools's file, copied with `git show origin/main:backend/app/core/startup.py` and changed only in the names at its top: `APP`, `NAMES`, `SHELL_ENV` (`FORMDESIGN_SHELL_PID`), `ALONE_ENV` (`FORMDESIGN_NO_SHELL`), `ERRORS_NAME`. `PLACES` is unchanged: the frozen engine is a sidecar beside the app's program in all three install layouts, which is the entry `.`. Keep the file the same as the family's; a change belongs in every app.

**runtime.py** is FormDesign's own and small: `start_logging` opens `Logs/formdesign-engine.log` under the data folder (rotating, one megabyte, three kept) on the loggers `formdesign`, `uvicorn` and `uvicorn.access`; `uvicorn.error` reaches the file through `uvicorn`, so it is not listed, or every line would be written twice. A second call for the same file only puts the handler back where it is missing. `claim` and `release` are the lock. FormDesign had no log file and no lock before this.

**The order in `serve`.** The port and the three environment defaults are settled first, as before, because `app.core.config` reads them when it is imported. Then: the log (a data folder that cannot be made is one sentence and exit code 5); `keep_errors`, which sends an absent standard error to `Logs/formdesign-engine-errors.log`; the started-alone branch (a frozen engine with no `FORMDESIGN_SHELL_PID` opens the app beside it and returns 0, or says "formdesign-engine is a part of FormDesign and serves nothing on its own" and returns 4; no lock, nothing served; `FORMDESIGN_NO_SHELL=1` lets a build check serve alone); the lock (a refusal is written to the log and to standard error, exit code 2); the watch on the process in `FORMDESIGN_SHELL_PID` (nothing was watched before, so there is no fallback to the parent); the key line and the server.

**Why `uvicorn.Server` and not `uvicorn.run`.** uvicorn's log setup, done when its `Config` is made, takes the handlers off the `uvicorn` loggers, so `start_logging` is called a second time after the `Config` exists. Without that the file held one line. `run` hid a Ctrl+C and answered exit code 3 for a server that never started; the entry does both itself now.

**SIGTERM.** uvicorn shuts down on SIGTERM and then raises the signal again, which ended the process before the `finally` that gives the lock up (seen: exit 143 and the lock still there). The entry's own handler is what the raised signal now meets: it gives the lock up and exits 0. An engine ended with SIGTERM therefore exits 0 where it exited 143.

**The lock an older engine left.** Released engines wrote no lock, so a new engine cannot know one that was left behind by 0.89.0 or older: it does not end it. If that engine still holds port 8196 the new one serves on a spare port, as it always did. The launcher's cleanup is what removes such a leftover.

**A leftover that holds the port.** The port is chosen before the lock is asked for, so a new engine that ends a leftover serves on a spare port even though 8196 is free a moment later. The shell reads the address from the engine's output, so the window opens all the same.

**Seen on Linux with stand-ins (`sleep` as the shell, a script as the app):** a second engine exits 2 with "formdesign is already running on [folder] (engine process N)." while the first one's shell lives, and the first keeps answering `/api/health`; the engine exits 0 within about a second of its shell ending and the lock is gone; a stopped engine whose shell had gone was ended after five seconds (its exit 137) and replaced, with the warning in the log; a holder whose shell had gone and that could hear SIGTERM exited 143 and was replaced; locks holding `not json at all`, `[1, 2]`, `{"pid": "x"}` and nothing were replaced; a lock naming an unrelated `sleep` was replaced and the `sleep` kept running; a process id with no time at all was obeyed; started alone (the entry through `python -c` with `sys.frozen` set) it opened the stand-in app in each of the four places, exit 0, no lock, and with no app near it exit 4 with the sentence; with its three streams closed it served, descriptors 0, 1 and 2 were the null device, and both log files were there; a data folder under a plain file gave the sentence and exit 5; started normally it printed what it printed before, and the log file held each line once.

**Not run:** Windows and macOS (every `_windows` function in startup.py, the handle branch of `watch`, `taskkill`, the detached start of the app), a really frozen engine, the desktop shell.

**Tests.** `tests/test_startup.py`, FormTools's with FormDesign's names and without the port file FormDesign does not have, plus the refusal of a second engine: 14 tests, added after each behaviour was seen.

---

## after v0.88.0 · only Claude Code's sentence offers a path in Preferences (2026-11-19)

- refers-to: app/services/claude_code.py :: said; app/services/agent_programs.py :: status, launch; tests/test_dock_contract.py
- kind: fix
- logged: after v0.88.0, no version yet · 2026-11-19

The finder's sentence for a program that was not found can end with what else the person can do. Preferences has a path field for Claude Code only, so "or give its path in Preferences" is now said for Claude Code only; for Codex, Cursor and Antigravity the sentence ends with the install command. The first finder commit on this branch said it for all four. Seen in the suite: the status of a program that was not found and a refused Codex tab.

---

## after v0.88.0 · Antigravity has a tab of its own and a place in agents install (2026-11-19)

- refers-to: app/services/pty.py :: PRESETS, Terminals.create; app/services/agent_programs.py :: TAB_ENTRY, tab_folder, _servers, _replace, write_tab_entry, remove_tab_entry, launch; app/services/agents.py :: OWN_TABS, install; ../setup/agents.py :: DOCK, _ours, install_antigravity, main; ../agents/manifest.json (written by agents sync); tests/test_dock_manifest.py
- kind: feat
- logged: after v0.88.0, no version yet · 2026-11-19

**The tab.** `POST /api/term` takes the preset `antigravity` and starts `agy` through the finder. Antigravity reads its MCP servers from a file in its workspace and has no way to take a header from the environment, so the tab's token has to be in the file. The tab therefore runs in FormDesign's own folder, `AgentTabs/antigravity` under the data folder, never in the folder the person chose for agents: before the start the engine writes the entry `formdesign_tab` (`serverUrl`, and the header with this tab's token) into `.agents/mcp_config.json` there, keeping every other entry and key, mode 0600, replaced whole. When the tab closes the entry is taken out only if it still carries this tab's token, and the token is revoked. The token is also in the tab's environment as for Codex and Cursor. The engine names the tab "Antigravity in FormDesign".

**agents install.** `./formdesign agents install antigravity` (and install with no name) writes the server `formdesign` into `~/.gemini/config/mcp_config.json`, backing the file up first; an entry named `formdesign` that FormDesign did not write is left alone, and so is a file it cannot read. No skills are copied for Antigravity. Agent Connect's install route takes `antigravity`.

**Seen with a stand-in `agy`.** Status `runs`; a tab through `POST /api/term` whose stream showed the stand-in's banner; `formdesign_tab` in the folder's file beside an entry of another name and another top-level key, mode 600; after `DELETE /api/term/{id}` the entry gone and the rest as it was. `agents install antigravity` on a made-up home: the entry written beside another, a second run changed nothing. Not seen: a real `agy` (whether it reads `serverUrl` and `headers` from that file), a restart of an Antigravity tab, two at once, Windows, macOS.

---

## after v0.88.0 · the engine starts when it has no output streams (2026-11-19)

- refers-to: formdesign_engine.py (the first lines, before any other import)
- kind: fix
- logged: after v0.88.0, no version yet · 2026-11-19

**Why.** An engine frozen for Windows without a console starts with `sys.stdin`, `sys.stdout` and `sys.stderr` set to `None`, and the first `print` or log line then ends the engine at start. A tester saw this in another app of the family. The entry script, which is the file `setup/freeze_backend` freezes, now replaces each stream that is `None` with the null device before anything else is imported, as FormWeb's entry does.

**Seen on Linux.** The entry started with all three streams closed (`<&- >&- 2>&-`) on its own port and data folder answered `/api/health` with 200; started normally it answered and printed its log; run with the three streams set to `None` before the file, `--selfcheck` ended with code 0 and `sys.stdout` was the null device. Whether the entry failed before this change was not tried. Not run on Windows, and not as a frozen engine.

---

## after v0.88.0 · the tests can only find stand-in agent programs (2026-11-19)

- refers-to: tests/conftest.py :: AGENT_STAND_INS, AGENT_CALLS, AGENT_SHELL, only_stand_in_agent_programs, pytest_sessionfinish, pytest_terminal_summary
- kind: test
- logged: after v0.88.0, no version yet · 2026-11-19

**Why.** A plain run of the suite on a machine with Claude Code installed started the real `claude` (four times on the build machine: `--version` and `auth status` from the status route). A test must never start a real agent program.

**How.** Before the app is imported, `conftest.py` writes stand-ins named `claude`, `codex`, `cursor-agent`, `agent` and `agy` into the run's sandbox, sets PATH to that folder and the four system folders, sets SHELL to a stand-in shell that runs a `-c` script with `/bin/sh` and reads no profile, and removes `NPM_CONFIG_PREFIX`, `npm_config_prefix`, `PNPM_HOME`, `VOLTA_HOME`, `BUN_INSTALL` and `NVM_SYMLINK`, which the finder reads for install folders. HOME was already the sandbox. The autouse fixture empties the finder's `system_folders`, so `/usr/local/bin` and `/opt/homebrew/bin` are not looked in either. Each stand-in writes its start to a file in the sandbox; the run ends with one line, "agent program stand-ins started N time(s): ...". Not on Windows (the stand-ins are shell scripts).

**Seen.** The whole suite with a second folder of logging decoys first on the outer PATH and a decoy SHELL: the decoys' own log stayed empty (0 lines); the summary line named 7 stand-in starts (`--version` of the four programs and `claude auth status`). 201 passed, 95 failed, the 95 all need the layout core, the same files as before.

---

## after v0.88.0 · every look for Claude Code, Codex, Cursor and Antigravity goes through the family's finder, version 1.0.1 (2026-11-19)

- refers-to: app/services/agent_lookup.py (FormVis ddc893ae, never edited here); app/services/claude_code.py :: OVERRIDES, OTHERWISE, child_env, setting, located, usable, said, cli, info, wrap; app/services/agent_programs.py :: REPORTED, find, _claude_signed_in, status, launch; app/services/pty.py :: presets, Terminals.create; app/services/claude_chat.py :: _run, send; ../setup/agents.py :: LOOKUP, LOOKUP_HASHES, lookup_problems, lookup, install_claude, sync; ../setup/claude_launch.py :: main; tests/test_dock_contract.py; tests/test_dock_manifest.py
- kind: feat
- logged: after v0.88.0, no version yet · 2026-11-19

**What it is.** `agent_lookup.py` is the family's one file for finding and starting the agent programs. It is copied whole from FormVis and checked by hash: `./formdesign agents sync` (with and without `--check`) exits 1 naming the file when its bytes do not match the hash recorded for the version the file states. `LOOKUP_HASHES` holds 1.0.0 and 1.0.1. The file is never edited here; a change arrives as a new version.

**The order of the look.** The person's path from Preferences (Claude Code only, see below), the development override (`FORMDESIGN_CLAUDE_BIN`, `FORMDESIGN_CODEX_BIN`, `FORMDESIGN_CURSOR_BIN`, `FORMDESIGN_ANTIGRAVITY_BIN`), the engine's PATH, the known install folders, then the PATH of the person's login shell. A found program is asked for `--version` in the environment a tab gets; the answer is `runs`, `broken` or `missing`. `claude_code.CANDIDATES`, `SYSTEM_PATHS`, `login_shell` and `_from_login_shell` are gone, and so are `agent_programs._version` and its own `command -v` call.

**One environment.** `claude_code.child_env(path)` puts the program's own folder first on PATH, then the shell PATH and the known folders, over `base_env()`; Chat, the Claude Code tab and the Codex and Cursor tabs all use it. The Codex and Cursor tabs used `base_env()` before, so they now also drop the `CLAUDE*` variables that are not kept.

**Status.** `GET /api/agents/programs` answers four programs. Each keeps `installed`, `path`, `version`, `signedIn`, `install` and `label` and gains `finding`, `how`, `looked`, `error`, `said` and `title`. `installed` is true only when `--version` ran. Antigravity's `signedIn` stays null: it has no status command. `GET /api/term` takes `available` from the same answer, so it no longer looks on the engine's PATH only.

**Sentences.** A Claude Code tab, Chat and a Codex or Cursor tab that cannot start now answer the finder's sentence (what was looked in, the install command, "or give its path in Preferences"), not the fixed "is not installed" line. `claude_code.INSTALL` is still what Preferences shows.

**Not done.** Only Claude Code has a path in Preferences. `claudeBin` is part of the sealed agent choice (`agents.choice`, `agents.commit`), so adding `codexBin`, `cursorBin` and `antigravityBin` means changing what the seal signs and the Preferences pane; `setting()` answers None for the three, which leaves "your setting" out of their record.

**Tests changed.** Three tests in `tests/test_dock_contract.py` replaced `agent_programs.find`, which the status and the tab start no longer call; they replace `agent_lookup.find` with a record that found nothing, and the refused tab's sentence is the finder's.

**Seen.** Engine from `formdesign_engine.py` on its own port and data folder with stand-in `claude`, `codex`, `cursor-agent` and `agy` first on PATH and a stand-in shell: the status answered four programs as `runs` with `how: path`; a Claude Code, a Codex and a Cursor tab opened through `POST /api/term` and each started its stand-in once. `agents install --dry-run claude` and `./formdesign claude` (through `setup/claude_launch.py`) found and started the stand-in. Not run: Windows, macOS, a real agent program, a frozen engine.

---

## after v0.88.0 · a question is withdrawn when its caller hangs up; the app's own tabs use an entry named formdesign_tab; agents sync checks the shared dock folder (2026-11-19)

- refers-to: app/services/agents.py :: ask (the `gone` argument); app/routers/mcp.py :: call_tool (`gone`), mcp (passes `request.is_disconnected`); app/services/claude_code.py :: issue, argv; app/services/claude_chat.py :: _argv; app/services/agent_programs.py :: BLOCK, connect; ../setup/agents.py :: DOCK, DOCK_FOLDER, dock_problems, sync; tests/test_dock_manifest.py; tests/test_dock_contract.py; tests/test_window_key.py
- kind: fix, feat
- logged: after v0.88.0, no version yet · 2026-11-19

**The hang-up.** `ask` ended with the outcome `cancelled` only when its task was cancelled, and nothing cancels a route's task when the client closes the connection, so a question from a program that had gone stayed in every window for the full 300 seconds. Seen with the window ported to the shared dock: an agent whose HTTP client gave up after 3 seconds left its dialog on screen. `ask` now takes `gone`, an awaitable test the MCP route fills with `request.is_disconnected`; while the question waits it is asked every half second, and a true answer returns False with the outcome `cancelled`, which the existing `approvals` event carries to the windows. Only the wait is watched: a tool that is already running is never stopped by a disconnect, because a half-run command is worse than a finished one nobody reads. Callers with no connection (the Assistant panel, the stdio bridge, tests) pass nothing and wait as before, through the same `wait_for` line.

**The entry name.** The MCP entry the engine writes for its own Claude Code tab, for Chat, and for the Codex and Cursor tabs was `formdesign`, the same name `./formdesign agents install` writes for an outside agent. It is `formdesign_tab` now (`--allowedTools mcp__formdesign_tab`), so a config file that holds both says which is which, and a person's own `formdesign` entry in the agent folder no longer stops the tab from getting its entry: it stays beside it untouched. An entry named `formdesign_tab` that does not carry the token variable is somebody's own and is left alone, as `formdesign` was before. Not done: removing a `formdesign` entry an unreleased 0.88.0 engine wrote into the agent folder with the token variable; it stays as a second entry until the person deletes it.

**The folder check.** `setup/agents.py sync` and `sync --check` call `dock_problems()`: every file in `frontend/src/dock` must hash to what `MANIFEST.json` says, no file may be there that the manifest does not name, and no file may import from outside the folder. Each problem is printed with its path and the exit code is 1. The manifest file is never written here; it arrives with the folder from FormVis. `DOCK` in the agent manifest reads bottom and right, with the five tabs.

Removed lines, for the record: `"--allowedTools", "mcp__formdesign"` (twice), `{"mcpServers": {"formdesign": {...}}}` in `issue`, `[mcp_servers.formdesign]` and `data["mcpServers"]["formdesign"]` in `connect`, `DOCK = {"present": True, "positions": ["bottom"], "tabs": ["shell", "claude", "chat"]}`.

## v0.88.0 · the engine side of the shared dock's contract, added beside what the window uses today (2026-11-19)

- refers-to: app/services/agents.py :: OWN_TABS, OWN_NAMES, ANSWERS, ALWAYS_SCOPE, own_tab, identify, policy, ask, decide; app/routers/agents.py :: Decision, agents_decide, agents_programs; app/services/agent_programs.py; app/services/claude_code.py :: KINDS, TOKEN_VAR, issue_for, inapp_kind, revoke; app/services/pty.py :: Session.typed, notice, replay, tell, Terminals.create, restart, _exit; app/routers/terminal.py :: term_ws; tests/test_dock_contract.py
- kind: feat
- logged: v0.88.0 · 2026-11-19

The family is moving every app onto one dock module that talks to each engine through one contract (DOCK_SPEC_2 section D). This entry closes the engine-side gaps before the window is ported. Everything is additive: the present window sends and reads exactly what it did, and its requests were replayed against the changed engine (GET and POST `/api/term`, restart, DELETE, the terminal socket without `notices`, GET `/api/agents`, the policy, enabled and approvals posts with their present bodies, `/api/mcp/settings`, `/api/mcp/status`, `/api/claude/status`).

FormDesign's consent model is unchanged and is not flattened: a question is asked per risky step and per agent, there is no first-contact question and no app-wide Allowed, and the stored choice is a policy per agent name (allow, ask, deny) plus the master switch.

- **The question carries what a dialog needs.** The `{type: agents, what: approval}` event and each row of `approvals` in `GET /api/agents` gain `agent` (the client name the agent announced, the same value as `client`), `asked` (`run TOOL: it REASON`), `detail` (the arguments, at most 400 characters), `answers` (`deny`, `once`, `always`), `alwaysScope` (`agent`: Always covers the agent that asked and no other), `at`, `expiresAt` (epoch seconds) and `wait` (seconds). `id`, `client`, `tool` and `reason` stay.
- **Once was already the engine's meaning of Approve**: `{approve: true}` lets that one step run and the next risky step asks again. **Always** is new as one answer: `{approve: true, always: true}` sets the asking agent's policy to allow (sealed like any policy change, through `set_policy`) and approves the request in the dialog. Other requests that are waiting, the same agent's included, stay waiting: an answer never covers a question the person has not seen. `always` with `approve: false` is a 400, because a standing refusal is the Deny policy and is set where the person can see it. The answer now reads `{ok, always}`.
- **Withdrawal.** The `{what: approvals}` event that already followed every ended question now carries `id`, `withdrawn: true` and `outcome` (`approved`, `declined`, `expired`, `cancelled` when the asking call went away). The present window reloads its list on any agents event and ignores the new fields.
- **Blocked** already stopped every agent, the app's own tabs included (`call_tool` checks the master switch first). Nothing changed; a test now holds it for each own-tab kind.
- **Agent status in one call.** `GET /api/agents/programs` (window key, `?fresh=true` skips the one-minute cache) answers `claude`, `codex` and `cursor`, each `{installed, path, version, signedIn, install, label}`. `install` is always the bare command line. `signedIn` is true, false or null: for Claude Code it is true when an API key or OAuth token is in the engine's environment, otherwise what `claude auth status` reports as `loggedIn`; for Codex and Cursor it is null (the engine cannot tell without guessing at their files). Versions come from `--version`. Nothing calls it at engine start; `GET /api/term` and `GET /api/claude/status` are unchanged and do not run the sign-in check.
- **Codex and Cursor tabs are the app's own tabs.** `POST /api/term` with `preset: codex` or `cursor` used to start the bare program in the engine's folder with no token, so it reached `/mcp` as an outside agent. It now starts in the agent folder (the one Claude Code uses) through the login shell, with its own token in the child's environment as `FORMDESIGN_INAPP_TOKEN` beside `FORMDESIGN_MCP_URL`, never on a command line and never in a plain shell tab, revoked when the tab closes. A token knows its kind, so the tab is the client `Codex in FormDesign` or `Cursor in FormDesign` (default policy allow, changeable in Agent Connect like `Claude Code in FormDesign`; an outside client announcing one of those names is listed as unverified). So the program can send the token, the engine writes one entry named `formdesign` into `.codex/config.toml` (`env_http_headers` naming the variable) or `.cursor/mcp.json` (`${env:FORMDESIGN_INAPP_TOKEN}`) in the agent folder: mode 0600 when the engine creates the file, other entries kept, no token in the file. A `formdesign` entry the person wrote themselves in that folder (one that does not name the variable) is left exactly as it is, and that tab then reaches FormDesign the way the person set it up, as an outside agent; a file that cannot be read as its format is left alone too. The present window opens neither preset, so nothing it shows changes. Not verified with the real programs (neither is installed here): whether Codex reads a project `.codex/config.toml` and `env_http_headers` in the installed version, and whether `cursor-agent` expands `${env:...}` in headers.
- **The exit notice is typed for a listener that asks.** The terminal socket takes `notices=1` in its query. Such a listener gets a text frame `{type: hello, alive, kind}` first on every attach (and again after a restart), output as binary frames as before, and `{type: exit, code}` as a text frame when the program ends or when attaching to an ended tab; it does not get the printed "[... Restart runs it again]" line. Without the parameter the stream is byte for byte what it was, the printed line included, which the present window matches on. The line is kept beside the scrollback (`Session.notice`) so both kinds of listener replay correctly.

Verified by running the engine from source on ports 33501 and 33502 with a fresh data folder and a stand-in keyring, as an outside agent through `/mcp`, with stand-in `claude`, `codex` and `cursor-agent` scripts on the engine's PATH and without them; the time limit was shortened to 4 seconds in the launcher for the expiry run. The native core is not built on that machine, so an approved export passed the gate and then answered "the layout core is not running". The write-route walk counted 121 write routes before and after and passed both times.

---

## v0.88.0 · the skillset note says 394 engine commands, not 311 (2026-11-18)

- refers-to: .claude/skills/formdesign-skillset/SKILL.md; .agents/skills/formdesign-skillset/SKILL.md
- kind: docs
- logged: v0.88.0 · 2026-11-18

Recounted from source: 394 distinct ids in `cmd("id", ...)` registrations under `native/formdesign-engine/src` (a plain grep gives 394 lines and 394 distinct ids; `setup/line_counts.py --commands` prints 394; `backend/app/command_meta.json` has 394 keys). The skillset note is hand-written (sync only mirrors it), so the two places that said 311 were edited in `.claude/skills` and `setup/agents.py sync` mirrored the copy under `.agents/skills`. The wiki's "270 core commands" in Agents-and-MCP was corrected to 394 in the manifest commit.

---

## v0.88.0 · agents/manifest.json says what the app offers agents (2026-11-18)

- refers-to: setup/agents.py :: manifest, sync; app/services/agents.py :: GATED_TOOLS, gate_reason; agents/manifest.json; tests/test_agents_manifest.py
- kind: feat
- logged: v0.88.0 · 2026-11-18

The family spec (formadaptor, `spec/agent-manifest.schema.json`) reads one small file per app at each released tag. `./formdesign agents sync` now writes `agents/manifest.json` with the other generated files and `sync --check` exits 1 naming it when the committed file differs. Where each field comes from:

- `app`: `formdesign`, the file name of the registry entry in formcompiler `apps/` (constant `APP`; the one value the repository cannot derive).
- `mcp.tools`: the names in `routers/mcp.py :: TOOLS`, the list `tools/list` returns (38; compared with a running engine on port 29600, same names in the same order). The 41 layout tools that `use_tool` reaches are defined in the Rust core (`tools::GROUPS`) and are arguments of one MCP tool, not MCP tools, so the schema has no place for them and they are not listed.
- `mcp.read_only`: the tools whose `annotations.readOnlyHint` is true (16).
- `mcp.approval_gated`: the new `GATED_TOOLS` tuple in `services/agents.py`, the seven tools `gate_reason` can answer for (`publish_website`, `review`, `save_document`, `export_document`, `book`, `run_command`, `run_commands`). `gate_reason` now returns at once for any other name, so the tuple and the gate cannot disagree. These wait for Allow only when the client is set to Ask and only for the cases `gate_reason` names (a publish, a share, an overwrite, a command Undo cannot reverse); a tool in the list can still run without a prompt when its arguments are harmless. Not every non-read-only tool is gated (`set_slots`, `run_commands` on ordinary commands and `undo` run without asking).
- `mcp.transports`: `stdio` when `setup/mcp_stdio.py` exists, `http` when the router has a `/mcp` route.
- `skills`: the folders under `.claude/skills` in name order, with the directories under each `sub-skills/` (the harness has nine; the other two none).
- `dock`: declared as `DOCK` in `setup/agents.py`, not derived. The truth lives in the frontend: `frontend/src/app.ts` builds one `section.fd-dock` (terminal and agent dock) under the canvas, `frontend/src/styles/dock.css` gives it a top border and a row-resize handle, `frontend/src/features/terminal.ts` has the tabs: terminal presets `shell` and `claude` (ids from `backend/app/services/pty.py` presets) and the `chat` tab (`CHAT = 'chat'`). Position: bottom only; there is no setting to move it. Change `DOCK` when the dock changes.
- `extensions`: `null`. FormDesign has its own plug-in system (`.fdplugin`, `backend/app/services/plugins.py`, manifest without an `api` field), not the form.ext host contract.

Verified by running: sync wrote the file; `python3 -I scripts/manifest.py check agents/manifest.json --app formdesign` in formadaptor accepted it; `sync --check` exited 0; in a copy of the repository under /tmp, renaming one tool in `mcp.py` made `--check` exit 1 naming `agents/manifest.json` (and the regenerated `tools.md`). `tests/test_agents_manifest.py` runs the check and compares the file with `TOOLS`.

Documents that stated other numbers: the wiki said 29 MCP tools (Home and Agents-and-MCP) and eight harness sub-skills; both are hand-written and now say 38 tools (the group table lists all 38) and nine sub-skills (path-artist was missing). README already said 38.

---

## v0.88.0 · the use_tool description names the real number of layout tools (2026-11-19)

- refers-to: app/routers/mcp.py :: use_tool
- kind: fix
- logged: v0.88.0 · 2026-11-19

The `use_tool` description said 36 layout tools; `tools::GROUPS` in `native/formdesign-engine/src/tools/mod.rs` defines 41 (counted from the `t(...)` entries, 18 non-empty rail groups), and the rail draws all of them. The description now says 41. The skills' copies were not edited by hand: `setup/agents.py sync` regenerated the harness `references/tools.md` from the MCP catalogue and mirrored the skillset note ("36 tools" in the formdesign-engine row, corrected to 41 in `.claude/skills/formdesign-skillset/SKILL.md`) into `.agents/skills`; `sync --check` reports in step. The CHANGELOG line that says 36 is history and stays. The same skillset row still says "311 commands" where the engine registers 394; that number is a separate lead and was left.

## v0.88.0 · only the app window can change what agents may do, open a terminal or answer an approval (2026-11-19)

- refers-to: app/core/window_key.py; app/core/seal.py; app/main.py; app/routers/system.py (window/key, window/ticket); app/routers/terminal.py; app/routers/agents.py; app/routers/claude.py; app/routers/core_api.py :: ws; app/services/agents.py :: choice, commit; app/services/claude_code.py :: issue, revoke, is_inapp, save_prefs; app/services/pty.py; app/services/claude_chat.py; app/live_cli.py; formdesign_engine.py; .claude/skills/formdesign-template-creator/scripts/check_template.py
- kind: feat
- logged: v0.88.0 · 2026-11-19

The engine makes a random window key at start, keeps it in memory and compares it with `hmac.compare_digest`. In the packaged app the shell starts the engine with `FORMDESIGN_WINDOW_KEY_STDOUT=1`; the engine then prints one line, `formdesign-window-key: KEY`, flushed, before it prints its address, and the shell hands it to its own window only. From source nothing is printed and `POST /api/window/key` answers once per launch (a second claim answers 409 and `/api/capabilities` reports `secondWindowClaim`); with the variable set that route is 404. The page sends the key as `X-Formdesign-Window-Key`.

`WindowKeyGuard` (added once in `main.py`) refuses every request whose method is not GET, HEAD or OPTIONS unless its path is on `window_key.OPEN` or `OPEN_PATTERNS`: `/mcp` (outside agents, which go through consent), `/api/window/key`, `/api/agents/turn` (the UserPromptSubmit hook of Claude Code in this repository, which cannot hold a key and can only split undo steps) and the two reviewer comment routes under `/api/review/public/` (the published review page, which holds a per-share token and its own origin check). `tests/test_window_key_default.py` walks the OpenAPI write operations and fails when a new one answers without the key and is not on the list. Reads that return a secret or private content (`GET /api/term`, `GET /api/agents` with the approval ids, `/api/claude/status`, `/api/claude/chat`, `/api/claude/sessions`) need the key; `window_only` needs it as well as the window origin. `GET /api/claude/image/{name}` stays keyless because the page loads it as a picture and its names are random.

Sockets: `/api/ws` and `/api/term/{sid}/ws` accept a client only with a one-time ticket (`POST /api/window/ticket`, with the key, valid 30 seconds, spent by one connection). A socket without one is closed with 4403 before it is accepted, so it cannot hold the window seat that makes an approval prompt wait, receive approval ids or chat text, run an engine command as the window, or write to a terminal. `GET /api/term` no longer returns the static terminal token; the ticket replaces it.

The command line was a second caller of write routes (`POST /api/core/exec`, `POST /api/commands/{id}`, which also took `yes` to skip the Undo warning). `live_cli.py` now calls the `run_command` and `list_commands` MCP tools with the client name `formdesign-cli`, so it follows the stored choice (ask refuses in one line when no window is open, allow runs, deny refuses) and has no way to change it. `--yes` is accepted and ignored. `check_template.py` (both skill copies) uses `validate_template` and `save_template` the same way.

The in-app agent token: one per Claude Code tab and one per chat run, from `claude_code.issue()`, in a mode 0600 file under `AgentTokens/` in the data folder that `--mcp-config` names; the token is never on a command line or in a terminal's environment. The tab's session revokes it (file removed) when the tab closes, the chat run revokes it when the run ends, and the engine removes stale files and the old shared `claude-mcp.json` at start. `/api/claude/prefs` (the program that runs as Claude) is a write and needs the key.

The seal: `app/core/seal.py` keeps a random 32-byte key in the system keychain (`keyring`, service `FormDesign`, account `settings-seal`, imported lazily inside a try). `agents.json` carries a `seal`, an HMAC-SHA256 over `enabled`, `policies` and the `claudeBin` of `claude.json`, written only by window writes (`agents.commit`). When the seal is missing or wrong and the stored choice is looser than the default (a policy of allow for a client other than the in-app one, or a `claudeBin`), the engine acts as if those policies were ask and `claudeBin` were unset and reports `sealBroken` in `GET /api/agents`; the next window write signs the values in force. With no usable keychain the stored values stand and the seal reports `unavailable`. `keyring` was already a dependency (requirements, freeze script, NOTICE).

Verified by running the engine: the write sweep over all OpenAPI write operations with no key went from 8 refused of 119 to 116 refused of 121 (the five answers left are the named open routes); the key line printed once before the address in packaged mode and not at all from source; the bootstrap answered once; terminals and sockets refused without the key or ticket; the command line under ask, allow and deny; a stand-in keyring for the seal and an import that fails for the no-keychain path. The rest of the baseline failures need the layout core, which was not built here. The desktop shell (`src-tauri/src/main.rs`) starts the engine with the variable, reads the key line from the engine's output next to the address (waiting at most three seconds for it once the address is known, because output and log arrive on two pipes), and adds one initialization script that sets the page global only when `location.origin` is the engine's own address; it uses `initialization_script` as the pinned Tauri 2.12.1 declares it, and it could not be compiled in this environment.

---

## v0.85.6 · run_command and POST /api/commands/{id} run engine commands in the active document (2026-11-11)

- refers-to: app/services/commands.py :: run; app/routers/core_api.py :: routed_exec
- kind: fix
- logged: v0.85.6 · 2026-11-11

`commands.run` sent every engine command through `routed_exec`, which handles file.save, file.saveAs and file.open and ended with `documents.new(...)` for anything else, so the MCP `run_command` tool and `POST /api/commands/{id}` opened a new blank document for every engine command (`layout.pages.insert {count: 2}` left the active document as it was and added an untitled one). `run` now sends only the ids in `ROUTED` through `routed_exec` and every other engine command to the core's `exec`; `routed_exec` itself opens a document only for `file.new` and passes any other command to `core.exec`, so a future caller cannot repeat the mistake. Checked: tests/test_reported_fixes.py (REST and MCP insert two pages into the active document with the document count unchanged; `file.new` through /api/commands still opens a document); both REST and MCP tests fail on 0.85.5 with one more document and no new pages.

## v0.85.6 · Save to a folder that cannot be made answers 422 with the reason (2026-11-11)

- refers-to: app/engine/documents.py :: Documents.save
- kind: fix
- logged: v0.85.6 · 2026-11-11

`save` made the target's folder and wrote a .fdes with no handling, and the routes catch only CoreError, so Save or Save As to a path under a file, a read-only folder or a missing drive answered 500 (and save_document an unexplained error). An OSError from making the folder becomes CoreError "cannot save to PATH: the folder FOLDER cannot be made (reason)", and one from writing the .fdes "cannot save to PATH: reason"; /api/documents/save answers 422 with that text. Checked: tests/test_reported_fixes.py saves under a regular file and gets 422 "cannot save"; on 0.85.5 the same request raised NotADirectoryError.

## v0.85.6 · an MCP tools/call with a name that is not a string gets a JSON-RPC error (2026-11-11)

- refers-to: app/routers/mcp.py :: mcp (tools/call)
- kind: fix
- logged: v0.85.6 · 2026-11-11

`name in NAMES` raised TypeError for a list or object `name` (unhashable), so the request answered a bare 500. A name that is not a string now gets -32602 "`name` must be a tool name (a string)", an unknown name -32602 "No tool named ...", and `arguments` that are not an object -32602 naming `arguments` (before, that case said "No tool named" for a real tool). Checked: tests/test_reported_fixes.py with a list, an object, a number and null as the name, and a list as the arguments.

## v0.85.6 · PNG and JPEG export count pages from 1, as SVG does (2026-11-11)

- refers-to: app/engine/documents.py :: Documents.export, _page_index; app/cli.py :: make outputs; app/routers/mcp.py :: export_document description; .claude/skills/formdesign-harness/sub-skills/publisher/SUB-SKILL.md
- kind: fix
- logged: v0.85.6 · 2026-11-11

`options.page` was passed to the core's `page.png` as given, so PNG and JPEG counted from 0 while SVG (`file.exportSvg`) counts from 1 and refuses 0, and every other MCP tool (preview, look, show) counts from 1. `_page_index` now reads `page` as a page number from 1 (default 1) and answers CoreError, 422 on the route, for 0, a negative number or something that is not a number. The callers that counted from 0 change with it: the window's export dialog (frontend log), `formdesign make --out x.png` (`page: i + 1`), the export_document description ("options.page counts from 1") and the publisher sub-skill; `./formdesign agents sync` regenerated the harness tool reference. Checked: tests/test_reported_fixes.py (page 1 and page 2 give the core's page 0 and page 1 images, which differ; page 0 and "two" answer 422; SVG page 0 answers 422 "1-based"); on 0.85.5 page 1 gave the second page.

## v0.85.6 · the in-app token reaches Claude Code in a private file, not on its command line (2026-11-11)

- refers-to: app/services/claude_code.py :: MCP_FILE, mcp_config; app/services/claude_chat.py :: _run
- kind: security
- logged: v0.85.6 · 2026-11-11

`mcp_config` returned the MCP config JSON, header `x-formdesign-inapp` and the token included, and both launches (the terminal's `argv` and the Claude panel's `_argv`) passed it as the `--mcp-config` argument, so any local process, also another user's, could read the token from the process list and then call the engine as the in-app Claude Code, whose policy is Allow. The config is now written to `DATA_DIR/claude-mcp.json` with mode 0600 (a fresh `O_EXCL` file beside it, then `os.replace`, so the file is never readable by others even for a moment) and `--mcp-config` gets the path; the claude CLI reads `--mcp-config` from files or strings. The token is the same for the engine's whole run, so every launch writes the same content and a running Claude Code reading the file is never disturbed. A file that cannot be written raises ClaudeError, which the terminal shows as its error and the panel as "Claude Code could not run". Checked: tests/test_reported_fixes.py (no argv element of either launch contains the token; the file holds it, mode 0600); with claude 2.1.321, an empty HOME and a local listener, `claude -p --mcp-config FILE` sent the header from the file to the listener. Environment variable expansion in the config was not used.

## v0.85.5 · Claude chat keeps only the screenshots its messages still show (2026-11-10)

- refers-to: app/services/claude_chat.py :: _prune_images, _run (after the trim), reset
- kind: fix
- logged: v0.85.5 · 2026-11-10

Every `preview` or `look` result in the Claude panel is saved by `_save_image` as `DATA_DIR/Chat/<uuid>.<ext>`, and nothing ever removed one: trimming to `MAX_MESSAGES` and `reset()` dropped messages but left their files, so the folder grew without bound. `_prune_images` deletes the files there that no message in `STATE["messages"]` refers to (a tool part's `images`). It runs after each turn's trim, under `_lock`, and in `reset()` only when no turn is running, so a running turn's images stay until that turn ends and prunes. Checked in a scratch data folder: of five saved images with two referenced, the prune keeps exactly those two; reset while busy keeps them, reset when idle removes them.

## v0.85.5 · Claude chat history is found when the agent folder has non-ASCII letters (2026-11-10)

- refers-to: app/services/claude_chat.py :: _project_dir
- kind: fix
- logged: v0.85.5 · 2026-11-10

Claude Code names a project's history folder after the working folder with every character outside `A-Za-z0-9` replaced by `-`; `_project_dir` used `str.isalnum`, which keeps letters such as `é`, so with an agent folder like `C:\Users\José\FormDesign\Agent` the sessions list and `adopt()` looked in a folder that does not exist ("No Claude Code conversation was found"). Only ASCII letters and digits are kept now. Checked: that folder maps to `C--Users-Jos--FormDesign-Agent`; the existing `~/.claude/projects/-home-claude` here shows the same rule for an ASCII path. A real non-ASCII agent folder with a signed-in Claude Code was not tried.

## v0.85.5 · a prompt that starts with "-" reaches Claude Code as a prompt (2026-11-10)

- refers-to: app/services/claude_chat.py :: _argv; app/services/claude_code.py :: argv
- kind: fix
- logged: v0.85.5 · 2026-11-10

The Claude panel (`_argv`, prompt right after `-p`) and the terminal launch (`argv`, prompt last) passed the prompt as a bare argument, so "- make the headline bigger" or "--help" was parsed by the claude CLI as an option: the turn failed with "unknown option" or ran with that flag. Both now put every option first and end with `--` and the prompt. Checked with the installed claude CLI and an empty HOME: `claude -p "- make the headline bigger"` stops with "unknown option", `claude -p -- "- make the headline bigger"` gets past option parsing (to "Not logged in").

## v0.85.5 · text with a non-ASCII paragraph or character style name is placed (2026-11-10)

- refers-to: app/autolayout/tagged.py :: tagged_b64
- kind: fix
- logged: v0.85.5 · 2026-11-10

`tagged_b64` encoded the tagged text as ASCII. Body text is escaped to `<0x....>` by `_esc`, but `<ParaStyle:{style}>` and `<CharStyle:{cs}>` carry the style name raw, so a template style named `Überschrift` raised UnicodeEncodeError and save, validate and make with it answered 500. The text is now encoded as UTF-8. The core's reader (`native/formdesign-interchange/src/text.rs` :: `import` and `tagged`) decodes placed .txt bytes as UTF-8 and takes the style name as everything after `ParaStyle:` or `CharStyle:` up to the next `>`, with no `<0x....>` decoding there, so the raw UTF-8 name is the form it reads correctly. Passing the name through `_esc` (the review's suggestion) would have cut it at the `>` of the first escape. A style name containing `>` still cannot be expressed in this format. Checked: `tagged_b64` with `Überschrift` and `Betonung™` encodes and decodes back with the names intact. Not run through the layout core (not built here).

## v0.85.5 · bad input to open, pack edits, make, tabs and media answers 4xx, not 500 (2026-11-10)

- refers-to: app/engine/documents.py :: Documents.open_bytes; app/routers/intake.py :: update_pack; app/routers/make.py :: make; app/routers/documents.py :: activate, close; app/routers/motion.py :: media_set
- kind: fix
- logged: v0.85.5 · 2026-11-10

Client values reached code that raised outside the routes' error handling. `open_bytes` read a .fdes with no handling, so a file that is not a zip (BadZipFile) or has bad meta JSON answered 500 on open and upload; it now raises CoreError "<name> is not a readable FormDesign file", also when the meta is valid JSON but not an object. `update_pack` stored `images`, `options` and a `focal` unchecked, and `"focal": [0.5]` crashed the next make in `fill.focal_align` (`fx, fy = focal`); it now answers 422 unless `images` and `options` are objects and each focal is two numbers from 0 to 1 or null (null keeps the centred default). `make` (`int(variations)`, and `options` used as an object), `activate` and `close` (`int(index)`) and `media_set` (`int(id)`, `float(time)`) now answer 422 for values that are not numbers. Checked: `open_bytes` on "not a zip" and on zips with meta `{bad` and `[1]` raises that CoreError; with TestClient each bad value above answers 422 and a good focal 200.

## v0.85.5 · LibreOffice gets a well-formed profile URL on every system (2026-11-10)

- refers-to: app/services/layoutimport.py :: soffice
- kind: fix
- logged: v0.85.5 · 2026-11-10

`soffice` built `-env:UserInstallation=file://<path>` by hand: on Windows that is `file://C:\Users\...\profile`, which LibreOffice reads as host "C:", so a .pub, .qxp or .pmd conversion failed or fell back to the person's own profile (and failed while LibreOffice was open); on macOS and Linux a space in the path was not percent-encoded. The URL now comes from `prof.resolve().as_uri()` (`file:///C:/...`, percent-encoded), and on timeout the killed process is awaited (`proc.wait()`) so it is reaped. Checked: `as_uri` gives `file:///tmp/a%20b/w/profile` for a POSIX path with a space and `file:///C:/Users/Jos%C3%A9/AppData/profile` for a Windows path. LibreOffice is not installed here; not run on Windows.

## v0.85.5 · links found in contact and footer text keep their query strings (2026-11-10)

- refers-to: app/services/website.py :: Builder.autolink
- kind: fix
- logged: v0.85.5 · 2026-11-10

`autolink` runs on text that is already HTML-escaped and escaped the matched address again for the href, so `https://shop.example/buy?a=1&b=2` in a contact or footer block was published as `href="...a=1&amp;amp;b=2"`, which the browser follows as `a=1&amp;b=2`. The href is now unescaped (`html.unescape`) and then escaped once. Checked: the escaped text gives `href="https://shop.example/buy?a=1&amp;b=2"`, and a URL carrying `"><script>` stays escaped in the href.

## v0.85.5 · fixed-layout EPUB marks every animated page as scripted (2026-11-10)

- refers-to: app/services/mediaexport.py :: _scripted
- kind: fix
- logged: v0.85.5 · 2026-11-10

`_scripted` added `properties="scripted"` to a page's manifest item only while that string appeared nowhere in the OPF, so once `page1.xhtml` was marked, every later animated page was left out (epubcheck error; reading systems may not run the script there). The test now looks at the matched item alone: an item already scripted is left as it is, an item with other properties gets ` scripted` added inside them, any other item gets `properties="scripted"`. Checked on a four-page OPF: page1 and page2 are each marked once (page2 passed twice), page11 with `properties="svg"` becomes `svg scripted`, page3 is untouched. epubcheck was not run.

## v0.85.5 · images from different sources with the same name stay distinct (2026-11-10)

- refers-to: app/intake/images.py :: normalize, save_bytes; app/intake/pack.py :: Intake.add_image_bytes
- kind: fix
- logged: v0.85.5 · 2026-11-10

`normalize` wrote every converted image to `images/<stem>.png` (and, since the orientation fix, `<stem>-upright.*`), and pictures embedded in a .docx were saved as `images/<doc stem>-image<n>`, so a/photo.tif and b/photo.tif (or photo.bmp and photo.tif), or two same-named .docx files in different folders, all pointed at the last file written and the first picture was silently replaced in the layout. `save_bytes` also used `with_suffix`, so a document named `my.report.docx` saved its pictures as `my.png`. `normalize` now adds the first 8 hex digits of the SHA-1 of the source path to the stem, `add_image_bytes` adds the pack's running image number, and `save_bytes` appends the extension. `by_name` (how Markdown and HTML find an image by file name) still keys on the source name, so references are unchanged. Checked: two photo.tif files and two my.report.docx files with different pictures give four distinct image files with the right sizes.

## v0.85.5 · book operations run one at a time on the core's single book (2026-11-10)

- refers-to: app/services/books.py :: _lock, run, _run
- kind: fix
- logged: v0.85.5 · 2026-11-10

`run` opens the core's one temporary book (`book.new`), adds the chapters, runs its steps and closes it in separate core calls with awaits between them, so two runs at once (the Books panel's `info` while an agent paginates or exports, or two windows) interleaved: the second `book.new` replaced the first run's book midway, steps acted on the other run's chapters, and the first run's `finally: book.close` closed the other's book ("no book"). `run` now holds a module `asyncio.Lock` for the whole sequence; the body moved unchanged to `_run`. Checked with the core calls replaced by a fake single-book core that fails on a missing book: info, an export and info again started together all succeed, and the core sees three whole new-to-close sequences one after another.

## v0.85.5 · malformed agent, plug-in, package and book input gets an error message, not a 500 (2026-11-10)

- refers-to: app/services/agents.py :: identify, gate_reason; plugins.py :: check_manifest; workflow.py :: read_package; books.py :: load
- kind: fix
- logged: v0.85.5 · 2026-11-10

`gate_reason` runs before `call_tool`'s error handling and called `.get` on a page-delete step's `params` when they were a list, `len()` on `pages` when it was a number, and let the ValueError of a path with a NUL byte through (only OSError was caught, and the book branch caught nothing): HTTP 500. `identify` called `.get` on `_meta`, its clientInfo or `params.clientInfo` when they were strings. `check_manifest` called `.get` on `contributes` as a list and on `contributes.panel` as `true`, and iterated a numeric `menu`. `read_package` and `books.load` read fields of JSON that was not an object, and `load` took `int()` of any `styleSource`. Now: `gate_reason` gives no reason for arguments that are not an object, treats a page delete whose `pages` is not a list as one to approve ("deletes pages"), and catches ValueError with OSError in both path checks; `identify` ignores `_meta`, clientInfo and params that are not objects; `check_manifest` refuses `contributes` that is not an object or whose `commands` or `menu` is not a list, and reads `panel: true` as a panel titled with the plug-in's name; `read_package` and `load` refuse JSON that is not an object or whose `format` is not text, and `load` refuses a non-numeric `styleSource`, each with the module's own error. Checked: each malformed case above answers without raising or with PluginError, CoreError or BookError, and good input is still accepted.

## v0.85.5 · Edit Original opens only image, vector and PDF files (2026-11-10)

- refers-to: app/routers/versions.py :: EDITABLE, edit_original
- kind: fix
- logged: v0.85.5 · 2026-11-10

`edit_original` handed the linked file to `_open_with_system` (`os.startfile`, `open` or `xdg-open`) whatever it was, so a received .fdes or .idml whose link path pointed at an .exe, .bat or .lnk (a UNC share works on Windows) ran that program when the person chose Edit Original. It now answers 422 "This link is not an image" unless the link's extension, lowercased, is in `EDITABLE` (.png .jpg .jpeg .tif .tiff .psd .svg .pdf .ai .eps .gif .webp .heic .heif .avif .bmp). A macOS `.app` is a folder and was already refused by the `is_file` check. Checked with TestClient, `links.list` stubbed and the opener replaced: a link to calc.exe answers 422 and opens nothing; pic.JPG opens.

## v0.85.5 · counts --check reads only the MCP tool count (2026-11-10)

- refers-to: setup/line_counts.py :: main
- kind: fix
- logged: v0.85.5 · 2026-11-10

`(\d+) tools` also matched the README's "41 tools" heading for the drawing tools, so `./formdesign counts --check` always reported a mismatch with the 38 MCP tools and exited 1. The pattern is now `(?:server with|exposes) (\d+) tools`, the two sentences that state the MCP count. Checked: `setup/counts --check` exits 0; the old pattern reports the 41.

## v0.85.5 · Windows Node check and install --lite (2026-11-10)

- refers-to: build_app.bat (the Node check); setup/install_all.bat
- kind: fix
- logged: v0.85.5 · 2026-11-10

build_app.bat compared only the major version with 22, accepting 22.0 to 22.11 (Vite 8 needs `^20.19.0 || >=22.12.0` and failed later) and refusing 20.19+. It now runs `call node -e` with the expression build_app and doctor use (20.19+ on 20.x, 22.12+, or 23 and later). install_all.bat ignored the `--lite` that formdesign.bat passes and always rebuilt the core, so with no Rust the install stopped before the frontend; with `--lite` it now keeps a core already in `native\target\release` or `native\bin`, as setup/install_all does with fd_core. Checked: the expression on 20.18, 20.19, 21.5, 22.11, 22.12, 23.0. Not run on Windows.

## v0.85.5 · clean.bat --all removes each folder on its own (2026-11-10)

- refers-to: setup/clean.bat
- kind: fix
- logged: v0.85.5 · 2026-11-10

`if exist A rmdir A & if exist B rmdir B & ...` parses with everything after the first `if exist` as that if's command, so a missing `frontend\node_modules` skipped the venv and `native\target`; `native\bin`, removed by the bash clean, was never listed. The `--all` branch is now a block with one `if exist ... rmdir /s /q ...` line per folder, `native\bin` added. Not run on Windows.

## v0.85.5 · build_frontend.bat restores its caller's folder (2026-11-10)

- refers-to: setup/build_frontend.bat; setup/serve.bat
- kind: fix
- logged: v0.85.5 · 2026-11-10

build_frontend.bat had no setlocal, so its `cd /d ...\frontend` stayed in force for the caller. serve.bat calls it when `frontend\dist\index.html` is missing and then built `FORMDESIGN_DIST` from `%cd%` (frontend\frontend\dist), failed `cd backend` and printed "engine venv missing". A `setlocal` on line 2 makes the implicit endlocal at the end of the file restore the directory; ERRORLEVEL is not part of what endlocal restores, so `call ... || exit /b 1` callers still see a failed build. Not run on Windows.

## v0.85.5 · agents install codex writes valid TOML on Windows (2026-11-10)

- refers-to: setup/agents.py :: install_codex
- kind: fix
- logged: v0.85.5 · 2026-11-10

The block wrote `command = "{LAUNCH}"`, a TOML basic string, so a Windows path such as `C:\Users\ana\...` began a `\U` unicode escape and the user's whole config.toml no longer parsed. The value is now `json.dumps(LAUNCH, ensure_ascii=False)`: JSON string escapes are valid TOML, and a path with no backslash or quote is written exactly as before, so existing blocks still compare equal. Checked: tomllib reads back a Windows path, a non-ASCII path and a path with a quote unchanged.

## v0.85.5 · the MCP stdio bridge runs under Python 3.9 (2026-11-10)

- refers-to: setup/mcp_stdio.py :: forward
- kind: fix
- logged: v0.85.5 · 2026-11-10

`./formdesign mcp` runs `python3 setup/mcp_stdio.py` with whatever `python3` the client's PATH finds; for GUI clients on macOS that is often /usr/bin/python3 (3.9), which evaluates the `-> str | None` annotation at definition time and raised TypeError before the first message. `from __future__ import annotations` postpones every annotation; the rest of the file already parses as 3.9. Checked: `ast.parse(..., feature_version=(3, 9))` passes; ruff check shows only the findings the file had before.

## v0.85.5 · every window socket request gets an answer, also when it fails unexpectedly (2026-11-10)

- refers-to: app/routers/core_api.py :: ws, handle and the receive loop
- kind: fix
- logged: v0.85.5 · 2026-11-10

`handle` answered only CoreError. An exec routed to `documents.save` or `open` with an unwritable path (PermissionError) or a corrupt .fdes (BadZipFile), a core reply slower than 300 s (TimeoutError), or `params` that was not an object (AttributeError) ended the task silently, and the window's promise for that id never settled. A message that parsed as JSON but was not an object failed on `msg.get` the same way. `handle` now logs any other exception (`formdesign.ws`) and answers `{"id", "ok": false, "error": "ExcName: message"}`; the receive loop skips messages that are not objects. Cancellation is a BaseException and still ends the task when the socket closes. Checked with TestClient and `core.call` raising PermissionError: a list message is skipped, a `state` request answers the PermissionError, an exec with `params: "x"` answers the AttributeError.

## v0.85.5 · a Claude Code launch is quoted for the login shell that runs it (2026-11-10)

- refers-to: app/services/claude_code.py :: wrap
- kind: fix
- logged: v0.85.5 · 2026-11-10

`wrap` quoted the launch with `shlex.join` (POSIX sh quoting) and handed it to the person's login shell, fish included; inside single quotes fish reads `\'` and `\\` as escapes, so a prompt or context with a backslash before a quote, or ending in a backslash, was altered, failed to launch, or closed the quoting early. tcsh and other non-POSIX shells got the same POSIX string. `wrap` now quotes for fish by fish's rule (each argument in single quotes with `\` and `'` escaped), keeps `shlex.join` for bash, zsh, sh, dash and ksh, and runs any other shell's launch through `/bin/sh -l -c`. Checked with SHELL set to bash, fish and tcsh on arguments holding a quote, backslashes, a trailing backslash, `$HOME` and a newline: bash and `/bin/sh` print each argument back unchanged; the fish line was read against fish's documented quoting (fish is not installed here).

## v0.85.5 · a thumbnail that fails to build leaves no document open in the auxiliary core (2026-11-10)

- refers-to: app/templates/registry.py :: thumbnail
- kind: fix
- logged: v0.85.5 · 2026-11-10

`thumbnail` called `build` before the `try` whose `finally` sends `docs.close`, so a user template that built partway (a sample image fill or a thread that failed with CoreError) left its document open in the aux core. Failed thumbnails are not cached, so every gallery request added another document: memory grew, and later preview and check calls ran with stale documents underneath. `build` now runs inside the `try`, and the close ignores a CoreError (as `check_spec`'s does, for a build that failed before any document existed) so the caller still gets the build's error. Checked with a stubbed core and a failing build, three calls: each raises the build error and each is followed by `docs.close`.

## v0.85.5 · a video's poster file is used only when it is a real image (2026-11-10)

- refers-to: app/services/motion.py :: poster_bytes
- kind: fix
- logged: v0.85.5 · 2026-11-10

`poster_bytes` copied whatever file the document's motion metadata named as a video's poster (`{"poster": "file", "file": ...}`) into HTML and EPUB exports and published sites (`mediaexport.gather`, `website.Builder.image`), so a .fdes from someone else naming `~/.ssh/id_rsa` put that file's bytes into the output as `<name>-poster.jpg`. The file is now used only when its suffix is .jpg, .jpeg, .png or .webp and Pillow opens and verifies it; otherwise the poster falls back to the frame taken from the video, as it already did for a missing file. Checked with the frame grab stubbed: a real PNG is used; a text file named `key` or `key.jpg` and a missing file give the video frame.

## v0.85.5 · only the window installs, enables and removes plug-ins (2026-11-10)

- refers-to: app/routers/plugins.py :: catalogue_url, stage, stage_upload, install, enabled, uninstall
- kind: fix
- logged: v0.85.5 · 2026-11-10

These routes had no origin check, so any local process (an outside agent's curl included) could `POST /api/plugins/stage {"path": ...}` and then `/api/plugins/install {"stage": id, "consent": true}` with no Origin: the plug-in was installed and enabled with the permissions its manifest asked for, and the person never saw the consent dialog; its tool calls then ran as `plugin:<id>` under Agent Connect. FB-045 closed the same hole for agent policy. The six routes now call `window_only` first. Only `frontend/src/features/plugins.ts` calls them, and a browser always sends Origin on a POST, so the window is unaffected; the listing, the entry script and a running plug-in's `call` and `fetch` routes stay as they were. Checked with TestClient: no Origin gives 403 on all six; the engine's own origin and the dev window get the route's usual answer.

## v0.85.5 · PDF-as-layout, DXF and PDF comment imports and the Claude Code probe run off the event loop (2026-11-10)

- refers-to: app/services/layoutimport.py :: import_pdf, its read helper; dxfimport.py :: import_dxf; pdfcomments.py :: import_comments, _quote_pdf; pty.py :: Terminals.create
- kind: fix
- logged: v0.85.5 · 2026-11-10

These async functions did CPU and subprocess work inline: `import_pdf` read and rendered every page with pdfium and built the backdrop copy, `import_dxf` ran the whole `build`, `import_comments` read every annotation with pypdf and quoted marked text with pdfium, and `Terminals.create` ran `claude_code.info` (login-shell and `--version` probes with 15 s and 10 s timeouts). While a 300-page PDF or a large DXF imported, or a probe waited, the window socket, MCP calls, approvals and terminal output stopped. That work now runs in `asyncio.to_thread`: `import_pdf`'s open, page loop, close and `strip_pdf` as one nested `read()`; `build`; `read_annotations` and each `_quote_pdf`; the probe in `create`. `read()` and `_quote_pdf` hold `pdfread._lock`, because pdfium must never run in two threads at once and pdfread already runs it in worker threads (MCP and intake); the other direct pdfium users (`pdfpost`, `layoutimport`'s page count at the LibreOffice route) do not take it yet. The core calls after the work (`emit`, `layout`, notes) stay on the loop. Checked with `emit` stubbed: a 30-page PDF and a 2,000-line DXF import while a 10 ms ticker runs, the longest loop gap 0.026 s, reports of 30 and 1 pages; `read_annotations` and `_quote_pdf` in threads read a highlight back. Left as they were: `claude_chat.send` (synchronous, called by its router) and the `/api/claude` and `GET /api/term` routes still probe on the loop.

## v0.85.5 · one-column CSV files are read (2026-11-10)

- refers-to: app/intake/office.py :: read_sheet
- kind: fix
- logged: v0.85.5 · 2026-11-10

`csv.Sniffer().sniff` cannot find a delimiter in a one-column file (a guest list, a price column) and raises csv.Error, so the whole table was lost and the pack warned "could not be read (Error: Could not determine delimiter)". `read_sheet` now falls back to `csv.excel` (comma) when sniffing fails, which reads one value per row. Checked: `name`, `Alice`, `Bob` as guests.csv gives the table `guests` with 3 rows and no warning.

## v0.85.5 · a bad or empty zip becomes a warning, not a failed intake (2026-11-10)

- refers-to: app/intake/pack.py :: Intake.expand
- kind: fix
- logged: v0.85.5 · 2026-11-10

`ingest` turns a file it cannot read into a warning, but `expand` runs before that loop and opened each .zip with no handling: a corrupt archive (BadZipFile), an encrypted member (RuntimeError) or a zip that holds only folders or skipped members (its folder is never made, so `iterdir` raised FileNotFoundError) made `/api/intake` and `/api/intake/paths` answer 500 and dropped every other file in the upload. The zip branch now catches `zipfile.BadZipFile`, OSError and RuntimeError into a "not a readable zip" warning and lists the extracted folder only when it exists; members already extracted before an error are still read. Checked: ingest of a corrupt zip, an empty zip, a folder-only zip, a .md and a CSV gives the article, the table and one warning.

## v0.85.5 · a wrong-shaped template spec answers problems instead of a 500 (2026-11-10)

- refers-to: app/templates/spec.py :: problems
- kind: fix
- logged: v0.85.5 · 2026-11-10

FB-048 checked the shapes of `page`, `pages`, `parents` and `flow`, but not what they hold: `"parents": {"A": {"items": []}}` (a natural mistake, parents are lists), `"flow": {"body": "x"}`, `"pages": [{"items": "abc"}]` or `[{"items": [1]}]`, and `"styles": "x"` still raised AttributeError, so `POST /api/templates/validate` and save answered 500 and the MCP tools failed outside their handling. `problems` now also reports a parent that is not a list, a flow that is not an object (or whose `page` is not one), `styles` or `styles.paragraph` that is not an object, and then any `items` list (parents, pages, flow pages) that is not a list of objects, returning before it reads inside them. Checked: each of those specs returns one shape problem; the 71 shipped templates still return none.

## v0.85.5 · phone photos are measured and placed upright (2026-11-10)

- refers-to: app/intake/images.py :: normalize
- kind: fix
- logged: v0.85.5 · 2026-11-10

Phone cameras store portrait photos as landscape pixels with EXIF Orientation 6 or 8, and neither the backend nor the core read that tag: `describe` reported landscape width, height and orientation, `assign_images` matched the photo to landscape frames, and the core placed the raw pixels, turned 90 degrees in the layout and the export. `normalize` now reads tag 0x0112; when it asks for a turn (any value but 0 or 1) it writes `ImageOps.exif_transpose` of the image to `<stem>-upright.jpg` (quality 95) for a JPEG or `<stem>-upright.png` otherwise, and returns that path, so `describe` measures and the core places the upright copy (the tag is dropped from it, so nothing turns it twice). The `-upright` name keeps the copy from landing on the source when the source is already in the pack's images folder (images saved out of a .docx). Checked: a 400x300 JPEG with Orientation 6 and a PNG with Orientation 8 come back 300x400 portrait with no tag; a plain JPEG is returned unchanged.

## v0.85.5 · a long paste reaches the terminal whole and the socket stays up (2026-11-10)

- refers-to: app/services/pty.py :: Session.out, write, _flush, drop_pending; Terminals.restart, _exit, close
- kind: fix
- logged: v0.85.5 · 2026-11-10

`Session.write` did one `os.write` on the pty master, which `_start` makes non-blocking, and ignored the count: a paste past the pty buffer (about 12 KB on Linux; a 200,000-byte write returned 11,776) lost the rest silently, and the next keystroke raised BlockingIOError, which `routers/terminal.py` does not catch, so the socket handler died and the terminal disconnected. `Terminals.reuse` writes a long prompt the same way. `write` now appends to `out` and `_flush` writes what the pty takes; on BlockingIOError it registers `loop.add_writer(fd, _flush)` and removes the writer once `out` is empty, and any other OSError (the child is gone) drops the rest. `drop_pending` clears `out` and the writer before the fd is closed in `restart`, `_exit` and `close`, so no writer outlives its fd. The Windows path (winpty) is unchanged. Checked with a pty running `stty raw -echo; sleep 1; cat > file`: a 200,000-byte write and a 10-byte write right after it raise nothing and the file ends at 200,010 bytes. Not run on Windows.

## v0.85.5 · intake and PDF reading by agents no longer freeze the engine (2026-11-10)

- refers-to: app/routers/mcp.py :: _run, intake, read_pdf and pdf_page_image branches; app/routers/make.py :: make_quick
- kind: fix
- logged: v0.85.5 · 2026-11-10

The MCP `intake` tool (`P.ingest`, `R.rank`), `read_pdf` and `pdf_page_image` (`pdfread.info`, `search`, `page_text`, `structure`, `render`) and REST `/api/make/quick` (`pack_mod.ingest`) ran synchronous work (pdfium, python-docx, the per-pixel focal point loop) directly in async handlers, so a large intake stopped every other request for seconds to minutes: the window socket, other agents and the autosave timer. They now go through `asyncio.to_thread`, as REST `/api/intake` and `/api/intake/paths` already did. `pdfread` holds its own `threading.Lock` around every pdfium use, which is what makes the worker threads safe; `R.rank` only reads the template cache. Checked with TestClient: MCP intake of a .md file, `read_pdf` in all four modes and `pdf_page_image` on a one-page PDF answer as before. Not measured: `/api/health` latency during a large intake.

## v0.85.5 · review comments posted at the same time all stay, each with its own id (2026-11-10)

- refers-to: app/services/review.py :: _locks; Reviews.post, reply, resolve, remove (and _post, _reply, _resolve, _remove)
- kind: fix
- logged: v0.85.5 · 2026-11-10

The router loads `Reviews/{token}.json` once per request and hands that copy to `post`, `reply`, `resolve` or `remove`, which change it and save it after awaiting note work in the document (several core calls). Two reviewers posting together, or a post during the owner's reply, each saved their own copy: the later save dropped the other comment, both took the same `rec["next"]` id, and the lost comment's Note stayed in the document. Each of the four now holds a per-token `asyncio.Lock` (`_locks`), reads the record fresh inside it (falling back to the caller's copy if the file is gone), and changes and saves that; the bodies moved unchanged to `_post`, `_reply`, `_resolve` and `_remove`. Checked with note placement replaced by a 50 ms sleep: two posts from stale copies run together keep both comments, ids 1 and 2; a reply and a resolve run together both land; remove still works.

## v0.85.5 · a failing tool or a malformed MCP request gets a JSON-RPC answer (2026-11-10)

- refers-to: app/routers/mcp.py :: log, call_tool, mcp
- kind: fix
- logged: v0.85.5 · 2026-11-10

`call_tool` caught only CoreError, ValueError, KeyError, TypeError and OSError, so `set_slots {"values": ["a"]}` (AttributeError in `slots.set_slots`), a template spec with wrong-shaped parents or items, or a corrupt zip in intake (BadZipFile) escaped the route: the client got a bare 500 with no `id`, which most MCP clients report as a transport failure, and `A.record` was skipped. A top-level JSON-RPC body that was a string or a number, or `params` that was not an object, failed on `msg.get` the same way. `call_tool` now ends with a catch-all that logs the traceback (`formdesign.mcp`) and returns `ExcName: message` as an isError result; `/mcp` answers 400 with -32600 "Invalid request" when the message or its `params` is not an object, and treats a `_meta` that is not an object as empty. `A.identify` (services, outside this fix) still reads `params["_meta"]` itself. Checked with TestClient: `"hi"`, `5` and `params: "x"` answer -32600; a tool whose `_run` raises AttributeError answers isError with the message.

## v0.85.5 · names without Latin letters get their own file (2026-11-10)

- refers-to: app/services/queries.py :: slug, _file; profiles.py :: slug, _file; userprefs.py :: slug, _file; libraries.py :: slug, _path
- kind: fix
- logged: v0.85.5 · 2026-11-10

Each `slug()` kept only `a-z` and `0-9`, so every name without Latin letters fell back to one file name (`query`, `profile`, `untitled`, `library`): a second Cyrillic, Greek or CJK query, profile or workspace silently replaced the first, `delete` removed whichever was there, and a second such library could not be created ("already exists") while `_load` of either opened the same file. When nothing Latin is left, `slug()` now appends the first 8 hex digits of the SHA-1 of the stripped, lower-cased name to the fallback word (`query-1a2b3c4d`); names with Latin letters or digits keep their old file names, so nothing saved before moves. A file an earlier version saved under the bare fallback name is still found for its own name: `_file` (and `_path` in libraries) returns it when the hashed file does not exist and the old file's stored name matches, so it can be saved over, deleted or opened. Checked in a scratch data folder that held an old `query.json` and `library.fdlib`: two Cyrillic queries, two CJK profiles, two Cyrillic workspaces and two Cyrillic libraries get separate files and list back, the old query is updated and deleted by its name, and the old library still opens.

## v0.85.5 · downloads with non-Latin names arrive instead of answering 500 (2026-11-10)

- refers-to: app/routers/documents.py :: attachment, export; app/routers/books.py :: export; app/routers/workflow.py :: export_assignment, return_assignment
- kind: fix
- logged: v0.85.5 · 2026-11-10

These four downloads put the file name raw into `Content-Disposition: attachment; filename="..."`, and Starlette encodes headers as Latin-1, so a document titled `東京メニュー` (or a book or assignment with such a name; the workflow names keep Unicode letters because `str.isalnum` is Unicode-aware) exported fully and then failed with UnicodeEncodeError: a 500 and no file. A `"` in a title also broke the quoting. `attachment(name)` builds the RFC 6266 form, an ASCII `filename` fallback (non-ASCII as `?`, quotes, backslashes and control characters as `_`) plus `filename*=UTF-8''` with the percent-encoded name, which browsers and WebView2 prefer. Checked: the header for `Café 東京.pdf`, a plain name, and one with a quote and a backslash builds a Response. Not run through the window.

## v0.85.5 · an engine on a fallback port tells everyone its real port (2026-11-10)

- refers-to: formdesign_engine.py :: spare, main; app/routers/system.py :: capabilities (mcp); app/routers/mcp.py :: status
- kind: fix
- logged: v0.85.5 · 2026-11-10

When 8196 was busy at desktop launch (a dev engine or another copy running), `main` passed port 0 to uvicorn, which picked a port that the Tauri shell read from the log and loaded, but `FORMDESIGN_PORT` and `config.PORT` stayed 8196. `FORMDESIGN_ENGINE_URL` in the in-app terminal, the MCP endpoint written by Agent Connect installs and the review and publish links handed to agents all pointed at the other engine. `main` now picks the spare port itself (`spare` binds port 0 and reads the number back), sets `FORMDESIGN_PORT` before `app.main` (and so `config`) is imported, and passes the same port to uvicorn; the uvicorn startup line the shell reads is unchanged. Capabilities and `/api/mcp/status` report `config.PORT` in place of a literal 8196. Between `spare` closing its socket and uvicorn binding, another process could take the port; uvicorn would then fail to start, as it would for any bind failure. Checked with the wanted port held and `uvicorn.run` stubbed: the port passed, `FORMDESIGN_PORT`, `config.PORT` and the status endpoint agree. Not run in the desktop app.

## v0.85.5 · libraries, profiles, queries, workspaces and review sites save non-Latin names on Windows (2026-11-10)

- refers-to: app/services/libraries.py :: _save; profiles.py :: save; queries.py :: save; userprefs.py :: save; review.py :: Reviews.share, the five site files
- kind: fix
- logged: v0.85.5 · 2026-11-10

These saves wrote `json.dumps(..., ensure_ascii=False)` through `write_text` with no encoding, and Python on Windows (3.12 to 3.14, no `PYTHONUTF8` anywhere in the tree) writes text in the ANSI code page, so a Greek, Cyrillic or CJK name or snippet raised UnicodeEncodeError after `write_text` had already truncated the file: a library lost every item, and profiles, queries and workspaces answered 500. The review site's `index.html` declares utf-8 but was written in the code page (mojibake for accented titles, 500 for CJK). The saves now pass `encoding="utf-8"` and drop `ensure_ascii=False`, so the JSON is plain ASCII with `\u` escapes; that saves on any code page, and files earlier versions wrote in the Windows code page still load because the reads are left as they were (an explicit utf-8 read would refuse those). A library is written to `<name>.tmp` and moved into place with `os.replace`, as `Reviews.save` already did. The five review-site files are written as UTF-8. Checked under `LC_ALL=C` with `-X utf8=0` (default encoding ASCII): a library item in Greek, a Cyrillic query, a Japanese profile and an accented workspace name all save and list back intact. Not run on Windows.

## v0.85.5 · save_document asks before overwriting the file it will really write (2026-11-10)

- refers-to: app/engine/documents.py :: Documents.save_target, Documents.save; app/routers/mcp.py :: call_tool
- kind: fix
- logged: v0.85.5 · 2026-11-10

`gate_reason` checks whether the `path` argument exists, but `Documents.save` changed any extension other than `.fdoc` and `.idml` to `.fdes`, and with no path on a never-saved document wrote `PROJECTS_DIR/<title>.fdes`; both were decided after the gate. So `save_document {"path": "/x/Report"}` (or `Report.pdf`) with `/x/Report.fdes` present, or a `make_layout` document titled like an existing project, overwrote the file without asking a client set to Ask. `save_target` now makes that decision, `save` uses it, and `call_tool` passes the target to `gate_reason` (in place of the raw path) for `save_document` when a path is given or the document has no file yet; a plain save of an already-saved document stays ungated. If the target cannot be worked out (no core, a relative path) the gate sees the original arguments and the save itself fails as before. Checked with `documents` and `core.state` stubbed: the gate sees `Projects/Report.fdes`, `/x/Report.fdes` for `/x/Report` and `/x/Report.pdf`, and nothing for a saved document.

## v0.85.5 · an uploaded file name cannot leave the pack folder (2026-11-10)

- refers-to: app/routers/intake.py :: intake_upload
- kind: fix
- logged: v0.85.5 · 2026-11-10

`intake_upload` passed each part of a multipart file name through `_safe_name`, which keeps `.` and `..`, so a name like `../../../../home/u/.bashrc` (any local process can send one; folder uploads with relative paths take the same branch) resolved outside `INTAKE_DIR/<pack>/files` and the bytes overwrote that file. Empty, `.` and `..` parts are now dropped before joining, and the resolved target must have the pack's `files` folder among its parents, else 400. A part like ` .. ` still becomes `..` after `_safe_name` strips it; the containment check is what holds there. Checked with TestClient: uploads named `../../evil.txt`, `a/../b.md`, `..` and `sub/ .. /x.md` all land inside the pack folder.

## v0.85.5 · a website export never deletes files it did not write (2026-11-10)

- refers-to: app/services/website.py :: SITE_MARKER, write_dir, _only_export_files, export
- kind: fix
- logged: v0.85.5 · 2026-11-10

`export` refused a non-empty folder only when it had no `index.html`, taking "has index.html" to mean "an earlier FormDesign export", and `write_dir` replaces the whole target (rename to `.<name>.old`, then `rmtree`), so exporting into the person's own site folder deleted its `.git`, images and other pages. `write_dir` now also writes `.formdesign-site`, the list of paths it wrote (published sites get it too, harmlessly). `export` goes ahead in a non-empty folder only when that list is there and every entry in the folder is on it, or is a folder that holds listed files; otherwise it refuses and names the choices. A folder exported by an earlier version has no list, so a re-export there asks once for an empty folder. Checked with `write_dir` into a scratch folder: the check passes after an export and a re-export, and fails with an added notes.txt, an extra file in assets, an empty `.git`, or a hand-made folder with index.html and notes.txt. A full export through the layout core was not run.

## v0.85.5 · published sites and placed assets run sandboxed, away from the engine (2026-11-10)

- refers-to: app/routers/website.py :: SANDBOX, _SITE_HEADERS, serve; app/routers/core_api.py :: asset_bytes; app/core/local_guard.py :: LocalGuard._published_site
- kind: fix
- logged: v0.85.5 · 2026-11-10

Published sites (`/sites/<slug>/`) and placed files from `/api/core/asset` were served on the engine's own origin, which LocalGuard, `window_only` and the terminal guard trust as the window, so script in a published page (document text that broke out of a page's markup, see the JSON-LD entry) or an HTML or SVG asset opened directly could POST `/api/term`, set agent policy and write files. Both now send `Content-Security-Policy: sandbox` (sites add `allow-scripts allow-popups allow-forms`; assets get bare `sandbox`), so the page has an opaque origin and its fetches carry `Origin: null`, which LocalGuard refuses. A sandboxed page's own loads (its CSS, images, fonts, links between its pages) arrive as `Sec-Fetch-Site: cross-site` with no Origin or with `Origin: null`, which FB-046 refuses, so `_published_site` lets exactly those through for GET and HEAD under `/sites/` on a loopback Host; everything else is unchanged. Site responses carry `Access-Control-Allow-Origin: *` because `@font-face` loads are CORS requests from the opaque origin; a foreign Origin still gets 403 before it could read anything. The export writes only relative URLs (`assets/site.css`, `fonts/...`, page images, `index.html`), all under `/sites/<slug>/`. Checked with TestClient: the site page and its CSS answer 200 with the header under `Origin: null` and cross-site; `/api/term` and `/api/health` with `Origin: null`, a cross-site `/api/term`, a POST to `/sites/` and a foreign Origin on `/sites/` answer 403; `tests/test_f1_guard.py` passes. Not run in a real browser.

## v0.85.5 · a plug-in's fetch checks every redirect hop against its network list (2026-11-10)

- refers-to: app/services/plugins.py :: _CheckedRedirects, _fetch, fetch
- kind: fix
- logged: v0.85.5 · 2026-11-10

`fetch` checked only the first URL against the plug-in's declared `network` hosts, and `_fetch` opened it with urllib's default opener, which follows a redirect to any http or https host; an allowed host answering `302 Location: http://127.0.0.1:8196/api/...` (or a LAN address) let a plug-in read the engine's routes, the terminal token included, or other local services. `_fetch` now takes an optional `check`; with one it opens through `_CheckedRedirects`, which calls the check on each new URL before following it, and `fetch` passes `allowed_fetch` for the plug-in, so a hop to an undeclared host or to plain http raises PluginError (the route answers 502). Catalogue and download fetches pass no check and still follow redirects (release downloads usually redirect to a CDN). Checked with a local server answering 302 to another host: the hop is refused with PluginError, and followed when the check allows it. An https fetch through an installed plug-in was not run.

## v0.85.5 · document text stays inside a published page's JSON-LD block (2026-11-10)

- refers-to: app/services/website.py :: Builder.jsonld
- kind: fix
- logged: v0.85.5 · 2026-11-10

`jsonld` wrote headline, description and author with `json.dumps`, which leaves `</script>` as it is, so an article title, dek or byline holding `</script><script>...</script>` (an imported file, a template, a package from someone else) ended the `application/ld+json` block in a published page and the rest ran as script on the engine's own origin, with `/api` in reach. It now uses `motion.safe_json`, which escapes `<`, `>` and `&` as `\u` escapes and, since its output is ASCII, the line separators U+2028 and U+2029; JSON-LD readers get the same strings back. Checked: safe_json of a headline with `</script><script>`, `&`, U+2028 and an accented letter holds no `<`, `>` or `&`, and json.loads returns the original. A full publish was not run (no layout core here).

## v0.85.5 · run_commands asks for approval wherever run_command does (2026-11-10)

- refers-to: app/services/agents.py :: gate_reason, the run_commands branch
- kind: fix
- logged: v0.85.5 · 2026-11-10

The run_commands branch checked each step only against `GATED_COMMANDS` (package and print) and the several-pages delete, never against `commands.risky` or command_meta's `risky` flag, which the run_command branch uses. A client on Ask could send `file.saveAs` or `file.exportPdf` over an existing file, `file.revert`, `file.close`, `layer.delete` or `book.export` in a batch and run it with no approval. Each step now gets the same risky check as run_command; `layout.pages.delete` keeps its own rule (approval only for more than one page), as CLAUDE.md describes. Checked: gate_reason gives a reason for file.saveAs, file.exportPdf, layer.delete, file.print and a two-page delete, and none for text.insert or a one-page delete.

## v0.85.5 · a template is saved only inside the template library (2026-11-10)

- refers-to: app/routers/mcp.py :: _run, save_template branch; app/templates/registry.py :: user_path; app/routers/templates.py :: save_template
- kind: fix
- logged: v0.85.5 · 2026-11-10

The MCP `save_template` tool never checked the template id, and `user_path` joined it raw, so `{"id": "../../../.claude", ...}` wrote the spec (extra top-level keys kept) over `~/.claude.json`, and any `*.json` the user can write was reachable. Both the tool and REST `POST /api/templates` also took `_file` and `_user` from the posted spec, which point `user_path` at any path. The tool now refuses ids that fail the REST route's `ID` rule, and `user_path` resolves its target and raises ValueError unless `TEMPLATES_USER_DIR` is among its parents (a tool error over MCP, 422 over REST). Checked: `user_path` refuses `../../x` and a spec with `_user`/`_file` set to `/tmp/x.json`; `tools/call save_template` with id `../../x` answers isError.

## v0.85.5 · only the in-app token makes a client the in-app Claude Code (2026-11-10)

- refers-to: app/services/agents.py :: identify
- kind: fix
- logged: v0.85.5 · 2026-11-10

`identify` named a client from its own `clientInfo` or User-Agent, and `policy()` defaults "Claude Code in FormDesign" to Allow, so any MCP client that sent that name without the `x-formdesign-inapp` token skipped every approval; the names "assistant" and "plugin:<id>" let a client borrow the built-in assistant's or a plug-in's policy the same way. Without the token, such a name now gets " (unverified)" added, so the client has its own policy (Ask by default). Checked: identify with those names gives "... (unverified)" and policy ask; with the token header it gives the in-app name and allow.

## v0.85.2 · formdesign-core links the C runtime statically on Windows (2026-10-31)

- refers-to: setup/install_core.bat :: the cargo build line

`setup/install_core.bat` builds `formdesign-core.exe`, the layout core sidecar, with plain `cargo build`, and Rust's MSVC target links the Visual C++ runtime (`vcruntime140.dll`) dynamically by default, so on a Windows PC without the Visual C++ Redistributable the core would not start. The script now adds `-C target-feature=+crt-static` to `RUSTFLAGS` for that build; its `setlocal` keeps the flag from reaching anything else. The Tauri shell is not affected: `tauri build` already links its runtime statically through tauri-build's `static_vcruntime`. Not run on Windows here; `dumpbin /dependents formdesign-core.exe` on a build should no longer list VCRUNTIME140.dll.

## v0.85.2 · .js, .mjs and .css keep their types on Windows (2026-10-31)

- refers-to: app/main.py :: the three mimetypes.add_type calls after the last import

Python's `mimetypes` takes file types from the Windows registry (`HKEY_CLASSES_ROOT\.js`, value `Content Type`) over its own table, and some installers and editors set `.js` to `text/plain`. On those PCs the engine served the built window's scripts as `text/plain`, WebView2 refused every module script under strict MIME checking, and the desktop window stayed blank; macOS, Linux, dev mode (Vite serves the page) and Windows PCs with the default value never showed it. The three calls pin `.js` and `.mjs` to `text/javascript` and `.css` to `text/css`, which covers `StaticFiles`, `FileResponse` and any direct `guess_type`. They sit after the last import, not above the imports: a module that re-reads the registry while importing cannot undo them, and no import follows a statement (E402). They look redundant off Windows; keep them. Repro on a Windows PC: `reg add "HKCU\Software\Classes\.js" /v "Content Type" /d "text/plain" /f`, then launch the rebuilt app; restore with `/d "text/javascript"`. Checked here: with the table poisoned to `text/plain` for js, mjs and css through `mimetypes.init(files=...)`, the three calls return `text/javascript`, `text/javascript` and `text/css`; `py_compile` passes. Not yet run on a Windows PC.

## v0.85.1 · Windows desktop build exit status (2026-10-30)

- `setup/desktop_build.bat` ended with an `echo` after `tauri.cmd build %*`, so a failed bundle step still left the script at exit 0 and formcompiler's Windows job carried on to staging with no installers. The build line now ends `|| exit /b 1`, as the frontend and freeze lines above it already did. `setup/desktop_build` (bash) already stops through `set -e`.
- The terminal on Windows (`services/pty.py`, `from winpty import PtyProcess` inside the spawn path) needs no extra flag in `setup/freeze_backend.bat`: `--collect-submodules app` makes PyInstaller trace that import, so `winpty` and its extension come in with the app modules. The Unix freeze has no counterpart because the POSIX path uses the standard library's `pty`, not ptyprocess. If a frozen Windows engine ever reports the terminal missing, `--collect-all winpty` (formlit's flag) also brings the package's data files.

## v0.84.9 · fixes the family test suite found (2026-10-26)

- FB-045, agent access changed only by the window. `/api/agents/enabled`, `/api/agents/policy`, `/api/agents/approvals/{id}`, `/api/agents/install` and `/api/mcp/settings` used the terminal router's `_guard`, which lets a request with no Origin through, so an outside agent's plain HTTP call (curl, a script it wrote) could set its own policy to allow, turn agent access on, or approve the very request it was waiting on (the approval id is in `GET /api/agents`). These routes now call `window_only` (`routers/agents.py`), which needs an Origin that `local_guard.from_window` accepts: one of `config.window_origins()` or the engine's own origin, the rule LocalGuard uses. A browser always sends Origin on a POST, so the window is unaffected; `GET /api/agents` and the prompt hook's `POST /api/agents/turn` (no Origin, it only splits undo steps) stay open. A process that forges the window's Origin, or edits `agents.json` in the data folder, is outside what an HTTP check can stop; the rule stops an agent from granting itself access by an ordinary request.
- FB-045, no window to ask. A gated call from a client set to Ask waited `APPROVAL_WAIT` (300 s) for an approval no one could see when no window was open. `call_tool` now refuses at once when `core.listeners` is empty, saying so and naming Allow in Agent Connect (FAMILY_TEST_PLAN D2).
- FB-046, cross-site requests without an Origin. A browser leaves Origin off a cross-site GET (an image, a link, a form navigation), and LocalGuard let every request with no Origin through. `_permitted` now refuses one whose `Sec-Fetch-Site` is `cross-site` (read case- and space-insensitively); same-origin, same-site, `none` and clients that send no fetch metadata (the CLI, MCP clients) pass as before.
- FB-047, the Make report's page count. The layout core adds continuation pages itself when a threaded story runs past its last frame (`native/formdesign-engine/src/reflow.rs`, up to 40 pages), so `continue_flow` found nothing overset and the report kept the template's page count: a 60-paragraph long read on `magazine-longread-swiss` reported 2 pages for a 14-page document and no `addedPages`. `make` now reads `pageCount` from `core.inspect()` at the end, reports it as `pages`, and adds the difference to `addedPages`.
- FB-048, a wrong-shaped template spec. `spec.problems` assumed `pages` was a list of objects and `parents` and `flow` were objects, so `{"pages": "many"}` raised AttributeError: `POST /api/templates/validate` answered 500 and the `validate_template` tool failed outside its error handling. It now checks the shapes of `page`, `pages`, `parents` and `flow` first and returns those problems before reading inside them.
- FB-049, sample text that overflowed its slot. With the template font library installed, `registry.check_spec` found overset outside the flows in two shipped templates: `magazine-department-news` (`feature1.body`, 39 characters past the frame) and `magazine-reviews-culture` (`list`, its third line). Make keeps sample text in slots the content does not fill, so the overflow reached made layouts too. The last sample paragraph of each is removed; frames, styles and slot names are unchanged, so the harness references do not change. All 71 shipped templates now validate with no overset outside flows.
- The suite: `backend/tests` (F1 to F5, F9, the consent controls, the sockets, every shipped template, the Make pass, PDF and IDML export) and `native/formdesign-engine/tests` (layout core and native files), run by the CI `test` job after `./formdesign install-fonts` and `install-core`. Without the font library the templates fall back to the core's bundled faces and 39 of them overflow, so the font step is part of the job.

## v0.84.7 · LocalGuard: only this computer's own window and agents reach the engine (2026-10-25)

- The family stabilization plan's Phase 3a (`FAMILY_DEV_PLAN.md` v0.4.2, formai_dev sidecar; ledger FB-032). `app/main.py` had only CORS, which decides whether a page may read a response, not whether a request runs, and `curl -H 'Host: evil.example:8196' http://127.0.0.1:8196/api/health` answered 200. A DNS-rebinding page (a hostile name that resolves to 127.0.0.1 and sends its own Host) could therefore call every route as if it were the window: the terminal routes (`/api/term`, with a per-launch token only on its websocket), the Claude launcher, document open, save and export to paths, the package and publish routes, the plugin and agent routes, the workflow check-in and check-out routes and `/mcp`.
- `app/core/local_guard.py` (new) is a pure ASGI middleware in front of every http and websocket scope, added after CORS so it is the outermost layer. It refuses a Host that is not 127.0.0.1, localhost or ::1. An Origin, when present, must be one of `config.window_origins()` (`CORS_ORIGINS`, that is `FORMDESIGN_CORS_ORIGINS` or the dev window on 5196, plus the dev window on 5196 and its preview on 5197 as `localhost` and `127.0.0.1`, `tauri://localhost`, `http://tauri.localhost`) or exactly the engine's own origin, compared on parsed scheme, host and port, never by prefix, so `http://localhost.evil.com` and `null` fail. The desktop window loads `http://127.0.0.1:<port>` (`WebviewUrl::External`) with a port picked at launch, so "own origin" is the request's own Host. Requests with no Origin (the CLI, `setup/mcp_stdio.py`, Claude Code's MCP client) pass once the Host is local. HTTP refusals answer 403 with a JSON detail; websocket refusals close before accept.
- The existing terminal websocket check (`_local` origin and the token) stays; the guard is in front of it.
- Checked against the running engine on 8196 (`FORMDESIGN_DIST` the built window; the layout core is not built in this sandbox, so `/api/health` reports `ok: false`): `Host: evil.example:8196`, `Origin: http://evil.example`, `http://localhost.evil.com` and `null` answer 403; no Origin, the engine's own origin, `http://localhost:5196` and `tauri://localhost` answer 200, and so does a `/mcp` `initialize` POST. `/api/ws` refuses a foreign Origin and a rebound Host (403) and opens for the engine's own origin, the dev origin and no Origin. `setup/mcp_stdio.py` forwards an `initialize` and gets the server's answer. The terminal websocket refuses every origin here because its token is missing, as before. The built window served by the engine in Chromium at 4x CPU and network throttling: layout shift 0 in two runs and one throttled run; the only console errors are four 422 answers from `GET /api/workflow`, which is the engine saying the layout core is not running (a missing core binary in this sandbox, not the guard); no 403 in the engine log except the deliberate probes.

## v0.84.4 · bundle audit fixes (2026-10-23)

- `setup/fonts.py` (font library build): Abril Fatface, Josefin Sans, Lora, Merriweather, Playfair Display and Raleway declare a Reserved Font Name, and the WOFF-to-TrueType conversion of their Fontsource subsets (with renamed name records for SemiBold and Black) made Modified Versions that kept the reserved names. `FULL` maps them to `assets/fonts/full/<folder>`, the unmodified google/fonts files (commit e7db6ca, with OFL.txt); `copy_full` copies them byte for byte into `backend/app/fonts` and builds their `fonts.json` styles from the fvar named instances (Lora: Regular to Bold and the italics; Merriweather: Light to Black; Raleway: Thin to Black). The six `@fontsource` packages are uninstalled, and the build now clears the old `*.ttf` first so a converted copy cannot linger. Checked: 33 families, 192 faces; the layout core resolves a named instance by style name (`formdesign-text/src/fonts.rs`, `resolve` and `instance_face`).
- `services/pdfpost.py` reads `app/assets/CGATS001Compat-v2-micro.icc` beside the frozen module, but the freeze never added `backend/app/assets`, so PDF/X output intents failed in the desktop app. Both freeze scripts add it at `app/assets`.

## Org-navi-map

```
backend/
├── requirements.txt              pinned (Linux, Windows)
├── requirements_macos.txt        pinned twin (macOS)
├── requirements_desktop*.txt     PyInstaller for the frozen engine
├── .env.example                  every FORMDESIGN_ variable
├── oc_install(.bat)              venv and requirements
├── boot_backend(.bat)            uvicorn with reload on 127.0.0.1:8196
├── HASHOUT_LOG.md                this log
├── formdesign_engine.py          PyInstaller entry for the desktop sidecar; --selfcheck
└── app/
    ├── __init__.py               __version__
    ├── main.py                   FastAPI app, lifespan starts the core, serves the built frontend
    ├── cli.py                    ./formdesign make, intake, export, templates, check-template
    ├── fonts/                    generated by ./formdesign install-fonts (git-ignored)
    ├── core/
    │   └── config.py             ports, data folders, core binary and font folder discovery
    ├── engine/
    │   ├── core.py               the formdesign-core child process: calls, binary replies, events, restart
    │   └── documents.py          .fdes packages, open, save, adopt, recent
    ├── intake/                   files and a brief into one content pack (brief.py reads the brief)
    ├── services/                 pdfread (pypdfium2: pages, text, outline, structure, images for intake and the MCP PDF tools); books (.fdbook chapters through a temporary core book); queries (Find/Change); profiles (preflight); libraries (.fdlib files); userprefs (workspaces, shortcut sets, ICC profiles); dictionaries (Hunspell); website (web export, Publish Online)
    ├── templates/                spec, compile, registry, brands, library/ (71 JSON templates)
    ├── autolayout/               content, rank, make, fill, tagged, slots: the Make pass
    └── routers/
        ├── system.py             version, health, capabilities
        ├── core_api.py           /api/core/* REST, /api/core/font and the /api/ws window socket
        ├── documents.py, intake.py, templates.py, make.py, books.py
        ├── find.py, preflight.py /api/find/queries and /api/preflight/profiles
        ├── libraries.py          /api/libraries, its items and place
        ├── userprefs.py          /api/prefs/workspaces, /api/prefs/shortcuts, /api/prefs/profiles
        ├── dictionaries.py       /api/dictionaries: list, install, add, remove
        ├── website.py            /api/website (published sites), /api/system/open and the /sites/{slug} pages
        └── mcp.py                /mcp, the 29 tools (book, find_change, library and publish_website among them) and the layout_strategy prompt
```

---

## Table of contents

- [app/core/config.py](#config)
- [app/engine/core.py](#core)
- [app/routers/core_api.py](#core-api)
- [app/main.py](#main)
- [formdesign_engine.py](#frozen)
- [app/intake/brief.py](#brief)
- [app/autolayout/make.py](#make)
- [app/services/queries.py, profiles.py](#presets)
- [app/services/libraries.py](#libraries)
- [app/services/userprefs.py](#userprefs)
- [app/services/dictionaries.py](#dictionaries)
- [app/services/website.py](#website)

---

## app/core/config.py {#config}

### config.py · core_binary
- refers-to: backend/app/core/config.py :: core_binary
- kind: explainer
- logged: v0.1.0 · 2026-10-07

Where the layout core is looked for, first match wins: `FORMDESIGN_CORE`; beside the frozen engine (the desktop sidecars sit together); `native/target/release`; `native/bin` (the prebuilt download of `./formdesign install-core` without Rust); `native/target/debug`.

### config.py · font_dirs
- refers-to: backend/app/core/config.py :: font_dirs
- kind: explainer
- logged: v0.1.0 · 2026-10-07

The core gets `FORMDESIGN_FONT_DIRS`: the template library (`app/fonts`, or `fonts` inside the frozen bundle), the user's `~/FormDesign/Fonts`, then anything already in the variable. System fonts are scanned by the core itself unless `FORMDESIGN_SYSTEM_FONTS=0`.

---

## app/engine/core.py {#core}

### core.py · Core.call
- refers-to: backend/app/engine/core.py :: Core.call
- kind: explainer
- logged: v0.1.0 · 2026-10-07

One pipe, one request at a time under an asyncio lock (FIFO, so window and agents interleave fairly). The stream limit is 1 GiB because `inspect` of a long book is one large line. A reply with `bin` is followed by exactly that many bytes, read with `readexactly`. Every reply's `rev` and `selRev` feed `_notify`, which pushes one `changed` event to every subscriber (the window sockets), tagged with the source (`window`, `rest`, `mcp`, `engine`) so a window can tell an agent's edit from its own.

### core.py · _restart_unlocked
- refers-to: backend/app/engine/core.py :: Core._restart_unlocked
- kind: rationale
- logged: v0.1.0 · 2026-10-07

A core that died is started again on the next call and asked to reopen whatever the recovery folder holds (`~/FormDesign/.cache/recovery`), so a crash costs at most the edits since the last recovery save.

### core.py · Core.call · late replies
- refers-to: backend/app/engine/core.py :: Core.call
- kind: rationale
- logged: v0.11.0 · 2026-10-08

When the coroutine waiting for a reply is cancelled (its window closed, an HTTP client went away) after the request was written, the lock is released with the reply still in the pipe, and before 0.11.0 the next call read it as its own: every answer after that was one behind (`commands` returned the tools, `state` the commands). Replies echo the request id, so the read loop now consumes and skips any reply whose id is not the one just sent, binary payload included, and logs it. A cancellation in the middle of a binary payload would still leave bytes behind; it has not been seen, because the payload follows its line at once.

### core.py · FORMDESIGN_DICT_DIRS
- refers-to: backend/app/engine/core.py :: Core.start, Core._restart_unlocked
- kind: explainer
- logged: v0.11.0 · 2026-10-08

The core is started with `FORMDESIGN_DICT_DIRS` (the data folder's `Dictionaries/` and any folders the person names in the same variable) beside `FORMDESIGN_FONT_DIRS`. The core checks the folders when a dictionary is first wanted, so a folder created later still counts.

### documents.py · the layout inside .fdes
- refers-to: backend/app/engine/documents.py :: INNER, Documents.open_bytes, Documents.serialize_fdes, Documents.save; backend/app/services/books.py :: _inner, _write_back, run
- kind: rationale
- logged: v0.17.0 · 2026-10-10

From 0.17.0 the layout inside a `.fdes` is the core's own `.fdoc` file, stored as `document.fdoc` (`INNER`), and a bare layout is saved and opened as `.fdoc`. A `.fdes` written before 0.17.0 holds the previous engine's file, which the core can no longer read; opening one fails with a message pointing at its IDML export rather than a parse error. A zip is recognised as `.fdes` by its `formdesign.json`. Books copy each chapter's `document.fdoc` into a temporary book (`book.fdbook`) and write changed bytes back into the same entry.

---

## app/routers/core_api.py {#core-api}

### core_api.py · ws
- refers-to: backend/app/routers/core_api.py :: ws
- kind: explainer
- logged: v0.1.0 · 2026-10-07

The window's socket. Text frames are JSON requests `{id, method, params}` answered by JSON `{id, ok, result, rev, selRev, ...}`; a binary reply is one binary frame: a 4-byte big-endian header length, the JSON header, then the payload. Each request runs as its own task so a slow tile render does not hold back the next pointer event in the socket; the core lock still orders them. Change events from any source are pushed as `{type: "changed", ...}`. Only the methods in `JSON_METHODS` and `BINARY_METHODS` pass.

### core_api.py · JSON_METHODS
- refers-to: backend/app/routers/core_api.py :: JSON_METHODS
- kind: rationale
- logged: v0.8.0 · 2026-10-08

The whitelist is the window's and REST's whole reach into the core; anything else (`fonts.add`, `fonts.data`) stays engine-internal. `fonts.styles` and `fonts.face` serve the Glyphs panel, `story.paras` the Story Editor's style column, `objectStyles` the Object Styles view. The font file itself goes out through `GET /api/core/font`, which calls `fonts.data` and answers `font/ttf` with a private one-hour cache, so the binary never rides the socket.

---

## app/main.py {#main}

### main.py · spa
- refers-to: backend/app/main.py :: spa
- kind: explainer
- logged: v0.1.0 · 2026-10-07

When `frontend/dist` exists (`./formdesign serve`, the desktop app), the engine serves the built app: `/assets` statically, any other path as a file inside dist or `index.html`. Paths are resolved and checked to stay inside dist.

---

## formdesign_engine.py {#frozen}

### formdesign_engine.py · main
- refers-to: backend/formdesign_engine.py :: main
- kind: explainer
- logged: v0.6.0 · 2026-10-07

The desktop sidecar's entry. It points `FORMDESIGN_DIST` at the frontend bundled inside the PyInstaller archive, sets `FORMDESIGN_DESKTOP`, and runs uvicorn on `FORMDESIGN_PORT` (8196) when that port is free, else on port 0 so the OS picks one. Uvicorn logs the real port, and the Tauri shell reads it from that line, so a busy 8196 never blocks a launch. `multiprocessing.freeze_support()` must stay ahead of everything on Windows.

### formdesign_engine.py · selfcheck
- refers-to: backend/formdesign_engine.py :: selfcheck
- kind: explainer
- logged: v0.6.0 · 2026-10-07

Run by `setup/freeze_backend` right after freezing: it imports the libraries PyInstaller tends to miss and reports whether the frontend, the template library and the fonts made it into the archive. A `false` there means a missing `--add-data` line, not a code bug.

---

## app/intake/brief.py {#brief}

### brief.py · parse
- refers-to: backend/app/intake/brief.py :: parse
- kind: explainer
- logged: v0.6.0 · 2026-10-07

Reads a plain-words brief without a model. Kinds are ordered by where their words appear, so "a magazine ad" is an ad before a magazine. The brand comes from an explicit field, else from "for/from/by/at [the] Capitalised Words [organisation noun]", else from "Name magazine/journal/...". A brand whose last word is an event noun (festival, sale, launch) is moved to `subject` instead, because on a poster that name is the headline, not the masthead. `subject` also comes from "for a/an ... event noun" and fills the title when no article supplies one. Weekdays and sentence-initial words are rejected as brands.

### brief.py · fields_from
- refers-to: backend/app/intake/brief.py :: fields_from
- kind: explainer
- logged: v0.6.0 · 2026-10-07

Key: value lines (and inline "CTA: ..." after a sentence) become fields through `FIELD_ALIASES`; the field names are slot names, so a field fills the slot of the same name directly. Then pattern fields fill only what is still missing: email, URL, phone, price, offer, `eventdate` (weekday and calendar forms), `eventtime` (clock times and ranges), `issue` (Spring issue, Issue 12). Dashes are written as `\N{}` names so the tracked-text scan stays clean.

---

## app/autolayout/make.py {#make}

### make.py · fit_text
- refers-to: backend/app/autolayout/make.py :: fit_text
- kind: explainer
- logged: v0.6.0 · 2026-10-07

Runs only when the frame is overset. Prose (body slots and long bases) first drops whole paragraphs, or sentences when there is one paragraph, by binary search; then shrinks size and leading together to 78 percent. Short fields (titles, dates, times, prices) skip the trimming and shrink further, to 55 percent, because a cut date or headline reads as broken while a smaller one still reads. Only after shrinking fails are words trimmed with an ellipsis. The returned dict goes into the report's `fit`.

---

## app/services/queries.py, profiles.py {#presets}

### queries.py, profiles.py · storage
- refers-to: backend/app/services/queries.py, backend/app/services/profiles.py
- kind: explainer
- logged: v0.9.0 · 2026-10-08

Both follow the brand-kit pattern: built-ins live in code and cannot be overwritten or deleted; the person's own are one JSON file each (`Queries/`, `Preflight/` in the data folder) named by a slug of the name, so saving under an existing name replaces it. `clean()` keeps only the known keys, so a query or profile saved by an agent cannot smuggle other parameters into the core call. A query's settings are exactly `findChange` parameters; a profile's `checks` are exactly the core `preflight` profile.

### mcp.py · find_change, preflight
- refers-to: backend/app/routers/mcp.py :: _find, call_tool preflight
- kind: rationale
- logged: v0.9.0 · 2026-10-08

`find_change` offers count, all, change_all and queries rather than the window's Find Next and Change, because an agent works on the whole document and a selection-driven loop would cost a call per match. Listing is capped at 200 matches with context; count asks for up to 20000. Pages in the reply count from 1, as `preview` does; zero values are kept (an earlier filter dropped page 0 as falsy). `preflight` now always calls the core's `preflight` method, with the named profile's checks and `min_ppi` laid over them.

## app/services/libraries.py {#libraries}

### libraries.py · storage
- refers-to: backend/app/services/libraries.py :: folder, _path, _load, _save, listing
- kind: rationale
- logged: v0.10.0 · 2026-10-08

One `.fdlib` JSON file per library, named by a slug of its name, in `Libraries/` under the data folder or in `FORMDESIGN_LIBRARIES_DIR`, read at each call so a folder shared between people (a synced drive) shows their additions without a restart. `_path` refuses any name whose slug would land outside the folder. Each item keeps its title, description, the snippet as base64 and the thumbnail as a PNG data URL, so the panel draws a library from one GET with no further requests; a file that will not parse is skipped in the listing rather than failing it.

### libraries.py · add, place
- refers-to: backend/app/services/libraries.py :: add, thumb, place
- kind: explainer
- logged: v0.10.0 · 2026-10-08

Add selects the given ids when an agent passes them (the window passes none and uses its selection), exports a snippet through the core and asks the core for `snippetThumb` at 192 px; a failed thumbnail leaves an empty one rather than losing the item. Place hands the snippet back to `snippet.place`: with x and y it lands there on the given spread, without them where it was taken from. Both run as source `engine`, so the window hears about the change through the usual document event.

### mcp.py · library
- refers-to: backend/app/routers/mcp.py :: _library
- kind: rationale
- logged: v0.10.0 · 2026-10-08

One tool with an `action` rather than seven, because the actions share the library name and an agent reaches for them together. `items` leaves out the thumbnails: a data URL per item would spend tokens on pixels the agent cannot use, and `preview` after `place` shows the result anyway. Library errors come back as tool failures with the message, never as an exception.

### mcp.py · the agent access switch
- refers-to: backend/app/routers/mcp.py :: agents_enabled, call_tool, settings; frontend/src/features/document/prefs.ts
- kind: rationale
- logged: v0.19.0 · 2026-10-10

The switch is a file (`agents.json` in the data folder), read on every call, so it holds across restarts and covers the stdio server too, which forwards to `/mcp`. A missing or unreadable file means on, as before the switch existed. When off, `tools/list` still answers so a client can show what it would get, and every tool call fails with a message that names Preferences > Agents; the status endpoint reports `enabled` for the window.

## app/services/userprefs.py {#userprefs}

### userprefs.py · workspaces and shortcut sets
- refers-to: backend/app/services/userprefs.py :: clean, _layout, _keys, listing, save, delete; backend/app/routers/userprefs.py
- kind: rationale
- logged: v0.11.0 · 2026-10-08

Workspaces and shortcut sets are the person's, not a document's, so they live as one JSON file each in `Workspaces/` and `Shortcuts/` of the data folder, where the browser window and the desktop app both reach them (browser storage would keep them per browser). The window still keeps the live arrangement and the active set's keys in its own storage, so it starts without waiting for the engine; the files are what a saved name means. Built-in names (the seven workspaces, Default) are reserved by the router. Everything written is rebuilt from known shapes: ids match one pattern, heights and widths are numbers in range, a command keeps at most four keys, so a crafted request cannot store anything else.

### userprefs.py · ICC profiles
- refers-to: backend/app/services/userprefs.py :: add_profile, load_profiles, profile_files; backend/app/main.py :: lifespan
- kind: rationale
- logged: v0.11.0 · 2026-10-08

The core keeps loaded ICC profiles only for the life of its process, so a proof set against a printer's profile came back empty after a restart. A profile is loaded into the core first (so one the core cannot read is refused before it is kept), then copied into `Profiles/` under a slug of its name; the engine loads every file there after the core starts. A core restarted after a crash does not reload them yet.

## app/services/dictionaries.py {#dictionaries}

### dictionaries.py · install, add, remove
- refers-to: backend/app/services/dictionaries.py :: CATALOG, to_utf8, install, add_files, remove, listing
- kind: rationale
- logged: v0.11.0 · 2026-10-08

FormDesign ships no dictionary: the Hunspell dictionaries for most languages are GPL, LGPL or MPL, so they are fetched on the person's request from the LibreOffice dictionaries repository into the data folder, where their licences travel with their source (the listing links each one's folder). `CATALOG` maps the core's codes to the repository's file stems, which do not follow one pattern (`de/de_DE_frami`, `fr_FR/dictionaries/fr`). Every pair is stored as UTF-8 named by code: the `SET` line names the encoding, Python decodes it (with aliases for the Windows code pages Hunspell spells its own way), and the line is rewritten, so the core never has to know an encoding. Install, add and remove end with the core's `spellReload` and return the fresh listing, so the window redraws from one reply.

## app/services/website.py {#website}

### website.py · roles, split and the reading of a page
- refers-to: backend/app/services/website.py :: role_of, Builder.split_mode, Builder.split, Builder._article_groups
- kind: rationale
- logged: v0.12.0 · 2026-10-08

The core's `web` gives blocks in reading order with their slot and first paragraph style; everything web-specific is decided here, where agents and template authors can read it. A block's role comes from its slot (the last dotted part names it: `feature1.title` is a title, `item3.date` meta, `stat1.label` the label of `stat1`), else from its first paragraph style's name (Kicker, Deck, Byline, Caption, Pull Quote, Title). `name` is a byline, not a title, because templates use it for a person under a quote. The split follows the document: Articles panel entries first, then web templates and web-intent documents one web page per page, then two or more titles one page per article, else one page. An article group starts at each title and takes the kickers just above it; a first group on page 1 with fewer than 150 words is a cover, so it becomes the home page's hero rather than an article. A group under 120 words joins the one before it, and fewer than two groups make one page: a sweep of the 71 templates turned a two-page newsletter's news items into 22 web pages before this rule. A one-page piece under 400 words is a composition (poster, card, ad), so it is laid out by its geometry like a web template. Furniture (folios, running heads, issue lines), navigation and table-of-contents text are dropped, because the site has its own.

### website.py · XY cuts for pages, a single flow for articles
- refers-to: backend/app/services/website.py :: Builder._split, Builder._merge_strips, Builder.cut, Builder.tree_html, Builder.content_html
- kind: rationale
- logged: v0.12.0 · 2026-10-08

Web layouts (landing, card, email, docs, and pages split by page) keep the document's geometry: blocks on a page are cut recursively, columns first and strips second, into rows of columns that stack on a phone in reading order. Columns first, because a card grid only reads correctly card by card; at page level a full-width title prevents a column cut, so the strips that follow are merged back when they sit within 2.5 percent of the page width of each other and share one column structure, and a strip that repeats the first strip's kinds starts a new group (the next row of cards). Without the gap rule a hero and the section below it merged into two columns and read column by column on a phone. Articles render as one column, but take their order from the same cuts, flattened column by column, so side-by-side news items read heading then text; the body story is one long flow, figures from later pages go among its paragraphs in proportion to their page, captions pair with images by slot number or nearness, stats take their labels by slot or by the block just under them.

### website.py · type, colour, fonts and what it reports
- refers-to: backend/app/services/website.py :: Builder.style_css, Builder.site_css, Builder.fonts_css, font_info, Builder.figure_html, Builder.build
- kind: rationale
- logged: v0.12.0 · 2026-10-08

Paragraph styles become classes sized against the body style (the style with the most body text), so a 9.5 pt print body and an 18 px web body both read at 1.125rem; display sizes get a fluid clamp between 360 and 1440 px viewports. A style colour that would not show on the paper colour (white type from a dark box) falls back to ink, and the palette comes from the template's swatch names (Ink, Paper Color, Accent, Muted, Tint). Only styles that appear on a page get rules and fonts. A face is embedded only when its licence allows it: a bundled family's OFL file, or a name table that says OFL or Apache (its copyright line is written above the OFL text); anything else, which includes most fonts a person installs, falls back to a system font with a warning. Images are WebP at 1600 px with a 720 px source in `srcset`; animated GIFs and SVG pass through. The report counts what blocks publishing rather than failing: missing alt text, buttons with no link (a CTA without a hyperlink, url slot or address), Make's placeholder art (`ph-` names) and fonts left out.

### website.py · Publish Online
- refers-to: backend/app/services/website.py :: Published, SESSION, write_dir; backend/app/routers/website.py :: serve, open_target
- kind: rationale
- logged: v0.12.0 · 2026-10-08

FormDesign has no hosted service, so a published site is a folder under `Published/` served by the engine at `/sites/{slug}/` and an `index.json` record. A document owns its site by its saved path, or, while unsaved, by its uid within this engine run (`SESSION`), so publishing again updates rather than duplicates and an old record cannot claim a new document after a restart. A rebuild writes a sibling `.partial` folder and swaps it in, so a reader never sees half a site. `/sites` resolves paths inside the site's folder only and answers the site's own 404 page otherwise; `/api/system/open` opens http and https links, or folders inside the data folder, nothing else.

## app/services/pty.py and app/routers/terminal.py {#terminal0210}

### pty.py · sessions, presets and where they start
- refers-to: backend/app/services/pty.py :: PRESETS, workdir, environment, Terminals.create, Session.feed
- kind: rationale
- logged: v0.21.0 · 2026-10-12

The family standard (FormEncoder, FormWeb 0.4.0) is a live terminal that starts Claude Code, Codex and Cursor already connected. A session starts in the repo folder because that is where `.mcp.json`, `.codex/config.toml` and `.cursor/mcp.json` live, so each CLI finds the `formdesign` server without setup; a frozen desktop engine has no repo and starts in the data folder instead (agents there need `./formdesign agents install` at user scope, phase 4). The dispatcher's folder goes first on PATH so `formdesign cmd` works in any shell. POSIX reads the master fd through the event loop's reader (no thread); Windows uses pywinpty in a reader thread that hands bytes back with call_soon_threadsafe. The 256 KB ring is what a reconnecting window replays; output fans out to one queue per attached socket, so two windows can watch one session. Closing sends SIGHUP to the session's process group (start_new_session), so a CLI's children go too.

### terminal.py · who may open a shell
- refers-to: backend/app/routers/terminal.py :: _local, _guard, term_ws
- kind: rationale
- logged: v0.21.0 · 2026-10-12

A shell reachable from a browser is the largest surface FormDesign has. The engine binds loopback only; every route refuses a foreign Origin (browsers always send it on cross-site requests and WebSocket handshakes); the socket also needs a per-boot token that GET /api/term returns, which a foreign page cannot read because the engine's CORS list holds only FormDesign's own origins. The token is compared in constant time and never logged or put in a URL the engine prints.

## app/live_cli.py {#livecli0210}

### live_cli.py · the terminal's way into every command and tool
- refers-to: backend/app/live_cli.py :: cmd_run, cmd_commands, cmd_tool, add_parsers
- kind: rationale
- logged: v0.21.0 · 2026-10-12

`make`, `export` and `check-template` start their own core; `cmd`, `commands`, `tools` and `tool` deliberately do not: they call the running engine over HTTP (`/api/core/exec`, `/api/core/commands`, `/mcp`), so what a person or an agent does in the terminal lands in the document the window shows, as one undo step per command, and repaints through the same change events. `tool` uses the MCP endpoint rather than its own code path, so the terminal and agents can never disagree about what a tool does.

## app/services/agents.py and app/routers/agents.py {#connect0220}

### agents.py · who is calling
- refers-to: backend/app/services/agents.py :: identify, display, KNOWN; backend/app/routers/mcp.py :: mcp; setup/mcp_stdio.py :: forward
- kind: rationale
- logged: v0.22.0 · 2026-10-12

The MCP endpoint is stateless, and only initialize carries clientInfo, so the engine now answers initialize with an Mcp-Session-Id header (clients send it back on every later request, as Streamable HTTP asks) and maps it to the client; unknown or missing ids are not refused, so stateless clients keep working and fall back to the 2026-07-28 `_meta` clientInfo or the user agent. The stdio bridge keeps the id between lines and adds `X-FormDesign-Transport: stdio`. Names are normalised (`claude-code` becomes Claude Code) so a policy set for an agent survives its version changes. Sessions live in memory: after an engine restart a client is known again at its next initialize.

### agents.py · policies, gates and approvals
- refers-to: backend/app/services/agents.py :: policy, gate_reason, ask, decide, record; backend/app/routers/mcp.py :: call_tool
- kind: rationale
- logged: v0.22.0 · 2026-10-12

The plan's risky steps are the ones a person cannot take back with Undo: publishing, writing over a file on disk, packaging, printing, and deleting several pages. Ask (the default for a new agent) parks such a call on a future that the window's Approve or Decline resolves; the HTTP request stays open for up to 300 seconds, inside the stdio bridge's 660 second timeout, and a decline or timeout returns an error that tells the agent to ask the person. Allow all skips the gates, Deny refuses every call; the master switch still overrides all three. The activity ring (200 calls) records the revision before and after each call so the feed can say whether the document changed. Policies and the switch share agents.json; the old settings route now writes through set_enabled so it no longer drops the policies.

### routers/agents.py · the action catalogue
- refers-to: backend/app/routers/agents.py :: actions, actions_window
- kind: rationale
- logged: v0.22.0 · 2026-10-12

One list of everything FormDesign can do, built on request from the core's `commands` and `tools`, the window's own actions (posted by the window once its menus exist, kept in memory) and the MCP tool list, each with where it is reachable. Menus and Search already read the same sources; this is the list agents, the CLI and the skills read, so a new command shows up everywhere without a hand-written reference.

## app/routers/mcp.py: reading, seeing and drawing (0.23.0 and 0.24.0) {#mcp0240}

### mcp.py · errors, outline, inspect, look, use_tool, prompts
- refers-to: backend/app/routers/mcp.py :: _hint, _all_commands, _outline, _inspect, _look, _use_tool, PROMPT_TEXT
- kind: rationale
- logged: v0.24.0 · 2026-10-12

Agents spend most of their tokens finding things and recovering from errors, so the tools now answer those two needs directly. `_hint` appends what to do to an engine error (nearest ids by difflib, the failing step's signature, the next call); the command list is cached once per engine run. `outline` is the find-things view: one line per item with the slot, story, text start and OVERSET flag, so an agent rarely needs `get_document` or `preview`. `inspect` projects fields so a measurement costs tens of tokens. `look` pairs the picture with a text list of visible problems, so the agent knows what to look at; an item that covers the whole page (a background or bleed panel) is not reported as off the page. `use_tool` takes the spread points outline and inspect report and maps them to canvas points through the layout's spread transform (pages sit at different canvas offsets), and refuses unknown tool ids, which the engine would otherwise ignore silently. The four task prompts are short procedures written against these tools.

## app/services: notes, pdfcomments, review, wordimport (parity pass 4c) {#review0250}

### notes.py · a page point to a Note
- refers-to: backend/app/services/notes.py :: locate, caret_at, add_note, restore
- kind: rationale
- logged: v0.25.0 · 2026-10-12

The core has no command from a page point to a story offset, but its Type tool does exactly that on a click, so a point is mapped by clicking with the Type tool at the page's canvas origin plus the point and reading the caret from the reply; a click outside every frame leaves the selection alone, so the nearest text frame on that page is clicked at the clamped point instead. The person's tool and selection are put back each time (shifted by one when a note landed before their caret). Offsets are characters in the pointer reply and bytes in `text.select`; `_byte` converts, and a Note counts as one character (U+FFFC, three bytes).

### pdfcomments.py · Import PDF Comments
- refers-to: backend/app/services/pdfcomments.py :: read_annotations, import_comments, fingerprint
- kind: rationale
- logged: v0.25.0 · 2026-10-12

pypdf (pinned 5.9.0) reads annotations; pypdfium2 cannot. Page n of the PDF is page n of the document, scaled by the page size ratio and flipped because PDF counts up. Highlight, underline, strike-out and squiggly click the first and last quad to find the marked text and quote it from the story; if the two ends do not land in one story the text under the quad is read from the PDF instead. Replies (`/IRT`) fold into their parent's Note. A Note takes room on its line and moves the text after it, so every position is found before any note is added, and notes are inserted from the end of each story backwards. A second import skips marks already imported by a fingerprint of author, kind and comment without the quote, because the quote changes once notes exist. A Note has no date field, so the date is a line of its text.

### review.py · Share for Review
- refers-to: backend/app/services/review.py :: Reviews.share, post, same_origin, throttle; backend/app/routers/review.py :: public_post
- kind: rationale
- logged: v0.25.0 · 2026-10-12

The review site is a folder under Published/ (so `/sites/{slug}/` serves it) holding page JPEGs and plain HTML, CSS and JS under a strict CSP; it is not listed in `index.json`, so Publish Online's list does not show it. Publish Online has no LAN option, so neither does this: the engine binds loopback, the public routes refuse a Host that is not loopback and an Origin that is not the page's own, answer 30 posts a minute per review, and cap sizes and counts. The token is in the link, which is the access model. Comments live in Reviews/{token}.json; each is also a Note at the clicked spot (the document is activated for the moment if it is not the active one), and replies and resolve rewrite that Note's text. Positions use the live layout, where earlier Notes widen their lines, while the page image the reviewer clicked has none; a comment may land a few characters off in a line that already carries notes.

### wordimport.py · Word Import Options
- refers-to: backend/app/services/wordimport.py :: build, apply_jobs, place, finish
- kind: rationale
- logged: v0.25.0 · 2026-10-12

The core reads a .docx's paragraph styles by `w:name`, bold and italic, and file.place takes no map. So the .docx is rewritten (style names in styles.xml changed to the target names, so existing and new styles map by name; Normal made explicit when mapped; direct formatting, tab stops and styles stripped as asked; quotes curled), saved under .cache/word-import and placed. Character styles and footnotes are applied afterwards by `style.character.apply` and `footnote.insert` in one batch, at offsets computed from the rewritten file and applied only if the placed story's text equals it. With no frame the text loads into the Place cursor; the jobs wait in memory and `/place/word/finish`, called by the window after each change, applies them when a story with that text appears. The last mapping and options are kept per document (path, or session and uid while unsaved) in word-import.json. .rtf is not offered: the core reads RTF as plain text, with no styles to map.


### claude_code.py, claude_chat.py, routers/claude.py · Claude Code inside the window
- refers-to: backend/app/services/claude_code.py :: cli, info, child_env, mcp_config, workdir, argv; backend/app/services/claude_chat.py :: send, _run, publish, sessions, adopt; backend/app/routers/claude.py
- kind: rationale
- logged: v0.26.0 · 2026-10-16

Ported from formlit 0.45.3 (same owner, Apache-2.0). The person's own Claude Code sign-in does the work: each chat turn runs `claude -p TEXT --output-format stream-json --verbose --include-partial-messages --mcp-config JSON --allowedTools mcp__formdesign --append-system-prompt NOTE [--resume ID]` through a login shell (GUI-launched apps lack the profile's PATH; Windows passes argv as is), in the agent folder (preference, `FORMDESIGN_AGENT_DIR`, or the terminal's folder), with every `CLAUDE*` variable removed except the four that carry sign-in and provider choice, so a FormDesign started from inside a Claude Code session does not nest into it. The MCP config is HTTP to this engine with the `x-formdesign-inapp` header carrying a per-launch secret; `services/agents.py` names that client "Claude Code in FormDesign" and its policy defaults to Allow, since the person started it here, while Deny and the agent switch still apply. Only `mcp__formdesign` is pre-allowed, so the headless agent cannot run shell commands or edit files. Stream events are parsed line by line (subagent events skipped) and pushed to every window over `/api/ws` as `{type: claude, kind: start|delta|tool|toolDone|usage|done|reset|adopted}`; the parser runs in a thread, so delivery goes through `loop.call_soon_threadsafe` onto the asyncio queues. The conversation lives in the engine (200 messages), so a reload or a second window replays it from `GET /api/claude/chat`. Sessions in `~/.claude/projects/<folder with non-alphanumerics as dashes>` can be adopted, and a chat can be continued in the terminal with `--resume`. Images from tool results are saved under `Chat/` in the data folder and served by name only.

### pty.py · the Claude Code terminal is connected
- refers-to: backend/app/services/pty.py :: Terminals.create, presets; backend/app/routers/terminal.py :: NewTerminal
- kind: rationale
- logged: v0.26.0 · 2026-10-16

The Claude Code preset used to start a bare `claude`, which reached FormDesign only if the person had trusted the project's `.mcp.json` or run `agents install`. It now starts with the same MCP config, allowed tools and note as the chat (`claude_code.argv`), the cleaned environment, the agent folder, an optional first message (preference) and an optional `resume` id, so a chat moves into the terminal mid-conversation. Availability comes from `claude_code.info`, which also finds installs off PATH.

### services/commands.py, routers/commands.py, command_meta.json · one command catalogue
- refers-to: backend/app/services/commands.py :: catalogue, describe, run, mirror, reply, risky; backend/app/routers/commands.py; backend/app/command_meta.json; backend/app/routers/mcp.py :: list_commands, run_command; backend/app/live_cli.py :: cmd_cli; setup/line_counts.py :: command_words
- kind: rationale
- logged: v0.27.0 · 2026-10-16

formvis's catalogue shape on formdesign's terms. The engine's Rust specs stay the source of ids, labels, menus, shortcuts and signatures (the catalogue JSON now carries each spec's help); `command_meta.json` adds the agent words formvis keeps in command-meta.ts (group, a one-sentence description, a "Use when" sentence, risky), written for all 342 engine commands; the window mirrors its own commands with their words to `POST /api/commands/catalogue` whenever its registry changes (debounced) and on every reconnect. `GET /api/commands`, `GET /api/commands/{id}` and `POST /api/commands/{id}` serve the merged list; an engine command runs through the same routed exec as REST and MCP, a window command is pushed to open windows as `{type: command, id, params, rid}` and the window answers on `/api/commands/reply/{rid}` (30 s), so agents reach panels, view and workspace commands too. Risky means Undo cannot reverse it (saving, exporting, printing, packaging, closing): REST and `./formdesign cli run` need `yes`, MCP `run_command` waits for Agent Connect's approval under Ask. `./formdesign counts --commands --check` fails while any engine command lacks a description, as formvis's does.

### services/layoutimport.py · .qxd and .qxp, checked before and after LibreOffice
- refers-to: backend/app/services/layoutimport.py :: QXP_VERSIONS, qxp_signature, import_soffice
- kind: rationale
- logged: v0.72.0 · 2026-10-17

The .qxd and .qxp route (LibreOffice's libqxp, through the same ODG import as .pub and .pmd files) had been in place since the import work, but its only failure message said the LibreOffice build had no reader for them. That was false here: LibreOffice 24.2 carries libqxp linked into `libwpftdrawlo.so` (the `libqxp::QXPDocument` symbols and the `draw_QXP_Document` filter), so `ldd` shows no separate libqxp. Two checks replace it. Before converting, the header must carry MM or II and then XPR from byte 2, as the system's file(1) magic has it (MMXPR3, IIXPR3, and XPRa for Korean); random bytes named `.qxp` had otherwise gone through another LibreOffice filter into an empty drawing and "nothing to import". After converting, an empty result or a load failure on a file with the signature is reported as libqxp's range (format versions 3.1 to 4.1); the header has no version field the magic reads, so the message names the range rather than the file's version. A file with only the signature reaches libqxp itself (LibreOffice answers "source file could not be loaded" instead of falling back). No real .qxd or .qxp document was reachable from the build machine (LibreOffice's test corpus has none, libqxp has no public GitHub mirror, and the tarball host is outside the network allowlist), so the reader's fidelity on a real file is unverified here; the same route opened LibreOffice's .pub (`fdo59355-1.pub`, 2 pages) and .pmd (`shapes.pmd`, its rectangles, ellipse and text) test documents.

### services/agents.py, engine/core.py · agent turns
- refers-to: backend/app/services/agents.py :: TURN_IDLE, turn_key, end_turns; backend/app/engine/core.py :: turn_var, TURN_METHODS, Core.call; backend/app/routers/mcp.py :: call_tool; backend/app/routers/agents.py :: agents_turn_end; backend/app/services/ai.py :: _loop; .claude/settings.json
- kind: rationale
- logged: v0.73.0 · 2026-10-17

MCP has no notion of a turn, so the backend infers one per agent: the key is the MCP session id (two Claude Code windows never share a turn), or the client name for callers without one (plugins), plus a counter that moves on after `TURN_IDLE` (120 s) without a call from that agent or when `POST /api/agents/turn` arrives. The idle gap is the fallback for clients with no hook and errs toward splitting: a model that thinks for more than two minutes between calls gives two Undo steps, never one step spanning two requests. The exact boundary for Claude Code is the repository's `UserPromptSubmit` hook, which posts the endpoint when the person sends a prompt (curl, one second, `|| true`, so it is silent when FormDesign is not running); the in-app assistant ends its own turn at the start of each message it is sent. The key travels as a `ContextVar` set around `_run` in `call_tool` and reset in `finally`, and `Core.call` adds it to the mutating methods only, so the dozens of `core.call(..., source="mcp")` sites did not change and a window request running concurrently in another task never sees it. The endpoint uses the same local-origin guard as the other Agent Connect routes; it can only split steps.

### services/dxfimport.py, services/layoutimport.py · DXF drawings
- refers-to: backend/app/services/dxfimport.py :: build, import_dxf; backend/app/services/layoutimport.py :: DXF_EXTS, DWG_EXTS, dwg_message, open_layout, probe, emit; backend/app/routers/mcp.py :: open_document; frontend/src/ui/open-layout.ts; setup/freeze_backend
- kind: rationale
- logged: v0.77.0 · 2026-10-19

A `.dxf` opens through ezdxf (MIT): `build` walks model space into the same Sheet the PDF route fills, on one page sized to the drawing's extents plus a margin, scaled to fit with y flipped, and `import_dxf` hands it to `emit` and `finish_report`. The core has no command that makes a path from points, so polylines, arcs, splines and non-rectangular hatch outlines become chains of `line.create` objects; axis-aligned rectangles and full ellipses become frames (`emit` now reads an item's `shape`). Off, frozen and invisible layers, 3D faces, meshes, pattern hatches and points are counted in the report's notes, never dropped silently; `maxObjects` (20,000) caps the chain count. DWG has no permissively licensed reader (the converters are proprietary or GPL), so `dwg_message` refuses it with a request for a DXF export. The frozen engine collects ezdxf with `--collect-all`; numpy arrives with it.

### services/pty.py, routers/terminal.py, services/claude_code.py, routers/claude.py · reuse, restart and the agent folder
- refers-to: backend/app/services/pty.py :: Session, Terminals.reuse, Terminals.restart, Terminals._start, Terminals._exit; backend/app/routers/terminal.py :: NewTerminal, term_new, term_restart; backend/app/services/claude_code.py :: workdir, save_prefs; backend/app/routers/claude.py :: prefs
- kind: rationale
- logged: v0.78.0 · 2026-10-19

The dock opens Claude Code from the menu, the keyboard and the chat, so asking for it twice must not stack tabs. `POST /api/term` with `reuse` and the claude preset returns the first live claude session and types the prompt into it (the text, a 50 ms gap, then a carriage return, so the program sees a typed line and submits it rather than treating text ending in a return as a paste); with no prompt it only returns the session. A request carrying `resume` never reuses: moving a chat into the terminal needs a program started on that conversation, and typing into a running one would lose it. Every response is `{id, preset, title, reused}`; a session's title is fixed when it starts ("Terminal" for a shell, "Claude Code", "Claude Code (from Chat)" when resumed, otherwise the preset label) and the list reports `{id, preset, title, alive}` (`exited` stays beside it for older callers).

`POST /api/term/{sid}/restart` runs the stored argv, folder and environment again under the same id. The scrollback is cleared and a terminal reset is fed to attached sockets so they redraw; the size is the last one the window sent. A resumed claude session restarts with its resume flag and first message, as the reference does, because the argv is not rebuilt. `Session.gen` makes a stale reader or Windows pump from the old program unable to write an exit line into the new run. When a program ends, one line is written once into the stream and `alive` turns false: "[Claude Code exited · Restart runs it again]" for claude, "[Process exited with code N · Restart runs it again]" for the rest. Unknown ids answer 404, and the route has the same local-origin guard as the others. MCP has no terminal tool, so none of this is reachable from it; the only terminal paths an agent has are the window commands it can run through `run_command` (they open a tab but cannot type or read).

The agent folder is the `claudeFolder` preference, else `FORMDESIGN_AGENT_DIR`, else `<data dir>/Agent`, created when missing; it was the repository root before, which put a person's session inside the source tree. The three claude preferences are type-checked: a value that is not text answers 400 instead of being coerced, and each keeps the 2000-character cap.

### core/config.py, engine/documents.py, services/books.py, services/workflow.py · the formdesign rename
- refers-to: backend/app/core/config.py :: _data_dir, _move_legacy_data_dir; backend/app/engine/documents.py :: META, META_MEMBERS, _meta_member; backend/app/services/books.py :: BOOK_FORMAT, BOOK_FORMATS; backend/app/services/workflow.py :: FORMAT, FORMATS
- kind: rationale
- logged: v0.80.0 · 2026-10-20

Every name the engine owns moved from the short form to `formdesign` (environment variables `FORMDESIGN_*`, the MCP server, the CLI prog, loggers, the User-Agent, PDF Creator and Producer, the `/api/version` app name, the frozen entry `formdesign_engine.py`). Four places still know the short form, each in one constant or function, because a person's saved data carries it: the data folder (`~/Formdes` is renamed to `~/FormDesign` once, only when `FORMDESIGN_DATA_DIR` is unset and the new folder does not exist), the `.fdes` metadata member and its `format` value (written as `formdesign.json` and `formdesign`, either member read), the book file's `format` and the assignment package's `format` (written new, both values read). The `.fdes` `mimetype` member is written but never checked on open, so it needs no fallback. Environment variables have no fallback by the owner's choice.

### routers/home.py · a recent document's first-page thumbnail
- refers-to: backend/app/routers/home.py :: recent_thumb, _thumb
- kind: rationale
- logged: v0.86.0 · 2026-11-13

`GET /api/home/thumb?path=` answers the `thumbs/page-1.png` member a saved `.fdes` already carries, for Home's Recent cards. It reads only a path that ends in `.fdes` and is in `documents.recent()`, so the window cannot use it to read any other file; anything else answers 404, as does a file with no thumbnail or a broken zip. Nothing is rendered and no document is opened.

### routers/demos.py, demos/ · three demos built on demand by Make
- refers-to: backend/app/routers/demos.py :: demos, _gather, list_demos, open_demo, MATERIAL, _busy; backend/app/demos/demos.json, magazine.md, harbour-trust.md; setup/freeze_backend, setup/freeze_backend.bat
- kind: rationale
- logged: v0.86.0 · 2026-11-13

A demo ships as material, not as a finished file: `demos.json` names the template, brand palette, fills and brief for magazine, event and report, and two invented Markdown texts carry the copy. `POST /api/demos/{id}` copies that material into a new intake pack, draws the pictures with the template placeholder art in `templates/samples.py`, runs intake and then `make_one`, and the result is a new document; nothing open is changed. `_busy` lets one demo build at a time and a second request answers 409; a core failure answers 422 with its message. The freeze scripts ship `backend/app/demos` as `app/demos` so the desktop engine finds the material. Every name and figure in the material is invented (NOTICE row).

### setup/line_counts.py · counts --check fails if a sparkle icon returns
- refers-to: setup/line_counts.py :: SPARKLE, sparkle_problems
- kind: rationale
- logged: v0.86.0 · 2026-11-13

The family bans the sparkle icon. `sparkle_problems` reads the tracked window, engine, core and desktop sources and fails on a `sparkle` or `sparkles` icon key, `icon('sparkle')` or `toolIcon('sparkle')`, the classic three-star and wand-trail paths, the removed make paths, and the star glyphs U+2726, U+2727, U+2728, U+2734 and U+2747. Brush and star shape names do not match. Ported from formvis `setup/line_counts.py` and widened.

### setup/mcpb.py, setup/mcp_stdio.py, setup/agents.py · the desktop extension, attach mode, and the plugin manifest
- refers-to: setup/mcpb.py; setup/mcpb/manifest.json; setup/mcp_stdio.py :: --attach, FORMDESIGN_MCP_ATTACH; setup/agents.py; .claude-plugin/plugin.json; .claude/settings.json
- kind: rationale
- logged: v0.86.0 · 2026-11-13

`./formdesign mcpb check|build DIR` checks the manifest and builds `formdesign-VERSION.mcpb` with the version read from `frontend/src/version.ts`; the `0.0.0` in `setup/mcpb/manifest.json` is a placeholder and is not a version site. The extension runs `mcp_stdio.py --attach`, which never starts the engine: while the engine is down it answers `initialize` with a single ping tool, and it sends `notifications/tools/list_changed` once the engine answers. `.claude-plugin/plugin.json` names the MCP server and the two use skills, and `agents sync` mirrors the skillset skill to `.agents/skills`. `.claude/settings.json` carries the family attribution block (empty commit and pr text, no session link) so Claude Code adds no attribution lines in this repo.

### app/services/agents.py, app/services/claude_code.py · a stored path for Codex, Cursor and Antigravity under the agents seal
- refers-to: app/services/agents.py :: PATHS, LATER, _sealed, choice, commit; app/services/claude_code.py :: PATHS, FIELDS, write_bins, prefs, save_prefs, setting; tests/test_seal.py
- kind: rationale
- logged: v0.92.0 · 2026-11-20

`claudeBin` was part of the sealed agent choice (`agents.json` holds the seal, `claude.json` the path). `codexBin`, `cursorBin` and `antigravityBin` now sit beside it in `claude.json`, under the same seal, written only through `/claude/prefs` (the window's guard), and `setting(kind)` hands each to the finder by the finder's own `setting` name, so the stored path is the first place looked. `_sealed` leaves the three new paths out of the sealed body while they are empty, so a choice sealed by 0.91.0 (body `enabled`, `policies`, `claudeBin`) reads as `ok` after the update with no migration. Proved before the change: 0.91.0's backend, in a scratch copy, wrote `agents.json` and `claude.json` with Codex allowed and a Claude Code path, through a file-backed stand-in keychain; this code read them as `ok`, kept the policy and the path, gave the path to the finder, left the three new paths empty, and stayed `ok` through two window writes. `test_a_choice_sealed_by_0_91_0_stays_whole_and_keeps_the_claude_code_path` writes the same shape with 0.91.0's formula. A hand edit of any of the four paths reads as empty and the seal as broken. A file sealed with a new path set reads as broken in 0.91.0 if the app is taken back to it; that is the safe side.

## v0.99.2 · saves, the core link and exports (2026-12-25)

- A save resolves its document once and checks the uid before writing. `.fdoc` and IDML writes hold the core while they check the active document.
- Only `/api/documents/save` refuses an existing file; the MCP, CLI and `/api/core` `file.save` paths keep overwrite on, since agents are already asked for overwrites by their own gate. Autosave does not cover `.fdoc`.
- After a core restart `file.recovery.open` returns each new and old uid, and the engine moves what it knew to the new numbers. Documents with no unsaved change still do not come back.
- A request that passes its timeout ends and restarts the core. While Make runs, switching, opening, closing and creating documents on the main core is refused; website export and book run are not held.
- Plug-ins and `command_meta.json` are bundled by the freeze scripts.
- PDF/X-1a and X-3 stop on any placed PDF, since its transparency is not inspected.
- A provider key stays with the address it was set for. The finder is 1.2.2; shell and install tabs and the PATH lookup get the environment without the bundle's libraries. The agent dock is 2.4.2; `ANSWER_GUARD_MS` and `questionsChangedAt` are gone and a 404 answer is treated as gone.
- Programs, folders and addresses on Windows are opened through `explorer.exe` started outside the engine's job (`services/outside.py`); `os.startfile` and `_open_with_system` are gone.
