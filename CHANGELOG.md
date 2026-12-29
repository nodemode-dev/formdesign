# Changelog

Every release of FormDesign, newest first. Versions follow semver; tags read `v*.*.*`.

## 1.0.0 · 2026-12-26

Added

- Artwork: Object > Artwork > New Artwork opens a drawing editor over the page, with drawing tools, layers, colour and the fonts of your layout. Done puts the drawing on the page and Cancel changes nothing. Double-click it to edit it again. Objects drawn on the page can be opened the same way and become artwork.
- SVG drawings can be placed and stay vectors on the page and in PDF export, in a frame you crop, fit and relink like a picture. Edit Artwork turns one into artwork.
- File > Send To hands the selection, the page or the document to another Form app on the same computer. Object > Edit in FormVis sends a placed picture there, and Edit in FormPath a drawing with its layers. Both apps must be running a version that has Send To; an installed one that is closed opens first. Nothing leaves your computer.
- What another Form app sends waits in a notice with Open, Place and Decline. When a piece you sent out comes back, Replace puts it in its frame with the same crop and position in one undo step. A document another app wants back has File > Send Back.
- `.cdr` and `.cmx` drawings can be placed, one page at a time. FormDesign offers to install the separate program that reads them with the first such file. There is one for macOS, for Windows and for Linux on 64-bit Intel or AMD, and FormDesign says so when there is none for your computer. In testing it opened files up to version 15 of the format; newer ones are untested. FormDesign does not write these formats.
- Agents have one more tool, `send_to`, 39 in all.

Changed

- PDF export draws a blended or isolated group as one picture, as the canvas does. Its objects were blended with each other.
- SVG export writes masks.
- Building the layout core from source needs Rust 1.92 or newer.

Fixed

- With two documents open, the second one could show and export the first one's pictures.
- A tab could show another document's page after a second document was opened.
- A copy of a masked group uses its own mask.

Not verified: macOS, Windows, Android, and an installed package.

## 0.99.2 · 2026-12-25

New

- Help, Check for Updates in the desktop app. It downloads first and asks about unsaved documents before it installs, at start too.
- Define Text Variables has Heading On Page: a running header shows the first or the last heading on its page.

Changed

- Saving asks before it replaces a file that is already there.
- Export no longer shows the Transparency flattener, Compress images, Spreads and IDML Embed images options, which did nothing.
- A second start of the desktop app opens its files in the running window.
- Data merge takes every record asked for, from a source of up to 100,000 rows, and says where to go on when one document cannot hold them all.
- A data source loaded in this version is not seen by 0.99.1 and earlier, and saving the document there drops it. Older documents open with their data source.
- A right click on selected text offers the system menu again.

Fixed

- A tab switch, a Make run or a restart of the layout engine can no longer put one document's content into another's file.
- Failed or interrupted saves and exports no longer leave half-written files or an empty version history.
- Chinese, Japanese and Korean can be typed into text.
- On the desktop, opened and placed files are your own files, not copies.
- Pictures, swatches, styles, links, bookmarks and sections stay attached through edits, duplicates and page moves.
- Running headers show the heading of their own page; tables and page breaks flow where they should.
- PDF, HTML, EPUB, IDML, XML and text exports keep more of the document: links, bookmarks, tables, footnotes, styles, CMYK gradients and type on a path. IDML and fixed-layout EPUB say what they cannot carry.
- Data merge fills tables, keeps threading and says when records or pictures were left out. Preflight lists links and buttons that point at a deleted page.
- The installed app has its plug-in catalogue and command descriptions again.
- On Windows, programs opened from FormDesign stay open when it closes, and a message says so if the layout engine stops.
- In a browser tab at other interface sizes, menus and popups open where you click.
- AI agent, terminal dock (shared version 2.4.2), AppImage, Windows install and Android fixes.

## 0.99.1 · 2026-12-23

Fixed

- Right-clicking the window no longer opens the browser's menu (Back, Refresh, Save as, Print). Text fields and the terminal keep Cut, Copy and Paste, and FormDesign's own right-click menus work as before.
- The same goes for the inside of a plug-in's panel in the desktop app.

## 0.99.0 · 2026-12-21

Added

- An AI agent can list FormDesign's tools while its window is closed: `formdesign-engine run mcp`, or `./formdesign run mcp` from a source copy. A tool that needs the window opens FormDesign. `run mcp --check` prints one line that says it works. The older `mcp` still works.
- Menus work from the keyboard: Alt goes to the menu bar, Alt with a letter opens a menu, the arrow keys move, Enter chooses and Escape closes. Right-click menus take the same keys.
- All 26 themes of the Form apps; FormDesign's own looks follow under More looks.
- Home: open documents are listed in the side panel, recent files come before the demos, and Help and Preferences are at the foot. Double-click the panel's edge to reset its width.
- Preferences has "Show agent dock tour again".

Changed

- Preferences: drag either of the two joined panels, move through the sections with the arrow keys, and press Ctrl+comma (Cmd+comma on a Mac) to close it again.
- The agent dock's tour shows once, the first time you open the dock, and stays away after restarts and updates.
- Looking at the AI settings no longer reads your saved keys from the system's password store each time.

Fixed

- Windows: two ways a start could hang are closed. The engine no longer asks the system information service (WMI), which may never answer, and nothing it loads or starts can wait on the pipe to its window, which stopped FormWav on one PC. Neither was reported for FormDesign. The engine is installed as a folder that does not unpack itself at every start.
- The desktop app keeps your theme, panels and other window settings when its engine starts on another port.
- The List models button in the AI settings was drawn over the head of Preferences.

Not verified: the Windows changes on a real Windows PC, macOS, and an installed package.

## 0.98.1 · 2026-12-17

Fixed

- Dragging and typing on a full document feel quicker. Each drag step or keystroke used to make every panel that follows the document list refresh, and the Workflow panel ask the engine for its whole overview, so those requests queued in front of the canvas updates. On a 16-page test document with about 700 objects (CPU slowed 4x), a dragged object now updates 28 or 29 times instead of 23 to 25 during the same drag, and typed text reaches the page in a median 291 to 367 ms instead of 418 to 488 ms.
- The rulers no longer make the browser recalculate styles on every mouse move.
- Vite 8.3.8 for building the window, so the dependency audit passes again (GHSA-p4f5-76q4-ffq7).

## 0.98.0 · 2026-12-15

Added

