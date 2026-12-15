# Android, providers, the agent dock and the menus

The parts of FormDesign that the Form suite shares with every other Form app. Change them here the way the family does, so each app behaves the same.

## Android

- The shell is `android/` (Kotlin, Chaquopy, an Android WebView), copied from FormPDF's with FormDesign's names. `android/HASHOUT_LOG.md` explains each file.
- The engine runs inside the app: `backend/formdesign_android.py` starts it on a free `127.0.0.1` port with `FORMDESIGN_PLATFORM=android` (`config.ANDROID`), its data in the app's `files/FormDesign`.
- The layout core is built by `setup/build_android` for `aarch64-linux-android` and carried as `jniLibs/arm64-v8a/libformdesign_core.so`, its own program, started from the native library folder through `FORMDESIGN_CORE`. Android refuses programs from writable storage, so nothing downloaded at run time is ever started.
- Packages: `backend/requirements_android.txt`. A package with native code must come from Chaquopy's index or be built by `setup/android_wheels.py`; anything that cannot run is guarded and says plainly that it is desktop only.
- Desktop only, and said so where offered: terminals and the agent programs in the dock (`services/pty.py` answers `ANDROID_NOTE`), the stdio MCP bridge, the native GPU canvas (the window falls back to WebGPU, WebGL2, then 2D), FFmpeg and word processor conversion.
- The window reads `window.__FORM_PLATFORM__ = {os: "android", form}` set before its first script; `index.html` puts `data-form` on the root from it and `features/android.ts` follows the `form-platform` event. Desktop keeps the desktop layout, tablet and phone get touch-sized controls (`:root[data-form="tablet"]`, `"phone"`), phone one column. The full menu row shows on every form factor and scrolls sideways.
- `Termux.kt` and `EngineProvider.kt` are shared files: copy the family's version unchanged except the package line. Call `EngineProvider.clear()` whenever the engine stops, fails to start or exits.
- Build with `setup/build_android [version]`; the result is `release-dist/formdesign-[version]-android-arm64.apk`.

## Providers (Preferences, AI)

- `backend/app/services/providers.py` holds the presets (OpenCode at `https://opencode.ai/inference/openai/v1`, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio), the person's own OpenAI-compatible entries, the model lists and `wire()`, which picks the endpoint per model for OpenCode (`gpt-` models on Responses, Anthropic-compatible ones on Messages, the rest on chat completions).
- The setting lives in `ai.json` under `providers` and `assistant`; `services/ai.py` moves a setting from before 0.97.0 over on first read.
- Keys never go in `ai.json`: `providers.key_set` puts them in the system keychain, or where there is none in `provider-keys.sealed` (mode 0600, AES-GCM from `cryptography`). Its key lives in another folder: the user config folder on a desktop, and on Android wrapped by the Keystore key of `Secrets.kt`. A store that will not open raises `ProviderError` and is never read as empty or overwritten. The window only learns whether a key is set and its last four characters.
- Calls go through `ai.complete`, which reads the active provider and its wire; tool calls are the MCP tools, so Agent Connect's approvals apply.

## The agent dock

- The shared dock in `frontend/src/dock/` is held to `MANIFEST.json`; never edit it. FormDesign's own programs are added from `dock-adapter.ts` (`DOCK_TABS`, `NAMES`) and the backend registers them at run time with `agent_lookup.register` in `services/claude_code.py`.
- Desktop programs: Claude Code, Codex, OpenCode, Grok Build (label only, the program is `grok`), Cursor, Antigravity, Ollama; the Assistant tab is registered with `registerDockTab` from `features/assistant.ts`. OpenCode tabs get `formdesign_tab` in `opencode.json` under `mcp.servers` in their own folder, removed when the tab closes.
- Android: no built-in tabs; the Assistant tab, the Termux agents tab (`features/android.ts`), which lists only the agents Termux reports, and the Ollama tab, which reaches the Ollama provider by its address, lists its models and sets the Assistant to one.

## Menus and the titlebar

- One command list (`ui/commands.ts` through `Shell.uiCommands` and the features' `addCommands`) feeds the menus, the shortcuts, Search and the native menu.
- Linux and Windows: the main window is built undecorated (`src-tauri/src/titlebar.rs`, read before the window is built) and FormDesign draws icon, menus, the document's name and the window buttons (`ui/caption-buttons.ts`); Linux gets resize edges and the setting "Use the desktop's titlebar" (Preferences and View).
- macOS: menus only in the global menu bar (`ui/native-menu.ts`); the boot script in `index.html` marks `has-native-menus` before the first paint so no menu row is ever drawn in a window there.
