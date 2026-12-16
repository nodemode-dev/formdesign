# FormDesign for Android

FormDesign on Android tablets, Samsung DeX, Chromebooks and other large-screen Android devices, and on phones. It is the same window, the same engine and the same layout core as the desktop app, so documents, templates, Make and every panel work the same way.

## How it works

| Part | What it is |
| --- | --- |
| Engine | `backend/` unchanged, run inside the app by Chaquopy (Python 3.13). `backend/formdesign_android.py` starts it on `127.0.0.1` at a free port, in a thread of the app's own process. |
| Layout core | `native/formdesign-core` (Rust) built for `aarch64-linux-android` by `setup/build_android` and carried in the APK as `jniLibs/arm64-v8a/libformdesign_core.so`, a program of its own (never linked into the app). The engine starts it from the app's native library folder (`extractNativeLibs`, legacy packaging), exactly as it starts `formdesign-core` on a computer. |
| Window | `frontend/dist`, served by the engine and shown in an Android WebView. The canvas draws with WebGPU where the WebView offers it, else WebGL2, else the 2D canvas; the desktop's native GPU canvas is desktop only. |
| Window key | The engine hands its key to the app, which gives it only to pages from the engine's own address (a document-start script limited to that origin), as the desktop shell does. |
| Shell | `app/src/main/java/ai/nodemode/formdesign/`: `MainActivity` (the WebView, opening, saving and sharing files, the Termux bridge), `Engine` (starts Python once per process), `Files`, `Secrets` (the Android Keystore key that wraps the key of the provider key file), `Termux` and `EngineProvider` (the family's shared copies, only the package line changed). |
| Packages | `backend/requirements_android.txt`. Pillow, lxml, numpy and Brotli come from Chaquopy's repository, pypdfium2 from PyPI, pydantic-core is built by `setup/android_wheels.py`, the rest are pure Python. |

The engine's data lives in the app's private storage (`files/FormDesign`), with the same folders as `~/FormDesign` on a computer.

## What Android adds

- Open a `.fdes` or `.idml` file from Files, Drive, a mail attachment or any app, or share one to FormDesign.
- File, Save a Copy to This Device and Send a Copy hand the active document's saved file to Android's own save sheet or share sheet.
- Resizing a DeX or ChromeOS window, rotating a tablet or plugging in a keyboard never reloads the window.
- The window knows its form factor: before its first script runs, the app sets `window.__FORM_PLATFORM__ = {os: "android", form}`, where form is `desktop` (at least 1024 dp wide with a mouse or touchpad), `tablet` (at least 600 dp) or `phone`, and fires `form-platform` when that changes. Desktop keeps the desktop layout; tablet and phone get touch-sized controls; phone gets one column. The full menu row (File to Help) shows on every form factor and scrolls sideways when it does not fit.
- The agent dock has three tabs: Assistant (the language model providers of Preferences, AI), Termux agents and Ollama.

## Agents through Termux

Claude Code, Codex, OpenCode and Grok Build run on the device inside [Termux](https://termux.dev). The Termux agents tab checks that Termux is installed, asks for Termux's Run commands in Termux permission with an Allow button, asks Termux which of `claude`, `codex`, `opencode` and `grok` it has and lists only those, each with a Start button. When either setup step is missing it shows the two steps instead. Ollama is reached by its address, on another computer or in Termux: the Ollama tab shows the address from Preferences, AI, lists the models the server answers with, and Use sets the Assistant to one of them. Cursor and Antigravity have no Android build and never appear.

## What stays on the desktop

Terminals inside FormDesign and the agent programs in its dock (Claude Code, Chat, Codex, OpenCode, Grok Build, Cursor, Antigravity, Ollama), the stdio MCP bridge for outside agents, the native GPU canvas, movie export through FFmpeg and document conversion through a word processor need programs Android does not run. On Android the window does not offer New Terminal, Claude Code, Chat with Claude or the Install commands, in the menus, the dock or Home; the rest say so where they are offered. Other Form apps on the device signed with the same key find the engine through `EngineProvider`.

## Build

```bash
setup/build_android 0.97.0
```

It needs Java 17 or newer, the Android SDK (`ANDROID_SDK_ROOT`), Node 22, Python 3.13 as `python3.13` and Rust with the `aarch64-linux-android` target; it installs NDK 28.2 unless `NDK_HOME` names one. The result is `release-dist/formdesign-<version>-android-arm64.apk`, signed with the family's release key when `FORMAI_ANDROID_KEYSTORE` (a path), `FORMAI_ANDROID_KEYSTORE_PASSWORD`, `FORMAI_ANDROID_KEY_ALIAS` and `FORMAI_ANDROID_KEY_PASSWORD` are set, and with Android's debug key otherwise.

## Requirements

- Android 14 (API 34) or newer, 64-bit Arm (`arm64-v8a`).
- Android System WebView recent enough to run start-of-document scripts. An older one gets a message asking to update it.
