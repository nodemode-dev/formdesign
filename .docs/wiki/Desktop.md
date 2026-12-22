# Desktop

The desktop app is a Tauri 2 shell around the same engine and window the browser build uses. It ships two sidecars: the engine frozen with PyInstaller (with the built window, the template library and the font library inside it) and the layout core binary.

## Source

| Path | What lives there |
| --- | --- |
| `src-tauri/src/main.rs` | the shell: splash, starting the engine sidecar with the core's path, reading the engine's port, opening the main window, the updater |
| `src-tauri/tauri.conf.json` | product name, identifier `ai.nodemode.formdesign`, the splash window, bundle targets, file associations, the updater endpoint |
| `src-tauri/tauri.updater.conf.json` | merged in for signed release builds: turns on updater artifacts |
| `src-tauri/capabilities/default.json` | core permissions only; the window talks HTTP and WebSocket to its engine |
| `src-tauri/entitlements.plist` | macOS hardened-runtime entitlements for the frozen Python engine |
| `src-tauri/icons/` | resizes of the owner's master `assets/formdesign_icon_macos.png`, as are the `assets/formdesign_*.png` icons and the window's favicons; `assets/icon_src/README.txt` gives the derivation (its older generator scripts draw the previous icon and are not run) |
| `src-tauri/binaries/` | `formdesign-engine-[triple]` and `formdesign-core-[triple]`, written by `./formdesign freeze` (ignored by git). On Windows also the folder `formdesign-engine-files`: the engine there is one folder and does not unpack itself at each start |
| `src-tauri/tauri.windows.conf.json` | merged in on Windows only: ships `formdesign-engine-files` beside the engine |
| `src-tauri/src/window_store.rs` | keeps the main window's saved settings when the engine starts on another port |
| `backend/formdesign_engine.py` | the engine's frozen entry and `--selfcheck` |
| `setup/freeze_backend`, `setup/install_desktop`, `setup/desktop_dev`, `setup/desktop_build` (and their Windows batch twins) | the build scripts |
| `frontend/public/splash.html` | the splash shown while the engine starts |
| `frontend/src/ui/caption-buttons.ts`, `frontend/src/ui/native-menu.ts` | FormDesign's own title bar buttons on Windows and Linux, and the macOS menu bar built from the same menus |
| `frontend/src/ui/desktop-entry.ts`, `frontend/src/ui/desktop-session.ts` | the Linux AppImage's applications-menu entry, and the quit and unsaved-changes handling of the desktop session |

## Title bar and menus by platform

| Platform | Title bar | Menus |
| --- | --- | --- |
| macOS | the system title bar | only in the menu bar at the top of the screen (since v0.97.0; Menus in Window is gone) |
| Windows | FormDesign's own (since v0.97.0): icon, menus, the document's name and the window buttons | in the title bar |
| Linux | FormDesign's own, with resize edges; "Use the desktop's titlebar" (Preferences > Interface, and View) brings back the desktop's frame with the menus in a row under it | in the title bar, or in a row under the desktop's frame |

On Linux the AppImage adds FormDesign to the applications menu on its first start (v0.95.0); a notice offers Remove, and Preferences > Interface has "Add to the applications menu (AppImage)". The AppImage restarts with the system's Wayland libraries when its own cannot open a display; `FORMDESIGN_BUNDLED_WAYLAND=1` keeps the bundled copies. Windows and Linux have File > Quit FormDesign, and quitting with unsaved changes asks Save, Don't Save or Cancel for each document (v0.96.0).

## Start-up

1. The splash opens (360 by 180, no decorations).
2. The shell starts `formdesign-engine` with `FORMDESIGN_PORT=8196` and `FORMDESIGN_CORE` pointing at the `formdesign-core` binary beside the app.
3. The engine takes 8196 if it is free, or a free port if not, and uvicorn logs the address. The shell reads the port from that line.
4. The main window opens at 90 percent of the screen (at least 1100 by 700) on `http://127.0.0.1:[port]`, and the splash closes.
5. If the engine never reports a port, the shell shows a dialog and exits. Quitting the app stops the engine, which stops the core.

## Building

```bash
./formdesign install-desktop        # PyInstaller; checks Rust and, on Linux, the webview packages
./formdesign desktop dev            # run against a frozen engine (freezes first if needed)
./formdesign desktop build          # bundles in src-tauri/target/release/bundle
./formdesign desktop build --bundles deb     # one format only
```

Windows uses `formdesign.bat install-desktop` and `formdesign.bat desktop build`; the batch scripts handle the `venv\Scripts` layout. `./formdesign freeze` alone rebuilds the sidecars and runs the engine's self-check, which reports whether the window, templates and fonts made it into the archive.

| Platform | Bundles | Built and run so far |
| --- | --- | --- |
| Linux x64 | `.deb`, `.rpm`, `.AppImage` | `.deb` built and launched (v0.6.0) |
| macOS arm64 | `.dmg`, `.app` | by formcompiler only |
| Windows x64 | `.msi`, NSIS `-setup.exe` | by formcompiler only |
| Android arm64 | `.apk` | by formcompiler's experimental Android extra only ([[Android]]) |

## Contract

- The window inside the app is the same build as the browser's; desktop-only behaviour goes in `src-tauri/src/main.rs`, not in the frontend.
- Everything the engine reads at run time must be added to the freeze (`--add-data` in `setup/freeze_backend` and its Windows batch twin) and reported by `--selfcheck`.
- No signing keys in the repository. Signing and the updater key come from formcompiler's GitHub secrets (see [[Releasing]]).
