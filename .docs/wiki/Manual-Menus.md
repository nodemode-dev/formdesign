# Menus

What is in each menu, read from the layout core's command catalogue (`native/formdesign-engine/src/cmd/`) and the window's own additions (`frontend/src/ui/shell.ts` and the modules in `frontend/src/features/`). Keys are for Windows and Linux; use `Cmd` for `Ctrl` on macOS. A command that needs settings opens a dialog with them. Part of the [[User-Manual]].

## File

- Make a Layout... (`Ctrl+M`), New from Template..., Brand Kits..., Book..., Share for Review..., Import PDF Comments..., Export... (`Ctrl+E`), Publish Online...
- Open... (`Ctrl+O`), Close (`Ctrl+W`), Save (`Ctrl+S`), Save As... (`Shift+Ctrl+S`), Place... (`Ctrl+D`)
- New > Document... (`Ctrl+N`)
- Import XML...; Export > PDF..., IDML..., EPUB (Reflowable)..., EPUB (Fixed Layout)..., HTML..., Text..., XML..., SVG..., Separations...
- Document Setup... (`Alt+Ctrl+P`), Package... (`Alt+Shift+Ctrl+P`), Print... (`Ctrl+P`), Print Booklet...
- Export Artboards as PNG..., Export Artboards as PDF...
- Save a Version..., Version History..., Recover Unsaved Documents
- On Android only: Save a Copy to This Device..., Send a Copy...
- On Windows and Linux desktop only: Quit FormDesign

## Edit

- Undo (`Ctrl+Z`), Redo (`Shift+Ctrl+Z`)
- Cut (`Ctrl+X`), Copy (`Ctrl+C`), Paste (`Ctrl+V`), Paste without Formatting (`Shift+Ctrl+V`), Paste Into (`Alt+Ctrl+V`), Paste in Place (`Alt+Shift+Ctrl+V`), Duplicate (`Alt+Shift+Ctrl+D`), Clear (`Delete`), Step and Repeat... (`Alt+Ctrl+U`)
- Select All (`Ctrl+A`), Deselect All (`Shift+Ctrl+A`)
- Find/Change... (`Ctrl+F`), Find Next (`Alt+Ctrl+F`)
- Spelling > Check Spelling... (`Ctrl+I`), Dynamic Spelling, Dictionary..., Language Dictionaries...
- Autocorrect..., Enable Autocorrect
- Edit in Story Editor (`Ctrl+Y`), Edit Original (a placed file)
- Edit Colors > Recolor Artwork..., Color Settings..., Preferences > Units & Grids...
- Search... (`Ctrl+K`), Keyboard Shortcuts... (`Alt+Shift+Ctrl+K`), Preferences... (`Ctrl+,`)

## Layout

- First Page, Previous Page (`Shift+PageUp`), Next Page (`Shift+PageDown`), Last Page, Previous Spread, Next Spread, Go to Page..., Edit Parents
- Pages > Insert Pages..., Delete Pages, Move Pages..., Insert Pages from Document..., Duplicate Spread, Add Page to Spread, Allow Selected Spread to Shuffle, Apply Parent to Pages..., New Parent..., Parent Page Options..., Edit Parents, Override All Parent Page Items, Remove All Local Overrides, Detach All Objects from Parent
- Margins and Columns..., Numbering & Section Options..., Create Guides..., Liquid Layout..., Create Alternate Layout...
- Table of Contents..., Update Table of Contents

## Type

- Character (`Ctrl+T`), Paragraph (`Alt+Ctrl+T`), Paragraph Styles (`F11`), Character Styles (`Shift+F11`), Character Options..., Paragraph Options...
- OpenType..., Change Case..., Clear Overrides, Find/Replace Font..., Find More Fonts..., Load Styles..., New Style Group...
- Character Styles > Add Character Style..., Remove Character Style...
- Bulleted and Numbered Lists > Define Lists...
- Hyperlinks & Cross-References > New Hyperlink..., New Hyperlink Destination..., Insert Cross-Reference..., Update Cross-Reference
- Text Variables > Define..., Insert Variable
- Insert Footnote, Document Footnote Options..., Insert Endnote, Document Endnote Options...
- Track Changes > Track Changes in Current Story, Accept All Changes, Reject All Changes
- Type on a Path > Options..., Add Type to Path
- Fill with Placeholder Text, Create Outlines (`Shift+Ctrl+O`), Glyphs (`Alt+Shift+F11`), Tabs (`Shift+Ctrl+T`), Auto Style

## Object

