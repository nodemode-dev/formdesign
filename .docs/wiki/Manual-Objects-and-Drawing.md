# Objects and drawing

Frames, pictures, drawing, colour, guides and pages. Part of the [[User-Manual]].

## Pages and parents

- The Pages panel shows parent pages (masters) at the top and the document's pages below. Drag a parent onto pages to apply it; double-click a page to go to it. The buttons underneath insert, duplicate and delete pages; the size menu changes the page size.
- Layout > Pages has Insert Pages..., Move Pages..., Insert Pages from Document... (with their objects, threaded text, pictures, styles, layers and parents; tick Move to take them out of an open source), Add Page to Spread (gatefolds of up to ten pages) and Allow Selected Spread to Shuffle.
- Layout > Margins and Columns..., File > Document Setup... (`Alt+Ctrl+P`) and Layout > Numbering & Section Options... are the page-layout dialogs. With Adjust layout on, objects move with the margins.
- Layout > Liquid Layout... sets how pages adapt when their size changes; Object > Liquid Layout Options... sets each object's pins. Layout > Create Alternate Layout... copies the pages at another size. These rules apply inside FormDesign; no export carries them.
- View > Rotate Spread turns the view of a spread without changing the document.

## Frames, images and links

1. File > Place... (`Ctrl+D`) places an image, a drawing (`.svg`), text, a video or a sound into the selected frame or a new one; choose several files and click or drag to place them one after another.
2. Object > Fitting fits content to the frame, the frame to the content, or fills proportionally; Frame Fitting Options... keeps it fitted.
3. The Links panel lists every placed file with its page and effective resolution, and relinks, updates or embeds it. Edit > Edit Original opens the file in its own program.
4. SVG drawings stay vectors on the page and in PDF export, and [artwork](#artwork) is one command away. A `.cdr` or `.cmx` drawing is placed through a separate reader, one page at a time; without the reader FormDesign says so.

**Working with the other Form apps:**

- File > Send To hands the selection, the page or the document to another Form app on this computer. Installed apps that are not running say Open First and are opened before sending.
- Object > Edit in FormVis (a placed picture) or Edit in FormPath (a placed SVG, artwork or a drawn object) sends one object with a note of where it belongs.
- Work that arrives waits in a notice with Open, Place and Decline. A piece that comes back also has Replace: same frame, crop and position, one undo step.
- File > Send Back returns a document another app sent for editing.

**Editing pictures without touching the original:**

- Object > Image > Edit Image... crops, turns, flips and tones a picture with a live preview; OK writes an edited copy beside the original and relinks the frame. Undo goes back to the original.
- Object > Image > Retouch Image... removes spots (Healing Brush, Clone Brush: `Alt`-click to set the source) and red eye.
- Object > Image > Adjustments... keeps exposure, contrast, saturation, temperature, hue, lightness, levels, black and white and a curve live; reopen it to change them or Remove Adjustments.
- Object > Effects has Drop Shadow..., Inner Shadow..., Outer Glow..., Inner Glow..., the feathers and Transparency... (opacity and sixteen blend modes).
- Object > Text Wrap... wraps text around a frame, its shape, above and below it, or inside it with Invert.
- Object > Generate Alt Text..., Generate Image... and AI Expand... use the model provider from Preferences > AI.

**Copy and paste** work across documents and carry stories, pictures, swatches and styles. Pasting objects into text anchors them. Paste in Place keeps the position; Paste Into puts a copied picture inside the selected frame. Edit > Step and Repeat... (`Alt+Ctrl+U`) makes rows, columns or a run of copies. Object > Generate QR Code... draws a QR code into a frame. Object > Captions > Generate Static Caption puts the picture's alt text, name or file name under it.

## Drawing

- Under Direct Selection (`A`), drag the handle inside a corner to round it; `Alt`-click changes its kind. Object > Corner Options... rounds, insets or bevels corners; Object > Convert Shape turns a frame into another shape.
- Object > Paths has Join, Open Path, Close Path, Reverse Path, Make Compound Path (`Ctrl+8`), Round Corners..., Offset Path..., Outline Stroke, Simplify..., Smooth Points, Average..., Width Profile..., Knife... and Shape Crafter.... Object > Pathfinder adds, subtracts, intersects or excludes shapes.
- The Shape Crafter tool (`Shift+M`) merges the regions you drag across, or erases them with `Alt`; the Width tool (`Shift+W`) drags a stroke's width.
- Object > Blend > Make... steps between two objects and stays live. Effect > Distort & Transform > Add Effect... adds live effects; Object > Expand Appearance bakes them. Window > Appearance lists fills, strokes and effects.
- Object > Brush... strokes a path with a calligraphic, scatter, art or pattern brush; Object > Symbols holds reusable art; Object > Repeat > Make... makes radial, grid or mirrored copies.
- Object > Trace Image turns a picture into shapes; Object > Fill Regions fills the regions lines make; Object > Clipping Mask and Opacity Mask clip or fade art; Object > Freeform Gradient... and Create Gradient Mesh... colour by points; Object > Envelope Distort bends art.
- `Shift+D` cycles Draw Normal, Draw Behind and Draw Inside; a chip in the status bar shows the mode. Double-click a group to work inside it alone; `Escape` leaves.
- **Artboards** are export regions apart from pages: Object > Artboards > New Artboard, or the Artboard tool (`Shift+O`). File > Export Artboards as PNG... or as PDF....

## Artwork

Artwork is a frame that holds a whole vector drawing, made in a drawing editor of its own: pen, pencil and brushes, shapes, type, gradients, patterns, blends, layers and the rest.

1. Object > Artwork > New Artwork... opens the editor. With an empty frame selected the drawing takes its place and size; otherwise it lands in the middle of the page. Draw, then choose Done. Cancel leaves the page as it was.
2. Double-click artwork, or select it and choose Object > Artwork > Edit Artwork..., to open the same drawing again with its layers and live objects. However much you change, Done is one step to undo.
3. A placed `.svg` stays a placed drawing: a frame you crop, scale, fit, relink or send to FormPath, listed in Links. Select it and choose Edit Artwork... to turn it into artwork. With the whole drawing in view the editor opens the file itself, text and all; a cropped or shaped frame opens as the shapes it shows, with text as outlines. After Done the page no longer follows the file.
4. To turn objects you drew on the page into artwork, select them and choose Edit Artwork.... They change only when you choose Done; text becomes outlines.
5. Object > Edit in FormPath sends artwork with its layers and live objects. Replace, in the notice when it comes back, puts the changed drawing in its place as artwork, in one undo step.

On the page artwork moves, turns, scales, wraps text and takes opacity like any other object. It is made of real shapes: PDF and SVG export keep them as vectors, an `.idml` gets each artwork as a placed vector PDF, and a reflowable EPUB, HTML and a website get it as SVG. A fixed-layout EPUB draws whole pages as pictures. A blur or another pixel effect inside a drawing becomes a picture at 300 pixels per inch.

Object > Ungroup takes artwork apart into ordinary shapes; it can then no longer be opened in the drawing editor.

## Colour and swatches

The Swatches panel holds colours, tints, gradients and colour groups; print templates use CMYK swatches. Window > Color has New Tint Swatch..., New Gradient Swatch..., New Color Group... and the mixed inks. Window > Output > Ink Manager... prints a spot ink as process or aliases it. Edit > Edit Colors > Recolor Artwork... swaps every colour of a selection at once.

## Rulers and guides

Rulers count from the top-left of the spread in your units (Preferences > Units & Rulers). Drag from a ruler onto a page to place a guide; drop it on the pasteboard, or hold `Ctrl`, for a guide across the spread. View > Rulers (`Ctrl+R`) and Guides and Margins (`Ctrl+;`) hide them. Layout > Create Guides... makes rows and columns of guides.

## Layers

The Layers panel shows, hides, locks and orders layers. Window > Layers > New Layer and Delete Unused Layers; Object > Object Layer Options... sets one object's layer settings.
