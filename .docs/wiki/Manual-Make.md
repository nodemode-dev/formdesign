# Making a layout

The quickest way to a finished piece: give FormDesign your material and a few words about what you want, and it builds a first version from one of its 71 templates. You then finish it by hand or ask an agent to. Part of the [[User-Manual]]; the developer's view is on [[Make-Pass]] and [[Templates]].

## Make a layout from your files

1. Press Make a layout on the home screen, the Make button in the title bar, or File > Make a Layout... (`Ctrl+M`). You can also drop files anywhere on the window.
2. **Content.** Drop files on the box or click it to choose: Markdown, Word, RTF, text, HTML, CSV and spreadsheets, PDFs, images and GIFs. A folder works too.
3. **Brief.** Say what you want in plain words, for example "a two page newsletter for the Elm Street garden club, warm, green accent". FormDesign reads the kind of piece, the size (A4, Letter, square, story ad, 1080x1350), the page count, the tone, colours, brand, dates, times and calls to action.
4. Exact facts go in as `Key: value` lines, which fill those slots exactly: `Headline: The Slow Craft`, `CTA: Read the issue`, `Date: Saturday 12 June`, `Venue: The Old Tram Depot`, `Price: $18`, `URL: harbour.example`.
5. **Analyse.** FormDesign reads everything and shows the templates that fit, best first, with the reason. Pick one, or Browse all.
6. Choose a brand kit, or let the brief's colours style it.
7. **Make layout.** Variations 2 or 3 makes alternatives in other templates.

## Read the report

The report under the button says what happened:

- which slots were filled, and which still show the template's sample text;
- which image frames hold placeholder art;
- what copy was trimmed or shrunk to fit;
- which of your files were not used;
- preflight problems.

The **Slots** tab lists every named slot with its text or image, so you can replace what is still sample text without hunting for the frame.

## Good habits

- Put the article's title as the first heading, a one-line deck as a heading right under it, and "By Your Name" on its own line.
- Name your photos so their subject is in the file name.
- State the important facts as `Key: value` lines.

## Start from a template instead

File > New from Template... opens the gallery. Pick a template, then Create empty or Create with sample content. Templates you save yourself appear beside the built-ins.

## Brand kits

A brand kit is a palette, fonts and a logo that re-skins any template. Make one in the Make panel's Style step, or File > Brand Kits...; a brief's colour words make a one-off kit. Window > Colour Theme from Image... builds colours from a picture.

## Layouts from a PDF

Drop a PDF on the Make panel or the canvas: FormDesign reads its structure (title, sections, text) and its images and makes a layout from them. File > Place puts a PDF's pages on the page as graphics. FormDesign does not view or edit PDFs themselves; that is FormPDF, a separate app.

## From a terminal

`./formdesign make article.md photo.jpg --brief "a two page newsletter" --out newsletter.pdf` does the same without the window, from the source folder.
