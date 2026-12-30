<p align="center">
  <img src="assets/app-icon/formdesign-256.png" width="128" height="128" alt="FormDesign icon">
</p>

<h1 align="center">FormDesign</h1>

<p align="center">
  <b>Page layout and publishing; magazines, books, reports, print and websites on its own Rust layout engine.</b><br>
  Spreads, threaded stories, styles, tables, vector drawing and templates,<br>
  with an MCP server for agents. Local-first, no account.
</p>

<p align="center">
  <img alt="version 1.0.0" src="https://img.shields.io/badge/version-1.0.0-eef0f4?style=flat-square">
  <img alt="Rust" src="https://img.shields.io/badge/rust-layout%20core-B7410E?style=flat-square&logo=rust&logoColor=white">
  <img alt="TypeScript and Python" src="https://img.shields.io/badge/typescript%20%2B%20python-engine%20and%20window-3178c6?style=flat-square">
  <img alt="macOS, Windows and Linux" src="https://img.shields.io/badge/macOS%20%C2%B7%20Windows%20%C2%B7%20Linux-native-2f7bf5?style=flat-square">
  <img alt="License: Apache 2.0" src="https://img.shields.io/badge/license-Apache--2.0-3a3a3a?style=flat-square">
  <img alt="Status: Live - v1.0.0" src="https://img.shields.io/badge/status-Live%20--%20v1.0.0-2ea043?style=flat-square">
</p>

<p align="center">
  <a href="https://formdesign.formai.tools/"><b>Download FormDesign on formai.tools</b></a> ·
  <a href="#run-it-from-source">Run it from source</a>
</p>

<br>

<p align="center">
  <img src="docs/images/formdesign-hero.png" alt="The Event Poster, Type-Led template open in FormDesign: the poster on the canvas, the Pages panel on the left and document properties on the right" width="100%">
  <br>
  <sub>The "Ink. Paper. People." poster template open in the editor, with the Pages panel and Properties visible.</sub>
</p>

<p align="center">
  <a href="#features">Features</a> · <a href="#everything-in-the-box">In the box</a> · <a href="#built-for-agents">Agents</a> · <a href="#under-the-hood">Under the hood</a> · <a href="#download">Download</a> · <a href="#run-it-from-source">Run from source</a>
</p>

<br>

<table>
  <tr>
    <td width="25%" valign="top"><h3>Own layout core</h3>A Rust core with its own paragraph composer, spreads, parent pages, threaded stories, footnotes and tables.</td>
    <td width="25%" valign="top"><h3>Templates that fill</h3>71 slotted templates; drop in Markdown, Word, PDFs and images with a brief and Make lays them out.</td>
    <td width="25%" valign="top"><h3>Print and web</h3>Export PDF, IDML, EPUB, HTML, PNG, JPEG and SVG, or publish a responsive multi-page website.</td>
    <td width="25%" valign="top"><h3>Agent-ready</h3>The same engine from the window, the CLI and an MCP server with 39 tools.</td>
  </tr>
</table>

<br>

## Features

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/images/formdesign-inspector.png" alt="A text frame selected on the poster, with transform, appearance, character and paragraph controls in the Properties panel" width="100%">
      <br><sub>A headline frame selected, with its Properties on the right.</sub>
      <h3>Inspect and edit anything</h3>
      Transform, appearance, character and paragraph controls follow the selection. Styles, swatches and tables sit in the same column.
    </td>
    <td width="50%" valign="top">
      <img src="docs/images/formdesign-templates.png" alt="The New from Template dialog showing magazine templates with thumbnails and a preview of Feature Spread" width="100%">
      <br><sub>New from Template, filtered to magazines.</sub>
      <h3>71 templates</h3>
      Magazine, newsletter, book, report, print, stationery, ad, web and presentation, each re-skinned by a brand kit.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/images/formdesign-export.png" alt="The Export dialog listing PDF, IDML, EPUB, HTML, website, PNG, JPEG, SVG, text and XML formats, with PDF print options" width="100%">
      <br><sub>The Export dialog, with PDF print options.</sub>
      <h3>Export what the job needs</h3>
      Bleed, crop marks, PDF standards and tagged PDF, or a website your readers open on a phone.
    </td>
    <td width="50%" valign="top">
      <h3>The Make pass</h3>
      Intake reads your files and brief, ranks templates, fills the slots, threads the article across pages and reports what is still sample text.
    </td>
  </tr>
</table>

## Everything in the box

<table>
  <tr>
    <td width="33%" valign="top"><h4>399 layout commands</h4>Spreads and parent pages · Threaded stories · Styles · Tables · Footnotes · Books · Track changes · Preflight · Find/Change · Libraries</td>
    <td width="33%" valign="top"><h4>41 tools</h4>Selection · Type · Pen · Shape Builder · Curvature · Knife · Gradient mesh · Artboards · Hand · Zoom</td>
    <td width="33%" valign="top"><h4>Formats</h4>Opens: Markdown, Word, RTF, HTML, CSV, spreadsheets, PDF, SVG, images · Saves: PDF, IDML, EPUB, HTML, PNG, JPEG, SVG, website</td>
  </tr>
