# Android and touch

FormDesign for Android is new in v0.97.0. It is the same window as on a computer, for tablets, Samsung DeX, Chromebooks and phones. It has not yet been checked on a device by the FormDesign project: treat it as a test version. Part of the [[User-Manual]]; the developer's page is [[Android]].

## Installing

1. You need Android 14 or later on a 64-bit Arm (arm64) device, and a recent Android System WebView (an older one shows a message asking you to update it).
2. Download formdesign-X.Y.Z-android-arm64.apk from the release (formai.tools/download, or formcompiler's release page).
3. Open it and allow your browser or file manager to install apps when Android asks.

## Layouts by screen

| Screen | Layout |
| --- | --- |
| A wide window (1024 dp or more) with a mouse or touchpad: DeX, Chromebooks, large screens | the desktop layout |
| A tablet (600 dp or more) | touch-sized controls |
| A phone | touch-sized controls, one column |

The full menu row (File to Help) shows on every screen and scrolls sideways when it does not fit. Resizing, rotating or plugging in a keyboard never reloads the window.

## What works

Documents, templates, Make, every panel and export work as on a computer. The canvas uses WebGPU where your device has it, else WebGL2. The Assistant works with a model provider from Preferences > AI.

## What is not on Android

Terminals inside FormDesign, the agent programs in the dock (Claude Code, Chat, Codex, OpenCode, Grok Build, Cursor, Antigravity), the bridge for outside agents, movie export and conversion through a word processor. Their commands are not shown, or say so.

## Opening files

Open a `.fdes` or `.idml` file from Files, Drive, a mail attachment or any app, or share one to FormDesign.

## Saving: what to expect

- **File > Save** saves inside the app's own storage. Other apps cannot see it there.
- **File > Save a Copy to This Device...** opens Android's save sheet (ACTION_CREATE_DOCUMENT): pick a folder (Downloads, a cloud drive, an SD card) and a name, then Save. The document must be saved first.
- **File > Send a Copy...** opens Android's share sheet.
- **Exports** (PDF, images, websites) are written to the app's private Exports folder, and there is no command yet to save them to the device. This is a known gap; for now, export on a computer when you need the file elsewhere.

## Agents on the device (Termux)

1. Install Termux.
2. Open the dock and choose the Termux agents tab. Press Allow to give FormDesign Termux's Run commands in Termux permission.
3. The tab lists the agent programs Termux has (Claude Code, Codex, OpenCode, Grok Build), each with a Start button. Until Termux is ready it shows the two setup steps instead.

The Ollama tab shows the address from Preferences > AI, lists the models the server answers with, and Use sets the Assistant to one of them.

## Touch

Tap a tool, then tap or drag on the page. Single-key tool shortcuts need a keyboard; plug one in, or use the tool rail and menus.
