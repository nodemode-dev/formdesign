# Getting around

Starting FormDesign and finding your way around its window. Part of the [[User-Manual]].

## Install

| System | What you get |
| --- | --- |
| macOS | a `.dmg`: open it and drag FormDesign to Applications. An unsigned build opens with right-click, Open the first time |
| Windows | an `.msi` and an NSIS `-setup.exe`. An unsigned installer shows SmartScreen: More info, Run anyway |
| Linux | `.deb`, `.rpm` and an AppImage. The AppImage adds itself to your applications menu on its first start; a notice offers Remove |
| Android 14 or later, arm64 | an `.apk` ([[Manual-Android]]) |

Released builds are listed at https://formai.tools/download/. From the source folder: `./formdesign install`, then `./formdesign boot`, and open http://localhost:5196.

## The home screen

With no document open you see the home screen:

| Button | What it does |
| --- | --- |
| Make a layout (`Ctrl+M`) | opens the Make panel to build a layout from files and a brief ([[Manual-Make]]) |
| New from template | the template gallery: pick one, then Create empty or Create with sample content |
| Open (`Ctrl+O`) | a `.fdes`, `.fdoc` or `.idml` document; a PDF, a `.pub`, `.qxd`, `.qxp`, `.pmd` or `.p65` file (rebuilt as an editable layout through LibreOffice, with a report) or a `.dxf` drawing |

Recent documents are listed underneath. File > New > Document... (`Ctrl+N`) starts a blank document with print, web or mobile presets, margins, columns and bleed. Dropping files anywhere on the window starts a Make with them. Help > Demos opens three prepared documents.

## The workspace

| Area | What is there |
| --- | --- |
| Title bar | the menus (File, Edit, Layout, Type, Object, Table, Effect, View, Window, Help; on macOS in the menu bar at the top of the screen), undo and redo, zoom, Make, the workspace switcher, Preferences. On Windows and Linux also the document's name and the window buttons |
| Control bar | the selection's position, size, rotation, fill and stroke; with text, the font, size, leading, tracking and alignment |
| Tool rail | 41 tools; hold a tool to see its group; single-key shortcuts |
| Document tabs | every open document; a dot marks unsaved changes |
| Canvas | pages on the pasteboard, rulers on the top and left |
| Panels | Properties, Character, Paragraph; Glyphs and Tabs; Changes, Notes and Conditions; States, Buttons and Transitions; Make and Slots; Swatches, Styles and Table; Pages, Layers and Links; Preflight, Info and Separations; Structure and Tags; Library |
| Dock | terminals, Claude Code, the Chat, other agents and the Assistant ([[Manual-Agents]]) |
| Status bar | the engine and layout core, the current page, the active tool, the proof condition, the version |

**Moving panels.** Minimise a group with its minus button. Drag a group by its header to move it, or into the other column. Drag a tab onto another group's header to join it, or between groups to make a new group. Drag the bar between groups to set heights (double-click to let a group size itself). Right-click a group's header to close or minimise it; the Window menu brings a closed panel back. `Tab` hides every panel. FormDesign remembers all of this.

**Workspaces.** Window > Workspace, or the switcher in the title bar: Essentials, Working with Claude, Advanced, Book, Digital Publishing, Interactive for PDF, Printing and Proofing, and Typography. New Workspace saves your own arrangement; Delete Workspace removes one of yours; Reset puts the current one back.

**Search.** Edit > Search... (`Ctrl+K`) finds any command by name.

## Preferences

Edit > Preferences... (`Ctrl+,`, or the gear) opens a window with a rail of sections:

| Section | What it sets |
| --- | --- |
| General | Settings Storage, Autosave (every 1, 2, 5, 10 or 15 minutes, or off), About FormDesign (the version and the third-party notices), Reset |
| Interface | Theme (26 themes), Accent and Accent intensity, Language (23), Interface Size (75 to 150 percent, or 50 to 200 custom), Applications menu (Linux AppImage), Window titlebar (Linux: Use the desktop's titlebar) |
| Units & Rulers | Measurements and the units rulers and fields use |
| Plugins | The MCP endpoint and setup lines for each agent, Agent access (whether agents may use FormDesign at all), Claude Code in FormDesign (program, starting folder, first message), and the other agent programs |
| AI | The model provider for the Assistant: OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio, or Add a provider; List models |

**Interface Size** is also in View > Interface Size (Zoom In, Zoom Out, Actual Size). `Ctrl` with `+`, `-` and `0` keep zooming the page, not the interface.

**Keys.** Edit > Keyboard Shortcuts... (`Alt+Shift+Ctrl+K`) changes keys ([[Manual-Keyboard]]).
