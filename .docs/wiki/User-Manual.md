# User Manual

This is the manual for the person laying out documents with FormDesign: magazines, newsletters, books, reports, flyers, posters, menus, cards, ads, web pages, emails and slides. It describes FormDesign v0.98.0 on macOS, Windows, Linux and Android.

The repository's own manual, [`docs/MANUAL.md`](https://github.com/nodemode-dev/formdesign/blob/main/docs/MANUAL.md), is the long form of every section; these pages follow it, bring it up to v0.98.0 and split it by area. Where the two disagree, these pages follow the code: for example, the old manual's Preferences > Agents is now Preferences > Plugins, the old Print dialog is the Print window of v0.98.0, and the Assistant, autosave and the Android app are new.

## How to read these pages

- Keys are written for Windows and Linux (`Ctrl`). On macOS use `Cmd` for `Ctrl` and `Option` for `Alt`.
- Menu paths are written File > Export. Every menu command is also in Edit > Search... (`Ctrl+K`).
- Labels are written exactly as FormDesign shows them in English. The window speaks 23 languages (Preferences > Interface > Language).

## The pages

| Page | What it covers |
| --- | --- |
| [[Manual-Getting-Around]] | Starting, the home screen, the workspace, panels, workspaces, Preferences, themes and Interface Size |
| [[Manual-Menus]] | Every menu and what is in it |
| [[Manual-Make]] | Making a layout from your files and a brief, the report and the Slots tab, brand kits, layouts from a PDF |
| [[Manual-Text]] | Typing, threading, styles, Glyphs, Tabs, the Story Editor, Find/Change, spelling, review, tables, long documents |
| [[Manual-Objects-and-Drawing]] | Frames, images and links, image editing, drawing and paths, colour and swatches, rulers and guides, pages and parents |
| [[Manual-Output]] | Preflight and proofing, exporting, the Print window, websites and Publish Online, books, interactive documents, XML, libraries |
| [[Manual-Files]] | Saving, autosave, versions, recovery, the file formats FormDesign opens and writes, where files live |
| [[Manual-Agents]] | The dock, Claude Code, the Chat, the Assistant and its model providers, Agent Connect, connecting outside agents |
| [[Manual-Android]] | Installing the APK, layouts by screen, what works, saving a copy to the device, Termux |
| [[Manual-Keyboard]] | The most used keys, and how to change them |
| [[Manual-Tasks]] | Step by step: a newsletter from an article, a flyer, a website, a book, printing a booklet, letting an agent finish a layout |

## Desktop, browser and Android

| | Desktop app | Browser (from the source folder) | Android |
| --- | --- | --- | --- |
| Start | Open the app | `./formdesign boot`, then http://localhost:5196 | Open the app |
| Menus | macOS: the menu bar at the top of the screen. Windows and Linux: FormDesign's own title bar | In the window | In the window, scrolling sideways when narrow |
| Exports | to a file you choose, or the Exports folder | download, or the Exports folder | the app's private Exports folder (see [[Manual-Android]]) |
| Agent programs in the dock | Yes | Yes | Through Termux only |
| Quit | File > Quit FormDesign (Windows and Linux), the app menu on macOS | close the tab | Android's recents |

## Getting help

Help > About FormDesign shows the version; Help > Demos opens three prepared documents. [[Troubleshooting]] lists known problems and their fixes.