- File > Print opens a new Print window (issue #24). A preset row and the printer list sit at the top, five sections on the left (General, Setup, Marks and Bleed, Output, Summary) and a preview of the sheet under them.
- Setup sets the paper size, the orientation (portrait, landscape and both reversed), the scale as a percent or Scale to fit, and where the page sits on the sheet. The printer receives these with the job.
- Collate and Reverse order for several copies.
- Print presets: Save Preset keeps the settings under a name, [Default] starts over, and the window opens with the settings you used last.
- The Summary section lists every setting before you print, and the preview says when part of the page falls off the sheet.
- `file.print` takes `paper`, `orientation`, `scale`, `position`, `collate` and `reverse`, for agents and the command line.

Changed

- Print no longer shows the raw parameter form with "bool" and "[plate names]". Every mark, the bleed and the inks to separate have their own controls.
- When no printer is found, the printer list says so and Print saves the pages as a PDF, as before.

## 0.97.0 · 2026-12-15

Added

- FormDesign for Android: tablets, Samsung DeX, Chromebooks and phones on Android 14 or newer (64-bit Arm). It is the same window, engine and layout core as the desktop app. A wide window with a mouse keeps the desktop layout; tablets and phones get touch-sized controls, phones one column, and the full menu row scrolls sideways when it does not fit. Open a `.fdes` or `.idml` file from any app, and use File > Save a Copy to This Device or Send a Copy to hand it back.
- On Android the agent dock has a Termux agents tab: it starts Claude Code, Codex, OpenCode or Grok Build inside Termux when Termux has them, and shows the two setup steps when it is not ready yet. Terminals inside FormDesign, the dock's desktop agent programs, the MCP bridge for outside agents, movie export and word processor conversion stay on the desktop: their commands are not shown on Android, and the rest say so.
- On Android the dock has an Ollama tab. It reaches Ollama at the address in Preferences > AI, on another computer or in Termux, lists its models, and Use sets the Assistant to one of them.
- Preferences > AI offers OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama and LM Studio, plus Add a provider for any other OpenAI-compatible service, with List models. OpenCode sends each model to the endpoint it answers on. Your earlier AI setting and keys move over by themselves.
- OpenCode and Ollama join the agent dock, More agents and the Install commands. OpenCode tabs are connected to FormDesign's tools. When an Ollama server answers at the address you gave, the dock says so.
- The dock has an Assistant tab beside the agents.
- `./formdesign agents install` sets up OpenCode too, with FormDesign's MCP server and skills.
- On Linux and Windows FormDesign draws its own titlebar: icon, menus, the document's name and the window buttons, with resize edges on Linux. On Linux, "Use the desktop's titlebar" (Preferences > Interface, and View) brings back your desktop's titlebar, with FormDesign's menus in a row under it.
- The installed app answers `formdesign-engine mcp` on stdio, so an agent can start FormDesign's MCP server from the installed app without the source folder.

Changed

- Grok is shown as Grok Build.
- On macOS the menus are only in the menu bar at the top of the screen. Menus in Window is gone, and no menu row shows in the window, even for a moment at start.

Fixed

- API keys are no longer kept in plain text in `ai.json`. They go to the system keychain, or where there is none to a file in FormDesign's data folder that only you can read, encrypted with AES-GCM under a key kept in another folder (on Android, protected by the Android Keystore). They are sent only to the provider's own address. A key leaves `ai.json` only once it is safely stored, and if the key file cannot be opened FormDesign says so plainly instead of losing your other keys.
- The window buttons and the titlebar are right from the first frame. The desktop's titlebar no longer shows first and then disappears.
- Every new word in this release is translated in all 23 languages.

## 0.96.0 · 2026-12-14

Added

- Autosave: every 2 minutes, each open document that has a file and unsaved changes is saved to that file, including documents in background tabs. Preferences > General > Autosave sets the interval (every 1, 2, 5, 10 or 15 minutes) or turns it off. A document on a drive that is not connected is skipped until the drive is back.
- Every autosave is kept in the document's Version History, marked Autosaved. The last 30 autosaves are kept apart from your own saves and named versions, so they never push those out.
- When FormDesign closed without saving (a crash, a forced quit, a power cut), the next start offers to recover the unsaved changes. A document that was never saved is recovered too.

Fixed

- Quitting or closing FormDesign with unsaved changes asks first. Closing the window, Cmd+Q or Ctrl+Q, the Dock's Quit and a log-out offer Save, Don't Save or Cancel for each unsaved document, as closing a tab does; Cancel keeps FormDesign open. Windows and Linux have File > Quit FormDesign.
- A .fdes (or .idml, or another layout file) dragged onto the desktop app opens. On Windows the drop did nothing; on macOS and Linux it opened a copy, so Save asked for a new location. Dropped files now open from where they are and save back to the same file. Dropped on Home with the Make dialog showing, the document opens in front.
- Double-clicking a .fdes or .idml, Open With FormDesign, or dropping one on the Dock icon opens it, including when FormDesign is not running yet.
- Unsaved work from a crash is no longer lost when you start editing in the next session. The recovery copies are kept aside until you recover them. Before, the first recovery save of the new session could overwrite or clear them.
- A save no longer marks an edit made while the file was being written as saved.

## 0.95.1 · 2026-12-11

Fixed

- In a browser tab at 125% or 150% interface size, menu-bar menus open right under their titles, submenus such as View > Interface Size open beside their row or flip to its left and stay inside the window, and right-click menus keep the pointer at their corner. The desktop app and 100% are unchanged.
- In a browser tab at 125% or 150% interface size, the title bar folds its zoom buttons, the Make label and then undo and redo at the same widths as the desktop app, so the File to Help menu titles are no longer drawn under the title bar's tools.
- `./formdesign i18n keys` collects every string the window shows that its tables translate (Preferences group notes, the applications menu sentences, the dock's labels and sentences, toast pairs, dialog titles), so regenerating keys.json no longer drops any. 82 strings that showed in English in every language (Agent access, Unsaved Changes, the dock's guide, permission questions and status words, and others) are now translated in all 23 languages, and `./formdesign i18n check` counts the strings the source really has.
- The three browser demos are rebuilt with this version.

## 0.95.0 · 2026-12-11

Added

- Grok is the fifth agent program: when xAI's `grok` (Grok Build) is on your computer it gets a tab in the terminal dock beside Claude Code, Codex, Cursor and Antigravity, connected to FormDesign's tools through its own `.mcp.json`, and Preferences > Agents has a Grok program field.
- Install buttons: a program that is not on your computer gets an Install button in the dock's More agents menu (and Claude Code's not-installed note gets one too). One click runs its maker's official installer in a dock tab, with the command shown; when it finishes, FormDesign looks for the program again and opens it. The command palette has Install Claude Code, Codex, Cursor, Antigravity and Grok.
- The dock opens on Claude Code when it has no tab and Claude Code is installed (the shared dock 2.3.1).
- Interface size: Preferences > Interface has Interface Size with 75, 90, 100, 110, 125 and 150% and a custom size from 50 to 200%, and View > Interface Size has Zoom In, Zoom Out and Actual Size. The desktop app uses the window's page zoom, so text stays sharp, and applies the size before the window shows. Ctrl or Cmd with `+`, `-` and `0` keep zooming the page on the canvas.
- 26 themes, 13 of them light: FORM-DARK (the form family's own) and the new Paper, Mist, Sage and Blossom join the set, beside FormDesign's own themes. New users start with FORM-DARK and FormDesign's pink accent (`#ff6fae`, also the first accent swatch). If you already chose a theme and an accent, they stay exactly as they are and you can switch at any time. Ember, Violet Haze, Slate, Mono Ink, Deep Ocean, Rose Noir, Terminal Green and High Contrast leave the picker but keep working for anyone who has one chosen.
- Text on the accent colour (primary buttons, highlighted menu rows, selected tabs) turns black or white by contrast, so it stays readable with a light accent.
- On Linux the AppImage adds FormDesign, with its icon, to your applications menu the first time it starts, and keeps the entry pointing at the file when you move it. A notice says so and offers Remove; Preferences > Interface has "Add to the applications menu (AppImage)" to turn it off at any time. deb, rpm and Flatpak installs are not affected.
- Preferences > General > About FormDesign shows the version.

Fixed

- Linux AppImage no longer crashes at start on Wayland desktops; it uses the system's Wayland libraries when present; FORMDESIGN_BUNDLED_WAYLAND=1 keeps the AppImage's own copies; deb, rpm and Flatpak are not affected.
- On Windows, a Claude Code tab, Chat and `./formdesign claude` no longer fail to start when Claude Code is installed through npm: FormDesign's note to Claude Code and the connection settings go in private files, spaced folders are given by their short names, and a first message the command line would refuse is typed into the tab once it is ready.
- Chat sends your message to Claude Code on standard input, never on the command line, so no character in it can stop the start on Windows.
- On Windows the terminal tab starts your shell (or PowerShell when COMSPEC names no program) in its folder, with no words for cmd.exe to read.
- The Windows installer stops a running FormDesign engine and layout core before it replaces or removes files, so an update or uninstall no longer stops on a file in use.
- AMOLED Black is true black on every surface; the greys it had are now FORM-DARK.
- The AMOLED Black theme's name is translated.
- The agent finder is version 1.2.0 (Grok, install lines, short names for spaced paths on Windows).
- The three browser demos are rebuilt with this version.

## 0.94.0 · 2026-11-30

- Menus from the menu bar always open just under it and are at most three quarters of the window tall; what does not fit scrolls. Before, a menu taller than the room under the bar was moved up over File, Edit and the rest of the bar. Their submenus keep under the bar too.
- A menu that is cut off shows a soft fade and a small pill with a down arrow at its bottom while more items are below. Both fade away at the last item and come back when you scroll up. A menu that fits shows nothing.
- Right-click menus, such as those in the Layers, Pages and Links panels and on panel group headers, still open at the pointer, but they keep under the menu bar, take the same height limit and show the same hint. Before, a long one could cover the menu bar.
- Preferences > General > About FormDesign shows the third-party notices: the full licence text of every package, crate, font and data file FormDesign ships with. The file also ships beside the app.
- On Windows, FormDesign reads agent program names the way Windows opens them and starts agents installed through npm, pnpm or bun directly (agent finder 1.1.0).
- The three browser demos are rebuilt with this version.

## 0.93.2 · 2026-11-29

- Recovery only opens and clears the recovery snapshots FormDesign wrote itself, and FormDesign now asks you before an outside agent opens or writes one.
- Saving a .fdes document writes to a temporary file first, so a save that fails leaves the earlier file whole.
- Before an agent rewrites the chapters of a book, FormDesign asks you first, keeps a version of the book and writes each chapter safely.
- A page opened through Share for Review is served with its own page policy, so its comments load and post. That policy covers only the files a review page writes, and a new website can no longer take the same address as a shared review page.
- Saving to a file that is a link to another file now updates the file it points to, and the link stays in place.
- On Windows, agents installed through npm start their program directly, and FormDesign is stricter about the text it passes to the Windows command interpreter. Long text goes to the agent through standard input or a file instead (agent finder 1.0.2).
- The browser demo carries this version.

## 0.93.1 · 2026-11-20

- Building the desktop app on Windows now stops with an error when the engine or the layout core cannot be copied into place (for example while FormDesign is still open), instead of finishing with the copies left from an earlier build.
- The desktop app's own source files carry no comments; what they explained is kept in the desktop shell's log. Nothing in the app changes.
- The three browser demos are rebuilt with this version.

## 0.93.0 · 2026-11-20

- FormDesign's colour and layout settings carry every name used across the Form family's apps, so panels shared with the other apps find all of them. Nothing on screen changes.
- The README says FormDesign is released, built for macOS, Windows and Linux and tested on all three.
- The three browser demos are rebuilt with this version.

## 0.92.0 · 2026-11-20

- Preferences > Agents has a field for where Codex, Cursor and Antigravity are, beside the one for Claude Code. FormDesign looks there first when it starts the program, and the path is kept with the agent choices, which only the app window can change. A path changed by hand outside the app is not used.
- Your agent choices and the Claude Code path you set in an earlier version stay as they were after the update.
- The three browser demos are rebuilt with this version.

## 0.91.0 · 2026-11-20

- On Windows the desktop app's engine ends with the app however the app ends, and it opens no console window of its own. To see the engine in a console window, build it with `FORMDESIGN_ENGINE_WINDOWED=0`.
- When FormDesign cannot start, its message now shows the last lines the engine wrote, the code it stopped with and the full path of its log. The app waits at most 90 seconds for its engine to say where it serves, and says so when that runs out.
- On macOS, an engine left over from an earlier start that has ended is no longer mistaken for one still running.
- The panel's guide says that Codex, Cursor and Antigravity each get a button of their own when they are installed (the shared panel 2.2.1).
- The three browser demos are rebuilt with the current window.

## 0.90.0 · 2026-11-19

- The desktop app's engine stops by itself within about two seconds when the app that started it has gone, so no engine is left running after FormDesign is quit or ended.
- An engine that was left running without its app is ended by the next start, which then takes over. A second FormDesign on the same data folder is told that FormDesign is already running there.
- When FormDesign cannot start, it says so before it closes: that another copy of its engine holds its data folder, or the code its engine stopped with, and where the engine's log is. Before, the app could close without a word.
- The desktop app's engine keeps a log, `Logs/formdesign-engine.log` in the FormDesign data folder (the folder `FormDesign` in your home folder unless you chose another). An error that stops the engine is written there.
- Opening the engine program by itself opens FormDesign instead of starting an engine that nothing uses.
- For people who build on the engine: the desktop engine takes `engine.lock` in the data folder and exits with code 2 when another engine holds it, with code 4 when it was started alone and found no app, and with code 5 when it cannot use its data folder. Ended with SIGTERM it exits with code 0. An engine started from source with uvicorn is unchanged.

## 0.89.0 · 2026-11-19

- Google's Antigravity (the program `agy`) is a fourth agent program beside Claude Code, Codex and Cursor. It has a tab of its own in the terminal panel, a button in Agent Connect's set-up row, and `./formdesign agents install antigravity` adds FormDesign to the file Antigravity reads its servers from, keeping everything else in that file.
- The terminal panel can sit at the right of the window as well as under the canvas, and remembers its place, its size and whether it was open. Codex, Cursor and Antigravity each open in a tab of their own when the program is installed. A first-time guide shows the panel.
- FormDesign finds the agent programs however it was started: your path in Preferences for Claude Code, the folders the programs install into, and your own shell's settings. When a program is missing or does not start, the message says where FormDesign looked and how to install it.
- When an agent's risky step needs your answer, a dialog over the window names the agent, the step and what it was given, with Deny, Allow once and Always allow. The question goes away when the agent that asked has gone.
- Terminals in the panel follow the theme.
- The Windows app's engine no longer stops at start when it has no console to write to.
- For people who build on the engine: the tabs FormDesign starts itself use an MCP entry named `formdesign_tab`, apart from the `formdesign` entry an outside agent sets up. One request reports all four agent programs, with whether each runs and where it was found. `./formdesign agents sync --check` also checks the shared terminal panel and the shared program finder against their recorded hashes.
- Running FormDesign's own tests never starts a real agent program.

## 0.88.0 · 2026-11-19

- Only FormDesign's own window can change which agents may use FormDesign, open or type into a terminal, install agent setups or answer an approval request. The same changes from anywhere else on your computer are refused.
- Your saved agent choices are sealed with the system keychain. If they are changed outside FormDesign, an agent that was on Allow all goes back to Ask for risky steps, and Agent Connect says so in one line.
- The command line is now an agent like any other, listed in Agent Connect as `formdesign-cli`. It follows the choice you made there and cannot change it. A command Undo cannot reverse waits for your approval in the window, and `--yes` no longer skips that.
- A script that changed things by calling the engine's local address directly is now refused. Use the MCP server or the command line, which follow your Agent Connect choice.
- Each Claude Code tab and each chat run gets its own access to FormDesign, which ends when the tab closes or the run finishes.
- When FormDesign runs from source, the window takes its access from the engine once at start and keeps it through a reload of the page.
- The desktop app waits at most ten seconds for its engine to finish starting. If the engine does not, the app says it failed to start and closes, instead of opening a window that cannot work.
- New theme: AMOLED Black, a true-black theme for OLED screens, in the Theme list in Preferences.
- `./formdesign install-core` builds the layout core from source and stops with a clear message when Rust is missing. It no longer downloads a prebuilt core.
- For people who build on the engine: an approval request now says which agent asks, what it asked in one sentence, which answers it takes and when it runs out, and an answered or expired request is announced. One answer can approve a risky step and set that agent to Allow all. One request reports whether Claude Code, Codex and Cursor are installed. Codex and Cursor started in a terminal tab by the engine get their own access, as Claude Code does, and a terminal can report the end of its program as a notice. FormDesign's own window keeps its terminal panel and Agent Connect as they are in this release.
- `agents/manifest.json` says what FormDesign offers agents (38 MCP tools, 16 read-only, 7 that can wait for approval, 3 skills). `./formdesign agents sync` writes it and `agents sync --check` checks it.
- The manual and the wiki say how outside agents are asked in Agent Connect, and state the right counts: 41 layout tools, 38 MCP tools, 394 engine commands. The cli-fallback skill names the `intake` tool instead of a launcher command that does not exist.

## 0.87.0 · 2026-11-13

- Three offline browser demos (`demo/index.html`, `demos/event/`, `demos/report/`) open the real FormDesign window on the magazine, poster and annual review demos, replaying answers recorded from the engine.
- Home, the demos, the caption buttons and the status bar zoom field appear in every interface language, and Home's greeting and template counts follow a language change straight away.
- Keys on Home move through Home's buttons and press them, instead of reaching the document behind it.
- At launch the window shows Home, or your open document, from its first frame.
- Home shows an up-to-date Recent list when you open it over open documents.
- In a narrow window, Back to document is in Home's tab row.
- Home's drop card lights up while you drag files over it.
- The demo cards on Home show each finished demo's first spread.

## 0.86.0 · 2026-11-13

- Home is the Form family Home: a side panel with the formdesign mark, your pages, a Create group and an Agents group for Claude Code, Ask Claude and Terminal. The panel can be resized or hidden and remembers both.
- Recent documents on Home show a picture of their first page.
- Three demos (a magazine feature, an event poster, an annual review) open as new documents from Home, Help > Demos or a command each. Nothing you have open is changed.
- The title bar Claude Code and Terminal buttons light while the terminal dock shows that kind of tab.
- `./formdesign mcpb build` makes a Claude Desktop extension, and `./formdesign mcp --attach` connects to a running FormDesign without starting one.
- The repo carries a Claude Code plugin manifest, and its settings keep Claude Code from adding attribution lines to commits and pull requests.
- No sparkle icon is left in the app, and `./formdesign counts --check` fails if one returns.
- Known gap: the new Home and demo text is in English only for now.

## 0.85.6 · 2026-11-11

- The MCP `run_command` tool and `POST /api/commands/{id}` run engine commands in the active document instead of opening a new blank document.
- A failed place, mesh or draw in the layout core shows its message on the screen.
- Saving to a folder that cannot be made answers with the reason instead of a server error.
- PSD files that are PSB, cut short, past 30000 pixels a side or in an unsupported depth or colour mode are refused when placed, with the reason, instead of placing an empty frame.
- An MCP `tools/call` whose tool name is not text gets a JSON-RPC error instead of a server error.
- PNG and JPEG export count `options.page` from 1, like SVG export and every other page number agents use; page 0 is refused.
- The in-app Claude Code gets FormDesign's MCP access token from a file only you can read, no longer on its command line where other processes could see it.

## 0.85.5 · 2026-11-10

- The caret, clicks and selection stay on the right character after a page number marker, a text variable, a cross-reference or a footnote number.
- In table cells the caret, selection, tab leaders and later paragraphs sit inside their cell.
- A footnote on a line moved by widow control prints once.
- No Break keeps a phrase on one line, and No Break words are not hyphenated.
- A drop cap's letters no longer take room in the first line, so justified first lines reach the right edge.
- A character no installed font covers no longer makes the layout core load every installed font.
- A paragraph border set in Text Options draws, and OK keeps unset borders and lists unset.
- Editing a heading repaints the running headers and live captions that show it.
- Fonts added while documents are open are used at once.
- Gradient-filled text shows its gradient on the canvas and in PNG and JPEG export.
- Radial gradients on a rotated spread, and stroked text in a scaled frame, draw at their real size.
- Feathers, drop shadows and opacity masks keep their fade in the Separations preview.
- Zooming over a placed PDF keeps at most two renders of it in memory.
- PSD files that are 32-bit, indexed, Lab or damaged report that they cannot be read instead of showing noise or stopping the layout core.
- The native canvas draws every page shadow before any page, so no shadow lies over the left page at the spine.
- The GPU tile budget stops at 1.5 GiB, and a GPU error is logged instead of closing the app.
- An opened IDML reads only regular image and PDF files for its links, so a crafted package cannot hang the layout core or pull a private file into an export.
- Deeply nested XML in an IDML is refused instead of crashing the layout core.
- IDML, DOCX and XLSX parts larger than 64 MB are refused instead of inflated.
- Large or malformed tables in IDML, XLSX, CSV and text files import in bounded time and memory.
- A forced line break stays a line break in IDML export.
- Text languages survive an IDML round trip.
- Overridden parent page items no longer show twice after an IDML round trip.
- Stroke tints and image resolution survive an IDML round trip.
- Linked files with non-ASCII names in an IDML are found, and a stray % no longer stops the import.
- RTF curly quotes, dashes and Unicode characters import as written.
- Placed HTML turns entities such as `&rsquo;` and `&#8217;` into their characters, and Markdown keeps underscores inside words.
- Import XML keeps numeric character references.
- Font names cannot break out of an HTML or EPUB export's style sheet.
- A fixed-layout EPUB marks every animated page as scripted.
- An old recovery copy no longer comes back over a newer save.
- Undo after a long batch never steps into the batch's half-finished states.
- A command that fails inside the layout core leaves the document as it was before the request.
- Closing a background document keeps the active document active.
- Switching, opening or closing a document drops the tools' state from the previous one.
- A stale text caret no longer panics or types in the wrong place.
- Text frames turned into plain shapes take their text with them.
- Copy, cut and paste work with the caret in a table cell.
- Text and styles pasted into another document bring the swatches they use.
- Copied shapes and pictures paste as themselves, not as old clipboard text.
- Change All with a format-only find puts in the change text.
- Change All changes matches in table cells after the body text around the table changed.
- Find/Change searches the story the caret is in after the caret moves to another story.
- Find `^I` and `~I` find index markers.
- Change Case changes a run even when one letter would change length.
- Releasing anchored objects deletes their own markers in any order.
- Threading refuses a group, a line or a frame holding a picture; the loaded text cursor refuses them too, and a refused thread adds no undo step.
- Renaming a table or cell style keeps the tables that use it.
- A style cannot be based on itself through another style.
- Duplicate Spread and Move Pages keep section starts on their pages.
- A duplicated frame's layer choice no longer changes the original.
- Deleting pages removes the anchored objects and links that hung off their objects.
- Deleting overlapping selected rows or columns deletes only those.
- Insert Row Below on a footer row keeps the footer.
- Sort Rows moves each row's exact-height setting with it.
- Arrange keeps the stacking order of several selected objects.
- Page ranges can name a page whose name has a hyphen.
- Aligning objects refuses an edge it does not know.
- Batch steps can pass text such as "$5" with a "$$" escape.
- Trace Image in colours mode reports a transparent picture instead of tracing nothing.
- Tag Text and Map Styles to Tags refuse names XML cannot use.
- The generated index sorts accented topics with their letter.
- A colour string with a non-ASCII character is refused instead of crashing the layout core.
- Colour arrays in 0 to 255 or percent are scaled as a whole, so rgb [255, 1, 0] stays red.
- A grey of 1 percent or less reads back as the same grey.
- Preflight's bleed and trim-safety checks look inside groups.
- Placing a file that cannot be placed says why and leaves no empty frame.
- A document from a newer FormDesign is reported as such, also when its shape changed or it is raw JSON.
- Website export keeps all-small-caps character styles in small caps.
- Save As, Save of an untitled document and Open as layout pass the answer on.
- A cancelled file picker no longer hands the next pick to the old action.
- The Missing Fonts dialog shows the document title as text.
- The property panels follow a new selection or caret, not only a new revision.
- Margins and columns in the panels come from the page in view.
- A Library item dropped on a page lands on that page's spread.
- The Story Editor sends whole characters when emoji are edited.
- A closed dropdown leaves no popup or listener behind.
- Tiles load for the new document when the tab changes during a tile request.
- Every change of the device pixel ratio resizes the canvases.
- Ctrl+J is shown only on Show Terminal, not on Go to Page as well.
- Object Style Options keeps the default stroke weight when the field is empty.
- The last raw stacking values use the layer scale, and two colours name real design tokens.
- A new animation starts from the preset's defaults.
- Document Setup keeps a per-side bleed unless the Bleed field is changed.
- The Slots panel never saves a shortened preview over a long story.
- Make no longer reuses the content of a removed file.
- Play Action plays a saved action without the Actions panel open first.
- The Editor role hides the Layout, Object and Table menus in every language.
- Ticked stories in Assignments stay with their own document.
- Pica lengths with a minus sign or a lone point read correctly.
- The Adjustments curve keeps drawing when two points share an input.
- Each font in the Glyphs panel and the Find glyph pickers gets its own name.
- The Plugins setup commands work for folders with spaces and on Windows.
- Generate Alt Text shows only the answer for the latest request.
- Publish Online cannot update another document's site before its list loads.
- A plug-in's panel title is set as text, never parsed as HTML.
- A plug-in's fetch checks every redirect hop against its network list.
- Only the window installs, enables and removes plug-ins.
- Only the in-app token makes a client the in-app Claude Code.
- run_commands asks for approval wherever run_command does.
- save_document asks before overwriting the file it will really write.
- An MCP tool that fails, or a malformed MCP request, gets a JSON-RPC answer instead of a bare 500.
- Intake and PDF reading by agents no longer freeze the engine.
- PDF-as-layout, DXF and PDF comment imports and the Claude Code probe run off the engine's event loop.
- The MCP stdio bridge starts under an older system python3, such as macOS's Python 3.9.
- `agents install codex` writes a valid config.toml on Windows.
- A template is saved only inside the template library.
- A wrong-shaped template spec answers with its problems instead of a 500.
- A template thumbnail that fails to build leaves no document open in the auxiliary core.
- Published sites and placed assets run sandboxed, away from the engine.
- A website export never deletes files it did not write.
- Document text stays inside a published page's JSON-LD block.
- Links found in contact and footer text keep their query strings in website export.
- An uploaded file name cannot leave its pack folder.
- Phone photos are measured and placed upright.
- A bad or empty zip becomes an intake warning instead of a failed intake.
- One-column CSV files are read.
- Images from different sources with the same name stay distinct.
- Text with a non-ASCII paragraph or character style name is placed by Make.
- Bad input to open, pack edits, Make, tabs and media answers with a 4xx error, not a 500.
- Malformed agent, plug-in, package and book input gets an error message, not a 500.
- Book operations run one at a time on the layout core's single book.
- Edit Original opens only image, vector and PDF files.
- A video's poster file is used only when it is a real image.
- Downloads with non-Latin names arrive instead of answering 500.
- Libraries, profiles, queries, workspaces and review sites save non-Latin names on Windows.
- Names without Latin letters get their own file.
- Review comments posted at the same time all stay, each with its own id.
- Every window socket request gets an answer, also when it fails unexpectedly.
- An engine on a fallback port tells everyone its real port.
- A long paste reaches the terminal whole and the socket stays up.
- The context sent to Claude Code names the open document.
- A Claude Code launch is quoted for the login shell that runs it, and a prompt that starts with "-" reaches it as a prompt.
- Claude chat history is found when the agent folder has non-ASCII letters, and Claude chat keeps only the screenshots its messages still show.
- LibreOffice gets a well-formed profile URL on every system, so .pub, .qxp and .pmd files open on Windows.
- `formdesign.bat serve` builds the window when it is missing and then serves it.
- `formdesign.bat clean --all` removes every folder it names.
- `build_app.bat` checks Node the way Vite does (20.19 or newer, or 22.12 or newer), and `formdesign.bat install --lite` keeps a built layout core.
- `./formdesign counts --check` reads only the README's MCP tool count.

## 0.85.4 · 2026-11-04

- The README is rewritten in the Form family layout, with screenshots of the editor, the template gallery and the Export dialog.

## 0.85.3 · 2026-11-03

- The app icon is the unified v3 icon in the desktop app, the window's favicon and the README; the old SVG favicon is gone.
- GitHub code ownership: `@gbarnai` co-owns the repo.

## 0.85.2 · 2026-10-31

- The Windows desktop app no longer opens to a blank window on PCs where an installer set the `.js` file type to `text/plain` in the registry: the engine now serves scripts and stylesheets with their real types.
- The Windows layout core includes the Visual C++ runtime, so it starts on PCs without the Visual C++ Redistributable.

## 0.85.1 · 2026-10-30

- The Windows desktop build stops with an error when the bundle step fails, instead of reporting success with no installers.
- Line endings are fixed for Windows checkouts: CRLF for .bat, .cmd and .ps1 scripts, LF for everything else.

## 0.85.0 · 2026-10-26

- The desktop splash no longer shifts its logo when the rest of the card arrives.
- A smoke test of the built window (no layout shift, no console error, no failed or refused request), run in CI.

## 0.84.9 · 2026-10-26

- Only FormDesign's own window can change agent access or answer an approval; a call that needs approval is refused at once when no window is open to ask.
- Cross-site requests without an Origin are refused.
- The Make report states the document's real page count when continuation pages are added.
- A template spec of the wrong shape is reported as problems instead of failing.
- Sample text fits its slot in the Department News and Reviews and Culture magazine templates.
- Test suites for the layout core and the engine, run in CI.

## 0.84.8 · 2026-10-26

- The desktop release build keeps its symbols, since macOS builds fail on a stripped binary.

## 0.84.7 · 2026-10-25

- The engine answers only this computer's own window and agents.

## 0.84.6 · 2026-10-24

- The copyright holder in LICENSE, NOTICE.md and the README is NodeAgentc, Inc.
- The Home screen credit reads "by nodemode.ai" in every language.

## 0.84.5 · 2026-10-23

- The Liquid Layout page rule that was called Guide is now called Stretch with page in every language, because it never read ruler guides: it stretches every object on both axes with the page. The rule id and saved documents are unchanged.
- The declined record and the agent guides now say what Shape Crafter, Liquid Layout and Trace Image must not gain.

## 0.84.4 · 2026-10-23

- Abril Fatface, Josefin Sans, Lora, Merriweather, Playfair Display and Raleway ship as their complete original font files, with every weight their variable fonts name.
- PDF/X export in the desktop app finds its output profile again.
- Slovak text is no longer hyphenated: its patterns are GPL and are left out of the layout core.
- NOTICE.md lists the hyphenation pattern licences per language, PDFium's parts, the Pillow and numpy wheel libraries, certifi, pypdf, httpx and the desktop shell crates; the installers carry LICENSE and NOTICE.md; the macOS requirements are pinned.

## 0.80.0 · 2026-10-20

- One name everywhere: the command, scripts, MCP server, skills, crates, sidecars, settings, app identifier, data folder and every message are `formdesign` or FormDesign now. They used the short name `formdes` before. The `.fdes` extension is unchanged.
- Nothing you made is lost. On first start the `~/Formdes` folder becomes `~/FormDesign`, the desktop app moves its stored settings from `ai.nodemode.formdes` to `ai.nodemode.formdesign`, the window keeps your panels, workspace, units and shortcuts, and `.fdes` files, books and assignment packages saved by earlier versions open as before.
- Run `./formdesign` instead of `./formdes` (`formdesign.bat` on Windows). Agents: run `claude mcp remove formdes` once, then `./formdesign agents install` to register the `formdesign` server for Claude Code, Codex and Cursor; skills are `formdesign-harness`, `formdesign-skillset` and `formdesign-template-creator`.
- Settings in your shell or `backend/.env` are read as `FORMDESIGN_*` only (for example `FORMDESIGN_PORT`, `FORMDESIGN_DATA_DIR`); rename any `FORMDES_*` you set.
- Plug-ins call the `formdesign` object (`formdesign.registerCommand`, `formdesign.query`) and the bundled ones are `com.formdesign.*`; a plug-in written for the short name needs the same change.
- An EPUB exported again gets a new identifier (`urn:formdesign:...`), so a reader may list it as a new book.

## 0.79.0 · 2026-10-20

- A new app icon: the open spread redrawn as a tilted magazine with pages curving into the spine, a shadowed gutter and one gradient hero image across both pages, on the dark tile with a soft bloom. The macOS icon sits inside the standard margin with a drop shadow; sizes of 64 px and below use a simpler spread that still reads at 16 px. The window's mark, favicon and splash use the same drawing, and `assets/icon_src/` regenerates every size.
- The desktop build on macOS no longer stops at `phf` with "can't find crate for `phf_macros`": the release profile's symbol stripping now applies only to the app, not to the proc macros and build scripts that run while it compiles.

## 0.78.0 · 2026-10-19

- The Claude dock: Terminal and the Claude chat move into a resizable dock under the canvas, with tabs for shells, Claude Code and Chat, Restart this tab, and an Ask line that talks to Claude Code or the chat with your document and selection attached. Title-bar Claude Code and Terminal buttons; Ctrl or Cmd+J shows the dock, Ctrl or Cmd+Shift+J starts Claude Code, Ctrl or Cmd+Alt+J opens the Chat. The chat's bar reads Stop, From Claude Code..., Open in Claude Code and New Chat. Claude Code reuses its running tab, starts in an agent folder (the engine's data folder's Agent unless Preferences or `FORMDESIGN_AGENT_DIR` say otherwise), and outside agents cannot open, read or type into the dock or the chat. Go to Page keeps its menu item but no longer has Ctrl or Cmd+J.
- Everyday first run: the Home screen has Start with tiles (flyer or poster, newsletter, presentation, social and ads, website, business stationery) and an Ask Claude action; Essentials, applied on first launch, shows Pages, Make, Properties and Swatches only; a new Working with Claude workspace opens the Chat beside the page; the title bar folds its zoom and undo controls on narrow windows instead of overlapping the menus.
- The sparkle icon is gone from the app: Make uses a page-layout glyph and Claude a robot head, and the build laws ban sparkle icons.

## 0.77.0 · 2026-10-19

- Open DXF drawings (ASCII or binary): File > Open, a drop on the window or the MCP open_document tool lays the drawing's model space on one page sized to it, with lines, polylines, arcs, circles, ellipses, splines, block references and solid hatches as shapes, text as text frames, and colours and line weights carried over; the fidelity report lists the layers and everything skipped or approximated. A `.dwg` is refused with a request for a DXF export, since no permissively licensed DWG reader exists. New engine dependency: ezdxf (MIT).
- Interface, help and documentation describe every feature in FormDesign's own words and name formats by extension; menu items now read File > Export > PDF... and IDML.... The clipping and wrap contour type `photoshopPath` is now `embeddedPath` (and clippingInfo's `photoshopPaths` is `embeddedPaths`); documents saved with the old value keep their wrap contour. The .qxd, .qxp, .pmd and .pub probe kinds read `qxp`, `pm` and `pub`.
- Content-aware scale and skin protection are declined for patent reasons and recorded in `docs/DECLINED.md`.

