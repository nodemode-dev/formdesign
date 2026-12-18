# Android

FormDesign for Android (new in v0.97.0) is the same window, engine and layout core as the desktop app, inside one APK, for tablets, Samsung DeX, Chromebooks and phones on Android 14 (API 34) or later, arm64 only. Chaquopy runs the engine's Python in the app on `127.0.0.1`, the layout core is built for `aarch64-linux-android` and carried as its own program, and an Android WebView shows the window. It is experimental: formcompiler builds it as an experimental extra, and this repository records no check on a device.

## Layout

| Path | What lives there |
| --- | --- |
| `android/app/src/main/java/ai/nodemode/formdesign/MainActivity.kt` | The WebView, files opened or shared from other apps (ACTION_VIEW, ACTION_SEND), and the page bridge `FormdesignAndroid`: `save` (ACTION_CREATE_DOCUMENT), `share` (ACTION_SEND) and the Termux calls |
| `android/app/src/main/java/ai/nodemode/formdesign/Engine.kt` | Starts the engine once per process through Chaquopy |
| `android/app/src/main/java/ai/nodemode/formdesign/Files.kt` | Copies incoming files into the data folder, writes a saved copy to the place the person picked |
| `android/app/src/main/java/ai/nodemode/formdesign/Secrets.kt` | The Android Keystore key that wraps the key of the provider key file |
| `android/app/src/main/java/ai/nodemode/formdesign/Termux.kt`, `android/app/src/main/java/ai/nodemode/formdesign/EngineProvider.kt` | The family's shared copies, only the package line changed |
| `android/app/src/main/AndroidManifest.xml` | The activity and the MIME types it opens: `.fdes` and `.idml` |
| `android/app/build.gradle.kts` | minSdk 34, targetSdk 35, `arm64-v8a`, legacy packaging so the core program is extracted |
| `backend/formdesign_android.py` | Starts the engine on a free port in a thread of the app's process |
| `backend/requirements_android.txt` | The engine's packages on Android |
| `setup/build_android`, `setup/android_wheels.py`, `setup/notices_android.py` | The build, the Android wheels (pydantic-core), the APK's notices |
| `frontend/src/features/android.ts` | The window's side: the form factor, File > Save a Copy to This Device and Send a Copy, the Termux agents and Ollama dock tabs |
| `android/README.md`, `android/HASHOUT_LOG.md` | The Android notes and decisions |

## How it is built

```sh
setup/build_android [VERSION]
```

It writes release-dist/formdesign-VERSION-android-arm64.apk. VERSION defaults to the one in `src-tauri/tauri.conf.json`. It needs Java 17, the Android SDK (`ANDROID_SDK_ROOT` or `ANDROID_HOME`), Node 22, Python 3.13 as `python3.13` and Rust with the `aarch64-linux-android` target; it installs the NDK unless `NDK_HOME` names one. It builds the layout core for Android as jniLibs/arm64-v8a/libformdesign_core.so (a program the engine starts, never linked into the app), the window, the Android wheels, and the APK with Gradle. The APK is signed with the family's release key when `FORMAI_ANDROID_KEYSTORE`, `FORMAI_ANDROID_KEYSTORE_PASSWORD`, `FORMAI_ANDROID_KEY_ALIAS` and `FORMAI_ANDROID_KEY_PASSWORD` are set (the older `FORMPDF_ANDROID_*` names still work), with Android's debug key otherwise.

For releases, formcompiler's `android` extra runs `setup/build_android "$FORMCOMPILER_VERSION"` on ubuntu-24.04 with Node 22, Python 3.13, Java 17 and Rust, and uploads the APK to the draft release. It is marked experimental, so a failure does not block the desktop release ([[Releasing]]). It is a heavy build: run it under the shared build lock on a shared machine.

## What works on Android and what does not

| Area | On Android |
| --- | --- |
| Documents, templates, Make, every panel, export | The same code as the desktop |
| The canvas | WebGPU where the WebView offers it, else WebGL2, else the 2D canvas; the desktop's native GPU canvas is desktop only |
| Opening `.fdes` and `.idml` from Files, Drive, mail or any app, or shared to FormDesign | Works |
| The Assistant with a model provider (Preferences > AI) | Works; keys wrapped by the Android Keystore |
| Claude Code, Codex, OpenCode, Grok Build | In Termux, from the dock's Termux agents tab |
| Ollama | Reached by its address from the Ollama tab |
| Terminals, the desktop agent programs (Claude Code, Chat, Codex, OpenCode, Grok Build, Cursor, Antigravity, Ollama in the dock), the stdio MCP bridge for outside agents | Not on Android: New Terminal, Claude Code, Chat with Claude and the Install commands are not shown |
| Movie export (FFmpeg), document conversion through a word processor | Not on Android; the commands say so |
| Cursor, Antigravity | No Android build; never shown |

None of these rows has a recorded device check in this repository.

## Saving: a known gap

The family rule is that every Android save goes through ACTION_CREATE_DOCUMENT. In FormDesign today only **File > Save a Copy to This Device** does: it hands the active document's saved file to Android's save sheet through the bridge's `save`. **Send a Copy** uses the share sheet (ACTION_SEND). Both need the document saved first.

File > Save, Save As, Export, Package and autosave write into the engine's data folder, which on Android is the app's private storage (files/FormDesign, with the same folders as `~/FormDesign`). Nothing there is visible in the Files app until the person uses Save a Copy to This Device. Exports have no such command: an exported PDF or image stays in the private Exports folder, and `MainActivity.kt` sets no download handler for the WebView, so a browser-style download is not expected to reach the device either. This is a known gap: Save, Save As and Export should go through ACTION_CREATE_DOCUMENT. It is not fixed by this documentation change.

## Form factors

Before its first script runs, the app sets `window.__FORM_PLATFORM__ = {os: "android", form}`, where form is `desktop` (at least 1024 dp wide with a mouse or touchpad), `tablet` (at least 600 dp) or `phone`, and fires `form-platform` when it changes. Desktop keeps the desktop layout; tablet and phone get touch-sized controls; phone gets one column. The full menu row (File to Help) shows on every form factor and scrolls sideways when it does not fit. Resizing a DeX or ChromeOS window, rotating or plugging in a keyboard never reloads the window.

## Termux

The Termux agents tab checks that Termux is installed, asks for Termux's Run commands in Termux permission with an Allow button, asks Termux which of `claude`, `codex`, `opencode` and `grok` it has, and lists only those with a Start button each. When a setup step is missing it shows the two steps instead.

## The contract

1. The window is the same build as on the desktop; Android-only behaviour lives in `frontend/src/features/android.ts` and the Kotlin shell.
2. A command that cannot work on Android is hidden or says so; it never fails silently.
3. The window key is given only to pages from the engine's own address.
4. The shared files (`Termux.kt`, `EngineProvider.kt`) stay identical to the family's except the package line.
5. The version comes from `src-tauri/tauri.conf.json`; there is no Android-only version site.

## Related

[[Architecture]] · [[Desktop]] · [[Agents-and-MCP]] · [[Releasing]] · [[Manual-Android]]