- Transform > Move... (`Shift+Ctrl+M`), Rotate..., Scale..., Reflect..., Shear..., Transform Each...; Arrange; Align; Distribute; Group (`Ctrl+G`), Ungroup (`Shift+Ctrl+G`)
- Select > Container, Content, Next Object
- Text Frame Options... (`Ctrl+B`), Text Wrap..., Text Wrap Contour Options..., Anchored Object > Options..., Release
- Fitting (and Frame Fitting Options...), Corner Options..., Convert Shape, Clipping Path > Options..., Convert Clipping Path to Frame
- Image > Edit Image..., Retouch Image..., Adjustments...; Trace Image > Make and Expand...
- Artwork > New Artwork..., Edit Artwork...
- Effects > Drop Shadow..., Inner Shadow..., Outer Glow..., Inner Glow..., Basic Feather..., Gradient Feather..., Directional Feather..., Transparency...
- Paths > Round Corners..., Simplify..., Smooth Points, Average..., Expand Corners, Join, Open Path, Close Path, Reverse Path, Make Compound Path (`Ctrl+8`), Release Compound Path (`Alt+Shift+Ctrl+8`), Shape Crafter..., Knife..., Offset Path..., Outline Stroke, Width Profile...
- Pathfinder; Shapes > Spiral..., Arc..., Rectangular Grid..., Polar Grid...
- Blend > Make..., Expand, Release; Repeat > Make...; Envelope Distort > Make...; Fill Regions > Fill Regions..., Make, Expand, Release
- Clipping Mask > Make; Opacity Mask > Make Opacity Mask; Freeform Gradient...; Create Gradient Mesh...; Brush...; Appearance > Add Fill or Stroke...; Isolate Blending; Expand Appearance
- Symbols > New Symbol..., Place Instance..., Break Link to Symbol, Redefine Symbol..., Delete Symbol...
- Artboards > New Artboard, Delete Artboard
- Captions > Generate Live Caption, Generate Static Caption; Generate QR Code...
- Object Layer Options..., Object Export Options..., Liquid Layout Options..., Object Styles (`Ctrl+F7`)
- Generate Alt Text..., Generate Image..., AI Expand... (these use the model provider from Preferences > AI)

## Table

Table Panel (`Shift+F9`), Insert Table... (`Alt+Shift+Ctrl+T`), Convert Text to Table..., Convert Table to Text..., Table Options..., Cell Options..., Table Style Options..., Cell Style Options..., Insert > Row Above, Row Below (`Ctrl+9`), Column Left, Column Right (`Alt+Ctrl+9`), Delete > Row, Column, Merge Cells, Unmerge Cells, Split Cell, Convert Cell Type, Place Image in Cell..., Cell Strokes..., Distribute Columns Evenly, Sort.

## Effect

Distort & Transform > Add Effect... (Round Corners, Zig Zag, Roughen, Pucker and Bloat, Twist, Transform and thirteen warps, kept live).

## View

- Zoom In (`Ctrl+=`), Zoom Out (`Ctrl+-`), Fit Page in Window (`Ctrl+0`), Fit Spread in Window (`Alt+Ctrl+0`), Actual Size (`Ctrl+1`), Entire Pasteboard (`Alt+Shift+Ctrl+0`), Interface Size (Zoom In, Zoom Out, Actual Size)
- Preview (`W`), High Quality Display (Typical Display when it is on), Previous Page, Next Page, Rulers (`Ctrl+R`), Guides and Margins (`Ctrl+;`), Frame Edges (`Alt+Ctrl+H`), Baseline Grid, Text Threads (`Alt+Ctrl+Y`)
- Grids & Guides > Delete All Guides on Spread; Rotate Spread
- Proof Setup, Proof Colors, Overprint Preview (`Alt+Shift+Ctrl+Y`), Separations Preview (`Shift+F6`)
- Linux desktop only: Use the desktop's titlebar

## Window

- Workspace (the built-in and your own workspaces, New Workspace, Delete Workspace, Reset)
- Every panel by name, Hide Panels (`Tab`), Home
- Color > New Tint Swatch..., New Gradient Swatch..., New Color Group..., New Mixed Ink Swatch..., New Mixed Ink Group...; Output > Ink Manager...; Layers > New Layer, Delete Unused Layers; Type & Tables > Index (`Ctrl+U`); Interactive > Bookmarks, Object States Panel, Buttons and Forms Panel, Page Transitions Panel, Animation, Timing; Utilities > Data Merge
- Track Changes Panel, Notes Panel, Conditional Text Panel, Review Panel, Library Panel, XML Structure Panel (`Alt+Ctrl+1`), XML Tags Panel, Assignments Panel, Editor Role, Actions, Assistant, Colour Theme from Image...
- Show Terminal (`Ctrl+J`), New Terminal, Claude Code (`Shift+Ctrl+J`), Chat with Claude (`Alt+Ctrl+J`) (not on Android)
- The commands of installed plug-ins

## Help

About FormDesign; Demos (A magazine feature, An event poster, An annual review); Chat with Claude and Claude Code (desktop and browser).