## 0.76.0 · 2026-10-17

- Object > Image > Adjustments: live, re-editable adjustments on a placed picture (exposure, contrast, saturation, temperature, hue, lightness, levels, black and white and a curve editor) with a preview rendered by the engine. They show on screen, in PDF and every other export, survive save and reopen, stay with duplicates, and are rebuilt after a link update, Edit Image or Retouch Image; the placed file is never changed. The engine commands are `image.adjust` and `image.adjustPreview`.

## 0.75.0 · 2026-10-17

- Layout > Pages > Insert Pages from Document: bring a range of pages from another open document or from a .fdes, .fdoc or .idml file into this one, after any page, with their objects, threaded stories, pictures, styles, swatches, layers, parents and section starts; Move also takes them out of the open source. One Undo in each document. The engine command is `layout.pages.import`.

## 0.74.0 · 2026-10-17

- Parity re-traced against a second layout application's current features (Sprint 22 item 2.1). Six capabilities it documents were missing from the comparison and are now scored: adjustments that stay live on placed images, opening CAD drawings, opening .ai and PSD files as artwork, inserting pages from another document, stock photo search and persistent dimension lines. Editing a placed image's pixels moves to full. FormDesign is 132 of 139 (95 percent; 97 against the first application, 94 against the second). No code change.