</table>

## Built for agents

The window, the CLI and the MCP server drive the same engine, and the MCP server exposes 39 tools and five task prompts.

```sh
./formdesign make article.md photo.jpg --brief "Square ad for Northlight" --out ad.png   # intake, template, fill, export
./formdesign templates                       # list the 71 templates
./formdesign tool preview '{"page": 1}'      # call any MCP tool from a shell
./formdesign cli list                        # the shared command catalogue; run any command by id
./formdesign run mcp                         # MCP server on stdio for Claude Code, Codex, OpenCode, Cursor, Antigravity and Grok Build
./formdesign run mcp --check                 # one line: the server's version and how many tools it lists
./formdesign mcpb build .                    # the same server as a Claude Desktop extension (.mcpb)
```

`.mcp.json`, `.codex/config.toml` and `.cursor/mcp.json` are already wired in this repo. `./formdesign agents install` registers it for your account. See [`AGENTS.md`](AGENTS.md). In the window, the terminal dock (Window > Show Terminal) holds shell tabs, Claude Code tabs that run your own `claude` with FormDesign's tools attached, tabs for Codex, OpenCode, Grok Build, Cursor, Antigravity and Ollama, Chat with Claude and the Assistant; a program that is not installed gets an Install button that runs its maker's installer in a dock tab. The installed app's engine answers `formdesign-engine mcp` on stdio too. Window > Agent Connect decides what outside agents may do. Preferences > Interface has 26 themes (FORM-DARK first) and the interface size, 75 to 150% or any size from 50 to 200%.

### Providers and the Assistant

Preferences > AI chooses the language model behind the Assistant, Generate Alt Text, Auto Style and the other AI tools: OpenCode (its endpoint picked per model), OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio, or any OpenAI-compatible provider of your own, with List models. Keys go to the system keychain, or where there is none to an encrypted file in FormDesign's data folder (mode 0600), never into a document. AI is off until you turn it on.

### Menus and the titlebar

On Linux and Windows FormDesign draws its own titlebar: icon, menus, the document's name and the window buttons, with resize edges on Linux. On Linux, Preferences > Interface > "Use the desktop's titlebar" (also in View) gives the window back to your desktop's titlebar, with FormDesign's menus in a row under it. On macOS the menus are in the menu bar at the top of the screen only.

## Android

FormDesign for Android runs on Android 14 or newer (64-bit Arm): tablets, Samsung DeX, Chromebooks and phones. It is the same window, engine and layout core: Chaquopy runs the engine inside the app and the layout core is built for `aarch64-linux-android` and carried in the APK as its own program. Wide windows with a mouse keep the desktop layout, tablets and phones get touch-sized controls, phones one column, and the full menu row scrolls sideways when narrow. `.fdes` and `.idml` files open from any app; File > Save a Copy to This Device and Send a Copy hand them back. The agent dock has the Assistant and a Termux agents tab that starts Claude Code, Codex, OpenCode or Grok Build inside Termux when they are installed there, and an Ollama tab that reaches Ollama by its address and sets the Assistant to one of its models. Terminals inside FormDesign, the dock's desktop agent programs, the stdio MCP bridge, the native GPU canvas, movie export and word processor conversion are desktop only and say so. Build it with `setup/build_android`; see [`android/README.md`](android/README.md).

## Under the hood

- **Layout core:** a Rust workspace (`formdesign-core` over model, text, render, engine, interchange and gpu crates) talking JSON lines to the engine.
- **Engine:** FastAPI service with intake, templates, the Make pass, MCP, and the window socket at `/api/ws`.
- **Window:** vanilla TypeScript and Vite, tiled rendering of the core with overlays, in 26 languages.
- **Desktop:** Tauri 2 shell with the engine and the core as sidecars.
- **Android:** a Kotlin shell with Chaquopy running the engine, the core built for `aarch64-linux-android`, and an Android WebView showing the window.
- **Tested:** backend tests (exports, templates, Make, MCP, consent, the window key, the saved-choice seal, sockets, boot, the agent manifest) and a window test suite.

<!-- formbench:start -->
## FormBench

<p>
  <a href="https://formai.tools/benchmarks/formdesign/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://formai.tools/benchmarks/formdesign/score-dark.svg">
      <img src="https://formai.tools/benchmarks/formdesign/score.svg" alt="FormDesign's current FormBench scores: Parity and Beyond" width="720">
    </picture>
  </a>
</p>

