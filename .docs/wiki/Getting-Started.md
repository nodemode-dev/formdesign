# Getting Started

This page is for running FormDesign from its source folder, and for getting the desktop app and the Android APK. The person's side is in the [[User-Manual]]; the desktop shell is on [[Desktop]] and the Android app on [[Android]].

## Download

- **Desktop app.** Released builds are listed at https://formai.tools/download/ and on formcompiler's release page as `formdesign-vX.Y.Z` (https://github.com/nodemode-dev/formcompiler/releases): macOS (Apple silicon and Intel), Windows x64 and Linux (AppImage, deb, rpm).
- **Android.** The same release carries formdesign-X.Y.Z-android-arm64.apk from formcompiler's experimental Android extra. It installs on Android 14 or later on arm64 devices (tablets, Samsung DeX, Chromebooks, phones). It is new in v0.97.0 and has no recorded device check in this repository; see [[Android]].

## Requirements

| Tool | Version | Why |
| --- | --- | --- |
| Node | 20.19 or newer (22 recommended) | the Vite window |
| Python | 3.12 or newer | the engine |
| Rust | stable (1.92 or newer) | the layout core, which is built from source (`install-core` stops with a message when Rust is missing; it downloads nothing) |
| git | any | cloning the repository; the core has no git dependencies |

Linux desktop builds also need the webview packages: `sudo apt install libwebkit2gtk-4.1-dev librsvg2-dev patchelf`.

## Install and boot

```bash
git clone git@github.com:nodemode-dev/formdesign.git
cd formdesign
./formdesign install   # engine venv, font library, layout core, frontend
./formdesign boot      # engine on 8196 and the window on 5196 together
```

On Windows use `formdesign.bat install` and `formdesign.bat boot`; every command below has the same name there. The first install compiles FormDesign's own layout crates in `native/`, which takes a few minutes. `./formdesign doctor` checks the toolchain, the installs and the ports.

## Every command

| Command | What it does |
| --- | --- |
| `./formdesign` or `boot` | engine (8196) and window (5196) together |
| `install [--lite]` | engine, fonts, core and frontend; `--lite` keeps a core that is already built |
| `install-core` | build formdesign-core from source with cargo |
| `install-fonts` | convert the bundled OFL font library into backend/app/fonts (made by the install, not committed) |
| `install-link` | fetch formlink, which sends work to the other Form apps, by its pin in `backend/formlink.json` (part of the install; `FORMLINK_ARCHIVE` names a local archive) |
| `install-desktop` | PyInstaller, and a check of Rust and the webview libraries |
| `backend`, `frontend` | one side only |
| `build`, `serve` | build the window into `frontend/dist`; serve it from the engine on 8196 |
| `freeze` | freeze the engine and copy it and the core into `src-tauri/binaries` |
| `desktop dev`, `desktop build` | run or bundle the desktop app |
| `make`, `templates` | the command-line Make pass and the template list (see [[Agents-and-MCP]]) |
| `mcp` | MCP over standard input and output, for Claude Desktop and other MCP clients |
| `mcpb check`, `mcpb build DIR` | check the Claude Desktop extension manifest, or write `formdesign-VERSION.mcpb` into DIR |
| `claude` | Claude Code in this terminal with FormDesign's MCP tools attached |
| `build-app` | the same as `./build_app`: the desktop app in one step |
| `agents install`, `agents sync [--check]` | set up Claude Code, Codex, OpenCode, Cursor and Antigravity (`install`); regenerate the harness skill's references, write `agents/manifest.json` and mirror the skills into `.agents/skills` (`sync`, which with `--check` exits 1 and names the file when one is out of date) |
| `doctor`, `counts [--check]`, `clean [--all]`, `help` | checks, README code sizes, clean-up, usage |

## Build

| What | macOS and Linux | Windows |
| --- | --- | --- |
| The window, served by the engine | `./formdesign build`, then `./formdesign serve` | `formdesign.bat build`, then `formdesign.bat serve` |
| The desktop app, in one step | `./build_app` | `build_app.bat` |
| The desktop app, step by step | `./formdesign install-desktop`, then `./formdesign desktop build` | `formdesign.bat install-desktop`, then `formdesign.bat desktop build` |
| The Android APK (Linux or macOS host) | `setup/build_android [VERSION]`, which writes release-dist/formdesign-VERSION-android-arm64.apk | not supported |

The Android build needs Java 17, the Android SDK, Node 22, Python 3.13 and Rust with the `aarch64-linux-android` target ([[Android]]). These are heavy builds; run one at a time on a shared machine.

## Ports

| Service | Address | Notes |
| --- | --- | --- |
| Window (dev) | http://localhost:5196 | Vite, `host: false`, strict port; proxies `/api` and `/mcp` to the engine |
| Engine | http://127.0.0.1:8196 | REST under `/api`, the window socket at `/api/ws`, MCP at `/mcp` |
| Preview | http://localhost:5197 | `vite preview` of the production build |
| Layout core | standard input and output | started and supervised by the engine |

`FORMDESIGN_UI_PORT` and `FORMDESIGN_ENGINE_PORT` move the dev ports; `FORMDESIGN_PORT` moves the engine.

## The data folder

Everything a person makes lives in `~/FormDesign` (or `FORMDESIGN_DATA_DIR`). On Android it is the app's private storage, files/FormDesign, with the same folders. These are folders on the person's computer, not in the repository:

| Folder | Holds |
| --- | --- |
| Projects | saved `.fdes` documents; Projects/Books holds `.fdbook` books |
| Templates | your own templates, any subfolder |
| Brands | brand kits as JSON |
| Queries | your saved Find/Change queries |
| Preflight | your preflight profiles |
| Libraries | your libraries as `.fdlib` files (or `FORMDESIGN_LIBRARIES_DIR`, to share a folder with others) |
| Workspaces, Shortcuts | your saved workspaces and keyboard shortcut sets |
| Profiles | ICC profiles you loaded for proofing |
| Dictionaries | Hunspell dictionaries for spelling in languages other than US English, which is built into the core (`FORMDESIGN_DICT_DIRS` adds more folders) |
| Intake | content packs, uploads, PDFs a layout was made from |
| Exports | exported files, book PDFs |
| Fonts | fonts you add |
| .cache | thumbnails, placeholder art, recovery copies |

The engine reads backend/.env when it exists (never committed; `backend/.env.example` lists every variable).

## First layout in a minute

```bash
./formdesign make article.md photo.jpg --brief "a two page newsletter for the Elm Street garden club" --out newsletter.pdf
```

Or open http://localhost:5196, press Make a layout, drop the same files, write the brief, press Analyse and then Make layout.