## 0.73.0 · 2026-10-17

- One Undo per agent turn: everything an agent changes while answering one request is a single step in Edit > Undo (Undo Agent Turn), with your own edits in between kept as separate steps. A turn ends when you send Claude Code a new prompt (a hook in this repository posts `POST /api/agents/turn`), when you send the in-app assistant a message, or after two minutes without a call from that agent.

## 0.72.0 · 2026-10-17

- Opening .qxd and .qxp files: a `.qxd` or `.qxp` without the expected header signature is refused as not a valid file instead of turning into an empty import, and a .qxd or .qxp file LibreOffice cannot read now says its reader takes format versions 3.1 to 4.1 (export a PDF from later versions) instead of blaming the LibreOffice build. Test documents in the .pub and .pmd formats from LibreOffice's own suite open as editable layouts.

## 0.71.0 · 2026-10-17

- Object > Image > Retouch Image: a healing brush, a clone brush and a red-eye tool over a placed picture. Alt-click sets the source; the picture in the dialog is the engine's own render of the strokes so far. OK writes a retouched copy beside the original (or embeds it), relinks the frame in one undo step and leaves the original untouched. The engine commands are `image.retouch` and `image.retouchPreview`.

## 0.70.0 · 2026-10-17

- Object > Image > Edit Image: crop by dragging on the picture, rotate left or right, flip, and set exposure, contrast, saturation, temperature and levels with a live preview. OK writes an edited copy beside the original (or embeds it when the original was embedded), keeps its resolution, relinks the frame in one undo step and leaves the original untouched. The engine command is `image.edit`; `GET /api/core/asset` serves a placed file's bytes.