How FormDesign compares with what it replaces and with its open rivals, check by check: [formai.tools/benchmarks/formdesign](https://formai.tools/benchmarks/formdesign/). The picture always shows the newest scores.
<!-- formbench:end -->

## Download

| Platform | Download | Release |
|---|---|---|
| macOS | [Download FormDesign for macOS](https://formai.tools/get/formdesign/macos) | [FormDesign releases on FormCompiler](https://github.com/nodemode-dev/formcompiler/releases?q=formdesign-v&expanded=true) |
| Windows | [Download FormDesign for Windows](https://formai.tools/get/formdesign/windows) | [FormDesign releases on FormCompiler](https://github.com/nodemode-dev/formcompiler/releases?q=formdesign-v&expanded=true) |
| Linux | [Download FormDesign for Linux](https://formai.tools/get/formdesign/linux) | [FormDesign releases on FormCompiler](https://github.com/nodemode-dev/formcompiler/releases?q=formdesign-v&expanded=true) |

All FormDesign builds are compiled and released from [FormCompiler](https://github.com/nodemode-dev/formcompiler); this repo holds the source.

## Demo

[`demo/index.html`](demo/index.html) is an offline demo that opens from `file://` or any static server and shows the real FormDesign window on "The Island Press", a three-page magazine feature in threaded columns with a drop cap, a pull quote and paragraph styles: its pages and spreads, page navigation, zoom, menus, panels and workspaces. FormDesign's layout core is native code that does not run in a browser, so the page replays engine answers recorded from the real engine for this demo (document state, layout, panels' data and page pictures at 100% and 200%); editing, saving, export, Make and the assistant answer that they need the FormDesign engine. See [`demo/README.md`](demo/README.md). Two more pages of the same window link to each other and to it from the status bar:

- [`demos/event/index.html`](demos/event/index.html): an event poster, "Quay Lights", made from a short brief. See [`demos/event/README.md`](demos/event/README.md).
- [`demos/report/index.html`](demos/report/index.html): an annual review, "Harbour Trust Annual Review", laid out from one Markdown file. See [`demos/report/README.md`](demos/report/README.md).

The same three demos open inside the app from Home, from Help > Demos, or with the `ui.demo.magazine`, `ui.demo.event` and `ui.demo.report` commands, each as a new document.

## Run it from source

Prefer it in your browser, or want to contribute? Run the web UI straight from this repo.

**Requires:** Node 20.19 or newer, Python 3.12 or newer, Rust stable, 1.92 or newer (for the layout core), git.

```sh
git clone git@github.com:nodemode-dev/formdesign.git
cd formdesign
./formdesign install     # engine venv, layout core, font library, frontend (Windows: formdesign.bat)
./formdesign boot        # web UI at http://localhost:5196, engine on http://127.0.0.1:8196
```

The first `install` compiles the layout core, which takes several minutes. `./formdesign doctor` checks the toolchain and ports. `./formdesign desktop dev` opens the desktop window instead; `./build_app` bundles it. Settings live in `backend/.env` (see `backend/.env.example`).

> [!IMPORTANT]
> **Status:** live. FormDesign is built and released for macOS, Windows and Linux. Opening .indd files, stock photo search, DWG drawings and .ai or PSD artwork are not supported; work on existing PDFs belongs to FormPDF.

**Contributing:** branch from `main`, keep changes to source here, and leave packaging and releases to FormCompiler. See [`.docs/BRANCHING.md`](.docs/BRANCHING.md) and [`AGENTS.md`](AGENTS.md).

Repository: `native/` (Rust layout core), `backend/` (FastAPI engine), `frontend/` (Vite window), `src-tauri/` (desktop shell), `setup/` (scripts), `docs/` (manual, template format).

Docs: [`.docs/wiki`](.docs/wiki) · Agents: [`CLAUDE.md`](CLAUDE.md), [`AGENTS.md`](AGENTS.md) · Contributing: [`.docs/BRANCHING.md`](.docs/BRANCHING.md)

<br>

---

## Maintainers

| Maintainer | Role |
|---|---|
| [@nodemode-ai](https://github.com/nodemode-ai) | Owner |
| [@gbarnai](https://github.com/gbarnai) | Co-owner |

Code owners are set in [`.github/CODEOWNERS`](.github/CODEOWNERS).

## License

FormDesign is licensed under the Apache License 2.0 ([`LICENSE`](LICENSE), SPDX `Apache-2.0`). Copyright 2026 NodeAgentc, Inc. Third-party notices: [`NOTICE.md`](NOTICE.md) (what each work is and why) and [`THIRD-PARTY-NOTICES.txt`](THIRD-PARTY-NOTICES.txt) (the full licence texts, generated by `setup/notices.py`).

<sub>FormDesign names file formats by their extension and no other application. Product names a person may associate with those formats are the trademarks of their owners; FormDesign is not affiliated with or endorsed by any of them.</sub>
