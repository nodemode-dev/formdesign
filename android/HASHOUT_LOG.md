# android HASHOUT_LOG

Living log for the Android shell, v0.97.0. The Kotlin carries no comments; the reasons live here, anchored by file and symbol.

## Org navi map

```
settings.gradle.kts, build.gradle.kts   one app module; AGP 8.13.2, Kotlin 2.2.21, Chaquopy 17.2.0, Gradle 8.14.3
app/build.gradle.kts                    version from src-tauri/tauri.conf.json or -PformdesignVersion, arm64-v8a, minSdk 34, signing, staged jniLibs, chaquopy block
app/src/main/AndroidManifest.xml        one activity, .fdes and .idml VIEW and SEND filters, FileProvider, EngineProvider, loopback-only cleartext
app/src/main/java/ai/nodemode/formdesign/  FormdesignApp, Engine, MainActivity, Files, Secrets, Termux and EngineProvider (shared copies)
staged/                                 written by setup/build_android, never committed: python sources, jniLibs, wheels, venv, site
```

## 1. FormPDF's shell, with the layout core as its own program · v0.97.0, logged 2026-12-15 (the whole folder; Engine.whenReady; backend/formdesign_android.py)

kind: feat · logged: v0.97.0 · 2026-12-15

The shell is FormPDF's (contract C5) with FormDesign's names, its file types and one addition: FormDesign's engine needs its layout core, `formdesign-core`, a separate Rust program it talks to over standard input and output. The core is pure Rust (no C libraries), so `setup/build_android` builds it with the NDK's clang for `aarch64-linux-android` and stages it as `jniLibs/arm64-v8a/libformdesign_core.so`. Android 10 and newer refuse to run a program from an app's writable storage, so the core ships inside the APK and the manifest sets `extractNativeLibs="true"` with legacy packaging, which puts it in the app's native library folder as an executable file. `Engine` passes `applicationInfo.nativeLibraryDir` to `formdesign_android.start`, which sets `FORMDESIGN_CORE` to that file; `config.core_binary()` already honours it first, so the engine starts the core the same way it does on a computer.

## 2. The window key, the form factor and files · v0.97.0 (MainActivity.open, reform, take, Bridge)

As FormPDF: the key reaches only pages from the engine's origin through a document-start script; `__FORM_PLATFORM__` is set the same way and re-sent with `form-platform` when the screen width or a mouse changes; incoming `.fdes` and `.idml` files are copied into `FormDesign/Inbox` and handed to `window.__formdesignOpen`. FormPDF's print adapter is not carried; FormDesign prints by exporting a PDF. `Bridge.save` and `Bridge.share` take only files inside the app's `FormDesign` folder.

## 3. Termux, the engine provider and provider keys · v0.97.0 (Termux.kt, EngineProvider.kt, Secrets.kt)

`Termux.kt` and `EngineProvider.kt` are the family's reviewed copies with only the package line changed: no permission of our own, the provider answers only same-signer callers, and `EngineProvider.clear()` runs when the engine fails to start or its server thread ends. `Termux.start` gets `FORMDESIGN_URL` (the engine's address), single-quoted by the shared file. `Secrets.kt` holds the Android Keystore AES-GCM key under the alias `formdesign-provider-keys` and only wraps and unwraps the 256-bit data key of `provider-keys.sealed` (`files/keys/provider-keys.wrapped`); `backend/app/services/providers.py` calls it through Chaquopy and does the AES-GCM of the file itself, so provider keys are never kept only in memory and never in plain text. `wrap` makes the Keystore key only when there is none, and the engine calls it only when neither the wrapped key nor the sealed file exists. `unwrap` never makes a key: a missing Keystore key, a short blob or a failed decrypt throws an `IllegalStateException` with a plain sentence, which stops the engine's start (contract C5, KEY STORAGE (c)).

## 4. Shared files and saves · v0.99.2, logged 2026-12-25

One intake per open, a failed save is reported, a retry is offered and file names are kept. The Kotlin compiles against stand-ins; not run on a device.