## 0.69.0 · 2026-10-17

- Window > Appearance: the selected object's extra strokes and fills, its main stroke and fill, and its live effects in drawing order, each extra one shown, hidden or removed there; Add Fill or Stroke, Add Effect and Expand Appearance. Add Fill or Stroke moves to Object > Appearance.
- Removing a row from a panel list no longer moves the rows after it.

## 0.68.0 · 2026-10-17

- Sprint 21 closed. The README, the manual (a new Drawing chapter), the developer wiki and this changelog are up to date with every release since 0.28.0; parity re-traced at 130 of 133 (98 percent against each of the two reference applications).
- The formdesign-harness path-artist sub-skill covers the vector-art commands: Shape Builder, blends, width profiles, effects and warps, brushes, Repeat, symbols, Recolor Artwork, Image Trace, Live Paint, masks, freeform gradients, meshes, envelopes and artboards.

## 0.67.0 · 2026-10-17

- PDF/X and CMYK-only PDFs keep gradient meshes as vector shadings, in CMYK, instead of thousands of small shapes.
- Sprint 21's last item closed; mesh point handles are deferred to the next sprint.

## 0.66.0 · 2026-10-17

- Gradient meshes export to PDF as true mesh shadings (Type 7), clipped to their shape: vector in print and a fraction of the file size. PDF/A, PDF/UA and separations keep the small shapes.

## 0.65.0 · 2026-10-17

- Mesh tool: Alt-click an inner line to remove it, or an inner point to remove its column and row.

## 0.64.0 · 2026-10-17

- Mesh tool: click inside a selected mesh to add a column and a row through that spot; the pressed point is active, and a fill swatch applied with the Mesh tool colours it.
- Fix: no hairline seams beside a mesh line added close to another.

## 0.63.0 · 2026-10-17

- The Mesh tool (with the gradient tools): click a shape to give it a gradient mesh, drag its points; the mesh grid and points show while the tool is in use.

## 0.62.0 · 2026-10-17

- Artboard tool: drag a corner to resize the active artboard; Delete removes it.

## 0.61.0 · 2026-10-17

- The Artboard tool (Shift+O, with the Page tool): drag to draw an artboard, drag inside one to move it.

## 0.60.0 · 2026-10-17

- File > Export Artboards as PDF: one page per artboard at its own size.

## 0.59.0 · 2026-10-17

- Artboards apart from pages: Object > Artboards > New Artboard (from the selection) and Delete Artboard, outlines and names on the canvas, and File > Export Artboards as PNG. Artboards may sit on the pasteboard.

## 0.58.0 · 2026-10-17

- Object > Create Gradient Mesh: a grid of coloured points over a shape, with a highlight option.

## 0.57.0 · 2026-10-17

- Live Paint groups: fills follow the shapes when they move or change.

## 0.56.0 · 2026-10-17

- Pattern brushes put corner tiles on a path's sharp corners.

## 0.55.0 · 2026-10-17

- Pattern brushes: a side tile repeated along the path, with start and end tiles, stretch or space to fit.

## 0.54.0 · 2026-10-17

- Isolation mode: double-click a group to edit inside it, with the rest of the page veiled; a status-bar chip shows the drawing mode and isolation and leaves them.

## 0.53.0 · 2026-10-17

- Draw Behind and Draw Inside (Shift+D): new shapes, lines, paths and placed pictures go behind the selection or inside a shape that clips them.

## 0.52.0 · 2026-10-17

- Gradients along and across a stroke, beside the gradient across the bounds.

## 0.51.0 · 2026-10-16

- Live blends that rebuild when an end or the spine changes, with Expand and Release.

## 0.50.0 · 2026-10-16

- Blend spacing by distance, and blends along a spine path.

## 0.49.0 · 2026-10-16

- The Shape Builder tool (Shift+M) and the Width tool (Shift+W) on the canvas; width profiles act inside straight segments too.

## 0.48.0 · 2026-10-16

- Run-in footnotes: a frame's notes joined into one paragraph with a separator.

## 0.47.0 · 2026-10-16

- Footnotes in their own column count, independent of the text columns.

## 0.46.0 · 2026-10-16

- One footnote sequence across every story of the document.

## 0.45.0 · 2026-10-16

- Text Frame Options: Span Footnotes Across Columns, also read and written in IDML.

## 0.44.0 · 2026-10-16

- Tables: Mod+click selects cells and rows that are not next to each other.

## 0.43.0 · 2026-10-16

- Cell styles carry column width and row heights; slanted header text from Cell Options or a cell style.

## 0.42.0 · 2026-10-16

- Footnote numbering that restarts on every page or section; a line moves with its footnote when the note no longer fits under it.

## 0.41.0 · 2026-10-16

- Text wraps around anchored objects even before their anchor.

## 0.40.0 · 2026-10-16

- Table rows split across frames and pages, under repeated headers, with continued labels.

## 0.39.0 · 2026-10-16

- Tables: rounded corners, alt text and a summary. Footnotes: numbering options for the document, and notes in one column no longer print over each other.

## 0.38.0 · 2026-10-16

- Several character styles stacked on the same text, in order.

## 0.37.0 · 2026-10-16

- Envelope Distort (make with the top object or a mesh) and pin warps.

## 0.36.0 · 2026-10-16

- Image Trace (black and white or colour) and the Live Paint Bucket.

## 0.35.0 · 2026-10-16

- Brushes: calligraphic, scatter and art.

## 0.34.0 · 2026-10-16

- Symbols (create, place, break, redefine) and Recolor Artwork.

## 0.33.0 · 2026-10-16

- Thirteen warp styles as live effects; live Repeat (radial, grid, mirror) with release and expand.

## 0.32.0 · 2026-10-16

- Opacity and clipping masks, isolated blending, and freeform gradients in points mode.

## 0.31.0 · 2026-10-16

- Live effects (Round Corners, Zig Zag, Roughen, Pucker and Bloat, Twist, Transform) and several fills and strokes on one object, with Expand Appearance and the Effect menu.

## 0.30.0 · 2026-10-16

- Variable-width strokes with seven profiles; Blend morphs unlike shapes.

## 0.29.0 · 2026-10-16

- Shape Builder and Blend by steps as commands.

## 0.28.0 · 2026-10-16

- Stroke: miter limit, arrowheads at the start and end of open paths (simple, triangle, barbed, curved, circle, square, bar and wide variants) with their size in percent, and dashes fitted to path ends. Arrowheads now draw on screen, in PDF and in SVG.
- The Curvature tool in the Pen flyout (Shift+`).
- Object > Paths > Knife cuts closed shapes along a line or polyline.
- Table > Cell Options: fill opacity.
- Tool names are translated too; every string in all 26 languages.

## 0.27.0 · 2026-10-16

- One command catalogue, as formvis and formlit have: every engine and window command with what it does and when to use it, at `/api/commands`, through MCP `list_commands` and `run_command` (window commands included), and `./formdesign cli list|describe|run`; commands Undo cannot reverse ask first. `./formdesign counts --commands --check`.
- Corner handles under Direct Selection: drag to round a corner (or every picked corner), Alt-click to change its kind.
- Pathfinder has all ten operations: Divide, Trim, Merge, Crop and Outline join Add, Subtract, Intersect, Exclude Overlap and Minus Back.
- Object > Paths: Simplify, Smooth Points, Average. Object > Shapes: Spiral, Arc, Rectangular Grid, Polar Grid. Object > Transform: Reflect, Shear, Transform Each.
- Window > Actions: record a series of changes, save it by name and play it back as one undo step.
- Every interface string translated in all 26 languages.
- The formdesign-harness skill gains a path-artist sub-skill.

## 0.26.0 · 2026-10-16

- Claude Code inside the window: a Claude Code panel beside the Terminal runs your own Claude Code sign-in, connected to FormDesign's tools, with streamed replies, tool steps, usage, Stop, New chat, and hand-off to and from a Claude Code terminal. The Terminal's Claude Code preset now starts connected. Window > Claude Code (Alt+Mod+J) and Claude Code in Terminal (Shift+Mod+J); settings in Preferences > Agents; `./formdesign claude` in a shell.
- One build script: `./build_app` (and `build_app.bat`) builds the desktop app from the repository root, start to finish, logging to build_app.log.
- Live corners at anchor points: Object > Paths > Round Corners (round, inverted round, chamfer, inset) on selected anchors or every corner, kept while you edit the path; Corner Options now rounds polygons, stars and paths; Expand Corners.
- Object > Paths > Offset Path and Outline Stroke.
- 26 interface languages with English the default (Preferences > Appearance > Language); menus, commands and labels translated, long help sentences to follow. `./formdesign i18n keys|check|export|import`.

## 0.25.4 · 2026-10-12

- Phase 5, last item: View > Renderer > Native in the desktop app composites the page tiles on wgpu under a transparent webview (opt-in; Auto never picks it). Builds and starts on Linux; on-screen output still to be confirmed on a real desktop.
- Parity batch seven (127 to 130 of 133).
- Type > Find More Fonts: the Google Fonts library (1941 families) with previews, licences and activation into the running layout core; documents offer missing families on open.
- Plug-ins: sandboxed plug-ins with declared permissions checked by the window and the engine, Window > Plug-ins with a catalogue (sha256 checked), install from file, enable, disable; Word Count and Lorem Fill examples.
- Open PDFs as editable layouts (frames, mapped fonts, pictures and shapes, the rest in a locked backdrop, with a fidelity report); .pub and .pmd (.p65) files through LibreOffice; .qxd and .qxp wired but untested; .indd explains the IDML route.

## 0.25.3 · 2026-10-12

- Parity batch six, eight graded rows close (121.5 to 127 of 133).
- Asian and right-to-left text: vertical frames (right-to-left columns, upright CJK, rotated Latin), ruby, kenten, tate-chu-yoko and auto tcy, kinsoku and mojikumi; RTL alignment, indents and drop caps mirror.
- Table styles: alternating columns, alternating strokes, header, footer, left, right and body cell styles, skip first and last; cell styles with paragraph style, rotation and diagonals; written to IDML.
- Video and audio in HTML and EPUB exports with posters and playback options.
- Animation and Timing panels: presets, events, duration, delay, repeat and easing, previewed in the window and exported to Website, HTML and fixed-layout EPUB.
- Assignments, per-story check out and check in, and an Editor workspace (InCopy-style), enforced for the window and agents.
- The Assistant panel (Preferences > AI; Anthropic, OpenAI-compatible or Ollama; off by default) runs the MCP tools under Agent Connect approvals; Generate Alt Text, Auto Style, Generate Image and Generative Expand.

## 0.25.2 · 2026-10-12

- The canvas draws through the GPU: WebGPU first, then WebGL2, then Canvas 2D (View > Renderer), with no blank frame on a lost context; formdesign-gpu's frame model on the web.
- Parity batch five, nine graded rows move (116.5 to 121.5 of 133).
- Variable fonts: axis sliders in the Character panel (type.fontAxes, fontVariations), named instances, embedded as instances in PDF.
- Clipping paths from embedded paths, alpha channels or detected edges, text wrap to the contour, Convert Clipping Path to Frame.
- Object Layer Options for placed PDFs (optional content, also in exported PDF) and placed PSDs (own layer reader).
- PDF/X-1a:2001, PDF/X-3:2002 and PDF/X-4 export with output intent and preflight.
- Interactive PDF: form fields, video and audio as Screen annotations, page transitions.
- File > Save a Version and Version History; Edit Original for placed images; Table and Cell Style Options without JSON.

## 0.25.1 · 2026-10-12

- Parity batch four, ten graded rows closed (109.5 to 116.5 of 133).
- Tables: Split Cell fixed (spanning cells draw with the grown row heights); graphic cells (Table > Convert Cell to Graphic, Place in Cell).
- Text Frame Options: fixed number, fixed width or flexible width columns, applied on resize and kept in IDML.
- Live captions bound to the nearest image's metadata, updating on move and relink.
- Drop Shadow with a real blur (size, spread); Gradient Feather drawn, linear or radial, on screen and in PDF.
- Mixed Ink swatches and Mixed Ink Groups, seen by Separations Preview and the ink limit (written to PDF as their process equivalent).
- Printer's marks (crop, bleed, registration, colour bars, page information) in export and print; File > Export Separations, one plate per ink; Print with separations.
- File > Import PDF Comments turns annotations into Notes at the marked text.
- File > Share for Review: a review site where reviewers pin comments that arrive as Notes, with a Review panel to reply and resolve.
- Word Import Options when placing a .docx: map each Word style to a document style, a new style or keep it.

## 0.25.0 · 2026-10-12

- Phase 5 begins: `native/formdesign-gpu`, the canvas compositor on wgpu 30.0.1 (tile atlas with a memory budget, pasteboard, page shadows and tiles drawn through the view, white paper instead of a blank hole while a tile is missing, window display). The web display paths and the native canvas follow in 0.25.x.
- Paragraph borders in Paragraph Options and paragraph styles: per-side weights and offsets, solid or dashed, rounded corners, column or text width, consecutive borders merge.
- Nested line styles: character styles for the first lines of a paragraph, re-applied as text reflows.
- Object > Effects: Inner Shadow, Outer Glow, Inner Glow, Basic Feather and Directional Feather, on screen and in PDF (feathers as soft masks).
- Table > Cell Strokes per side for the selected cells (also in IDML) and Table > Split Cell. Known issue: splitting an unmerged cell horizontally misdraws the other columns; fixed in 0.25.1.

## 0.24.0 · 2026-10-12

- The repository is now called formdesign (folder, clone address, zips, updater and core downloads); the command and the MCP server keep their earlier short name until 0.80.0.
- Underline and strikethrough options: weight, offset, colour and tint, in Character Options.
- Multilevel lists: a list level per paragraph, each level counting on its own and restarting under a higher level, with ^1 to ^9 for the higher levels' numbers (1, 1.1, 1.2, 2, 2.1, 2.1.1).
- Layout > Pages > Parent Page Options: rename a parent and base it on another parent.
- Agents: `outline` (the document in one line per item), `inspect` (fields by id), `look` (a page or region with its problems listed) and `use_tool` (any of the 36 tools by click or drag); prompts for fixing overset text, re-branding, print and web export. 34 tools.
- Parity: 107 to 108.5 of 133 (Underline options, Multilevel lists and Based-on parents closed).

## 0.23.0 · 2026-10-12

- File > Package copies the document's fonts into Document fonts (fonts whose licence forbids embedding are left out and named in the report).
- Autocorrect as you type: Edit > Autocorrect edits the list (forty common misspellings to start), keeps the case you typed and can capitalise the start of a sentence; Edit > Enable Autocorrect turns it on.
- Paragraph Options has no JSON left: GREP styles, nested styles and tab stops are rows, rules and shading are forms, spacing is minimum, desired and maximum.
- New Gradient Swatch has a stop list (colour, location, opacity). Window > Colour Theme from Image adds an image's colours as a swatch group.
- Agents: errors from run_commands name the nearest command or the parameters it takes; find_commands lists a domain and counts matches; tools have titles; a Cursor rule ships in `.cursor/rules`.
- Parity: 104 to 107 of 133, 80 percent of the first reference application and 86 of the second (Package, Autocorrect, GREP styles, Swatches and Colour themes closed).

## 0.22.0 · 2026-10-12

- Window > Agent Connect: every agent that connects (Claude Code, Codex, Cursor and others, by name, version and transport), what each may do (Allow all, Ask for risky steps, Deny), set-up buttons that show what they will write first, requests waiting for your approval and a feed of every agent call.
- Risky steps wait for you when an agent is set to Ask: publishing or taking down a website, saving or exporting over an existing file, packaging, printing and deleting more than one page.
- Follow the agent scrolls to each change an agent makes; agents can also show you a page, a zoom, a panel or a tool with the new `show` tool (30 tools).
- One catalogue of everything FormDesign can do (`./formdesign actions`, GET /api/actions): engine commands, tools, the window's own actions and MCP tools.

## 0.21.0 · 2026-10-12

- Window > Terminal: real terminals in a panel that docks like any other (by default in the left column, folding into the minirail). Start a Shell, Claude Code, Codex or Cursor CLI; agents start in the FormDesign folder already connected to its MCP server. Sessions survive a reload with their scrollback; no scrollbar is drawn.
- `./formdesign cmd ID key=value` runs any of the 311 engine commands on the document the window has open; `./formdesign commands` lists them; `./formdesign tools` and `./formdesign tool NAME '{json}'` list and call the MCP tools agents use.
- Terminals answer only this computer's FormDesign window: other origins are refused and the connection needs a per-launch token.

## 0.20.1 · 2026-10-12

- Folding or unfolding a panel column, or resizing the window, no longer paints an empty canvas frame, and the page stays centred where it was.
- The left panel column has a resizer on its right edge (double-click for the default width); its width is remembered and kept in workspaces.

## 0.20.0 · 2026-10-12

- The product is called FormDesign: window, splash, home, About, status bar and the desktop bundle. The command, the MCP server and the environment settings keep their earlier short name until 0.80.0; `.fdes` files keep theirs.
- A left panel column between the tools and the canvas, with Pages, Layers and Links and Make and Slots by default; drag any panel group into or out of it, per workspace.
- The left column folds into the tool rail as a minirail of icons, each opening its panels as a flyout; the Properties column and the dock fold into icon strips. Window > Collapse Left Panels to Minirail (Alt+Shift+Mod+L) and Collapse Right Panels to Icons (Shift+Tab). The folded state is remembered and kept in workspaces.
- Edit > Search (Mod+K): every command, panel and tool, ranked as you type, with its menu path and keys.
- Every drop-down in the window uses the themed list, so no system list with a scrollbar appears.

## 0.19.0 · 2026-10-10

- Every menu command that needs settings opens a dialog built from what the command accepts, with the document's styles, swatches, anchors, variables, fonts, inks and printers to pick from, and Parameters as JSON for the rest. Single commands no longer show as one-item submenus, and menus update which items are available as the selection changes.
- Type > Paragraph Options and Character Options: the composer and justification spacing, hyphenation zone and limits, keeps and start positions, drop caps, rules and shading, span and split columns, optical margin alignment, balanced ragged lines, direction, lists, nested and GREP styles. Type > OpenType, Change Case, Clear Overrides, Find/Replace Font, Load Styles, New Style Group and Define Lists.
- Drop caps, synthesised small caps, text inside ellipses and polygons, contour text wrap and Invert, balanced columns and table header rows that repeat across frames all compose and draw.
- Layout: Liquid Layout rules and object pins, Create Alternate Layout, Adjust layout in Margins and Columns, Add Page to Spread and Allow Selected Spread to Shuffle for gatefolds, Smart Text Reflow that adds pages as a story overflows (one Undo removes them with the edit).
- Colour: Window > Output > Ink Manager (spots to process, ink aliases), New Tint Swatch, New Gradient Swatch and New Color Group; View > Overprint Preview is back; Proof Colors proofs through the chosen ICC profile with paper simulation.
- Text and tables: typing inside table cells with Tab between cells; Convert Text to Table and Table to Text; Table and Cell Style Options; endnotes numbered through the document into an endnote frame; CSV and Excel files place as tables; Object > Select Container, Content and Next Object; note flags and tracked changes marked on the canvas again; Object > Effects > Transparency with blend modes.
- Output: tagged PDF with headings, reading order and alt text; PDF/A-2a, PDF/A-2b and PDF/UA-1; buttons as PDF links; File > Export > SVG; File > Print with a printer list through lp or lpr; Print Booklet downloads its PDF. PDF/X is no longer offered, because the PDF writer cannot produce it.
- Preferences > Agents has an agent access switch; with it off, every MCP tool call is refused.
- 311 commands. Parity against the two reference applications re-traced: 104 of 133 rows (78 percent), up from 66 percent. Not yet: PDF/X, form fields, media and page transitions in exported PDF, graphic cells, and layer visibility for placed PDFs.

## 0.18.0 · 2026-10-10

- Copy, Cut, Paste, Paste without Formatting, Paste in Place and Paste Into (a copied picture into a frame), across documents, with the system clipboard's text; objects pasted into text become anchored objects. Step and Repeat, including grids.
- Guides: delete one or all on a spread, move, lock and recolour them, and Layout > Create Guides with rows, columns and gutters.
- Paths: Join, Open, Close and Reverse Path, Make and Release Compound Path (holes show), Convert Shape, and Pathfinder (Add, Subtract, Intersect, Exclude Overlap, Minus Back).
- Hyperlinks on text or objects to web and email addresses, pages and text anchors; PDF bookmarks; text variables you define and insert; footnotes inserted and edited; alt text; static captions; Fill with Placeholder Text; Rotate Spread.
- Layout > Table of Contents and Update Table of Contents, index page references and Generate Index, text anchors and cross-references with Update Cross-References, and data merge from CSV or tab-separated data into a new document, with pictures from file paths.
- Generate QR Code, Create Outlines, and anchored objects: anchor at the text cursor, options and release.
- 270 commands. Still to come: alternate and liquid layouts, ink manager, lists and endnotes, OpenType feature commands, and dialogs for the commands that open a raw parameters box today.

## 0.17.0 · 2026-10-10

- FormDesign now runs on its own layout engine. The layout core answers the window, the engine service, the templates, the Make pass and agents from `native/formdesign-engine` and its model, text, render and interchange crates; the engine crates it used before are no longer used or built. All 71 templates build and render; a layout made from Markdown threads onto its continuation pages.
- The layout inside a `.fdes` is now FormDesign's own `.fdoc` file, and a bare layout saves and opens as `.fdoc`. Documents saved by earlier versions do not open; open their IDML export instead.
- Source Serif 4, Source Sans 3, Inter and JetBrains Mono and a US English spelling dictionary are built into the layout core.
- New Line (`line.create`) for rules in templates; a document whose start page number is even begins with a left page.
- The PDF Reader is gone: viewing and editing existing PDFs moves to FormPDF, a separate app. FormDesign still makes layouts from PDFs, places them and exports PDF.
- Not carried over yet: Overprint Preview, note and change markers and the highlight views on the canvas, profile-accurate soft proofing (the proof is an approximation), and typing inside table cells.

## 0.16.0 · 2026-10-10

- FormDesign's own engine has its toolbox: Selection, Direct Selection, Page, Gap, Content Collector and Placer, Type, Type on a Path, Line, Pen with its anchor tools, Pencil, Smooth, Erase, frame and shape tools, Scissors, Free Transform, Rotate, Scale, Shear, Gradient Swatch and Feather, Note, Color Theme, Eyedropper and Measure, each with its standard shortcut. A drag previews live and lands as one undo step; Escape cancels it.
- Click the out port of a text frame to load its text and click or drag to thread it on; the place gun fills a frame, places at natural size or into a dragged frame.
- Typing, caret and word movement, line-aware Up and Down, selection with Shift, Backspace and Delete respecting tracked changes, and nudging with the arrow keys; command and tool shortcuts are routed as the window expects.
- The engine draws the canvas furniture the window shows: margins, columns, guides, bleed, baseline grid, frame edges, parent items, selection outlines, handles, ports and threads, path anchors, text highlights and the caret, and live tool feedback.
- Still not wired into the app; the window keeps running on the engine crates it used before.

## 0.15.0 · 2026-10-10

- FormDesign's own engine has its command layer: `native/formdesign-engine` holds open documents, the selection, undo and redo, and batches that run as one undo step with `$N` references between steps. It answers the 210 commands the window, the backend, the template compiler and agents send, from frames, objects, transforms, text, styles, swatches and tables to pages, parents, layers, links, review, XML, books, packaging and export, in the shapes they expect today.
- `native/formdesign-interchange` reads IDML packages (pages, parents, layers, swatches, styles, frames, threaded stories, tables, footnotes, images) and writes them; places tagged text, plain text, Markdown, HTML, RTF, Word and CSV into frames; and exports HTML and EPUB, reflowable or fixed layout.
- The page drawing now numbers folios on parent pages per page, draws table cell fills, alternating rows and border weights, hides tracked deletions and hidden conditional text, honours hyphenation exceptions and gradient stop opacity.
- Still not wired into the app; the window keeps running on the engine crates it used before.

## 0.14.0 · 2026-10-10

- FormDesign's own engine can draw and export pages. `native/formdesign-render` turns a page into one list of drawing operations and draws it to PNG or JPEG, or writes it as a PDF with embedded subset fonts, CMYK kept as CMYK, selectable and searchable text, trim and bleed boxes, placed PDFs as vector pages and working links. Layers, parent pages, gradients, dashed strokes, drop shadows, images clipped to their frames, paragraph rules and shading, underlines, tab leaders, drop caps, footnotes and tables are drawn.
- The text engine gained paragraphs that span or split columns, contour and inverted text wrap, text inside ellipses and polygons, optical margin alignment, glyph scaling in justification, balanced ragged lines, carets and hit-testing, and type on a path.
- Still not wired into the app; the window keeps running on the engine crates it used before.

## 0.13.0 · 2026-10-10

- FormDesign's own layout engine has begun, to replace the engine crates the core builds on today. `native/formdesign-model` is the document model and the `.fdes` file format: pages, spreads, parents, sections, layers, items, stories, styles, swatches. `native/formdesign-text` is the text engine: font matching with fallback, OpenType shaping, hyphenation, a Knuth and Plass paragraph composer, justification, tabs, drop caps, small caps, bidirectional text, lists, nested and GREP styles, and flow through threaded frames and columns with wrap, keep options, widow control, breaks, footnotes, tables and vertical justification. Neither is wired into the app yet; nothing you see changes in this release.
- Parity re-measured in 170 traced rows against professional layout and PDF applications: 93 (55 percent). The earlier 48.0 of 53 credited menu entries that fail or run without parameters in the window and left out work on existing PDFs.

## 0.12.0 · 2026-10-08

- Websites from any layout: File > Export > Website makes a folder (or a .zip) of web pages that reflow for phones, in the document's own type, colours and embedded fonts. A magazine or report with several articles becomes a home page with a card for each article and a page per article, figures placed among the paragraphs; a web template keeps its rows and columns (hero, feature columns, card grids, stats) and stacks them on a phone; one-page pieces become one page.
- The edition: a page-by-page view of the layout as designed, spreads side by side on wide screens, with its text kept for search and reading aloud and links on the pages clickable.
- An address for the site adds a sitemap, an RSS feed for articles, canonical and share links; every article page carries its headline, description and author for search engines.
- Publish Online (File > Publish Online): the open document's site gets a link served from this computer, updated each time you publish again; the list of published sites opens, copies, shows, downloads as .zip or unpublishes each one.
- Export reports what to fix before publishing: images without alt text, buttons without a link, placeholder art still in place, fonts that cannot be embedded.
- For agents: `export_document` takes `web` and the `publish_website` tool publishes, lists and unpublishes (29 tools); `./formdesign export FILE --out site.zip` from a terminal.
- Parity with the reference layout application measured at 48.0 of 53, unchanged: HTML export and Publish Online (row 42) stays partial because a published site's link works on this computer only; a hosted publishing service is not built.

## 0.11.0 · 2026-10-08

- Workspaces: Window > Workspace and a switcher in the title bar with Essentials, Advanced, Book, Digital Publishing, Interactive for PDF, Printing and Proofing and Typography, plus your own (New, Delete, Reset).
- Panels: drag a group by its header within or between the columns, drop a tab between groups to make a new group, set group heights and the dock's width, right-click a header to close or minimise a group; all remembered.
- Keyboard shortcut sets (Edit > Keyboard Shortcuts, Alt+Shift+Ctrl+K): product areas, search, current shortcuts, a new shortcut with the command that has it now, Show Set; tools are listed and can be rebound. Menus show the keys as changed.
- Soft proofing: View > Proof Setup (Working CMYK, a custom press with any CMYK profile, intent and Simulate Paper Color, RGB screens, two colour-blindness simulations) and View > Proof Colors. Loaded ICC profiles are kept in the data folder.
- Spelling in other languages: text is checked in its own language; Edit > Language Dictionaries gets twenty dictionaries from the LibreOffice project or installs your own Hunspell files.
- Fixed: a request whose window closed mid-call no longer leaves its reply for the next call (every later answer was one behind); a core shortcut works straight after the selection changes, without opening a menu first; dialog fields and notes are styled.
- Parity with the reference layout application measured at 48.0 of 53.

## 0.10.0 · 2026-10-08

- Object States (Window > Object States): make a multi-state object from a selection, show, rename and release states.
- Buttons and Forms: buttons that go to a page or a URL; text fields, check boxes, combo boxes, list boxes and signature fields with names, defaults, choices, font size, multiline and required. Placed video and sound get Play on page load, Loop and Show controls.
- Page Transitions: a transition and speed for each spread, Apply to All Spreads, Clear All.
- The XML Tags and Structure panels (Alt+Ctrl+1): tag frames and text, map paragraph styles to tags, load a DTD and validate, import XML into tagged frames, export XML.
- Libraries (Window > Library): libraries of saved pieces with thumbnails; add the selection, drag an item onto the page to place it there, or place it where it was; rename, delete and search. Libraries live in the data folder or in `FORMDESIGN_LIBRARIES_DIR`.
- The `library` MCP tool (28 tools): agents list, create and fill libraries and place their pieces.
- Parity with the reference layout application measured at 47.0 of 53.

## 0.9.0 · 2026-10-08

- Find/Change (Edit > Find/Change, Ctrl+F): a floating window with Text, GREP, Glyph and Object tabs; the page-layout special characters and GREP codes, lookahead, lookbehind and `$1`; Find Format and Change Format; scopes, case, whole word, locked, hidden and parent-page options; tables and footnotes included; Find All with page and context; Find Next (Alt+Ctrl+F), Change, Change All, Change/Find; twelve built-in queries and your own.
- The `find_change` MCP tool (27 tools): count, list and change all, and run or save queries.
- Check Spelling (Ctrl+I) with suggestions, Skip, Change, Ignore All, Change All and Add; Dynamic Spelling underlines misspelled words; a dictionary for each document with its hyphenation exceptions.
- Type on a Path Options: align, start, flip, delete type from the path.
- Preflight profiles: [Basic], Commercial print, PDF/X-1a no transparency, Saddle-stitched booklet, Digital and screen, and your own; new checks for bleed, text near the trim, small type, very high resolution, spot inks, transparency and page count. The MCP `preflight` tool takes a profile.
- Fixed: function keys work while typing; the Make layout button stays in view in a short panel.
- Parity with the reference layout application measured at 46.0 of 53.

## 0.8.0 · 2026-10-08

- Separations Preview (View > Separations Preview, Shift+F6): one plate at a time, spot inks, and the ink limit marked in red.
- Overprint Preview (View > Overprint Preview, Alt+Shift+Ctrl+Y).
- The Review group: Track Changes (accept or reject one change or all), Notes (add, edit, delete, convert to text) and Conditional Text (new, apply, clear, show or hide, delete).
- The Story Editor shows each paragraph's style name beside it and a line where the text is overset.
- Object Style Options: name, fill, stroke, stroke weight and paragraph style, applied to every object that uses the style; Redefine from the selection; Delete.
- Parity with the reference layout application measured at 44.5 of 53.

## 0.7.1 · 2026-10-08

- Documentation: the wiki in `.docs/wiki/` (sixteen pages), `.docs/BRANCHING.md`, the user manual `docs/MANUAL.md`, this changelog, and `.github/workflows/wiki.yml` to publish the wiki.
- The `book` MCP tool: agents create books, add chapters, number pages, synchronise styles and export one PDF (26 tools).
- File > Recover Unsaved Documents reopens the recovery copies written every minute.

## 0.7.0 · 2026-10-08

- Rulers along the canvas with drag-out guides (View > Rulers, Ctrl+R).
- The Glyphs panel, drawn in the document's own fonts (new core methods `fonts.styles`, `fonts.face`, `fonts.data` and `/api/core/font`).
- The Tabs panel: a ruler of tab stops with alignment, position, leader and align-on.
- One Styles tab for paragraph, character and object styles; object styles can be applied and made from a selection.
- The Table panel: rows and columns, header and footer rows, row height, column width, cell fill, inset and vertical justification, borders, alternating rows, table and cell styles.
- Books (File > Book): chapters of saved documents, page numbering across them, style synchronisation, one PDF.
- The Story Editor (Edit > Edit in Story Editor, Ctrl+Y).
- A tab click opens a minimised panel group; the status bar shows section page names.

## 0.6.1 · 2026-10-08

- The right column shares its height, so Swatches, Pages, Layers, Links, Preflight and Info are all reachable beside Make.
- Panel tab names read in full.
- Typing straight after drawing a text frame keeps its first letters.
- A Markdown heading under the title becomes the deck, a "By Name" line the byline.
- The first parity measurement against a reference layout application.

## 0.6.0 · 2026-10-07

- The desktop app for macOS, Windows and Linux (Tauri 2, the engine and the layout core as sidecars).
- CI: frontend build, engine checks, template lint, skills drift, a command-line make, script syntax, the em dash and emoji scan; desktop bundles on each tag.
- The PDF Reader: thumbnails, selectable text, search, outline, plain text, Extract into Make.
- The agent skills: `formdesign-harness` with eight sub-skills, `formdesign-template-creator`, `formdesign-skillset`; `CLAUDE.md`, `AGENTS.md`, the `.agents/skills` mirror.
- Briefs are read for page counts, dates, times, issues, brands and event names.
- Titles, dates and prices shrink further before any word is trimmed.

## 0.5.0 · 2026-10-07

- Intake of Markdown, Word, RTF, text, HTML, CSV, spreadsheets, PDFs, images and briefs.
- 71 templates with the compiler, registry, checker and brand kits.
- The Make pass: rank, fill, thread, continue, fit, report.
- The MCP server (25 tools), the stdio bridge, the agent installers and the CLI.
- The editor: tiled canvas, overlays, input, menus from the core's catalogue, tool rail, tabs, and first versions of the panels and dialogs.

## 0.1.0 · 2026-10-07

- The scaffold: dispatcher and setup scripts, formdesign-core over FormDesign's own layout crates, the FastAPI engine with the window socket, the Studio Dark shell and home screen.
