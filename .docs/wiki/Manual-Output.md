# Checking, exporting and printing

Getting a document out of FormDesign: checking it, exporting it, printing it, putting it on the web, and the other outputs. Part of the [[User-Manual]].

## Checking your work

- The **Preflight** panel lists overset text, missing fonts and links, low-resolution images and RGB colour in print documents, and goes green when the document is ready. Choose a profile for where the file is going: Commercial print, PDF/X-1a, Saddle-stitched booklet, Digital and screen; Define makes your own.
- The **Info** panel shows the pointer's position and the selection's size. Preview (`W`) hides guides and frame edges.
- View > Separations Preview (`Shift+F6`) shows one plate at a time, or Ink Limit in red where a total is exceeded. View > Overprint Preview (`Alt+Shift+Ctrl+Y`) shows overprinting.
- View > Proof Setup picks a press (Working CMYK, or Custom with your printer's `.icc` file, the rendering intent and Simulate Paper Color) and screens; View > Proof Colors turns proofing on. The status bar names the condition.

## Exporting

File > Export... (`Ctrl+E`) exports:

| Format | Notes |
| --- | --- |
| PDF | print or interactive, page ranges, bleed and crop marks, PDF/A-2b, PDF/A-2a, PDF/UA-1, PDF/X-1a:2001, PDF/X-3:2002 and PDF/X-4, tagged PDF with headings, reading order and alt text. Single pages, not spreads. PDF/X output is not fully validated, so have the printer preflight it |
| IDML | for other page-layout programs |
| EPUB, fixed-layout EPUB | e-books |
| HTML, Website | a single page, or a whole site (below) |
| PNG, JPEG, SVG | pictures of pages |
| Text, XML | the words, or the tagged structure |

Exports go to a download or to the Exports folder of the data folder. On Android they stay in the app's private Exports folder ([[Manual-Android]]). File > Package... collects the document, its links, an IDML copy and a report into a folder for a printer (fonts are listed, not copied).

## Printing

File > Print... (`Ctrl+P`) opens the Print window (new in v0.98.0):

1. At the top, choose a **preset** and the **printer**. The window opens with the settings you used last; [Default] starts over; Save Preset keeps the current settings under a name.
2. **General**: copies, pages, Collate and Reverse order.
3. **Setup**: the paper size, the orientation (portrait, landscape and both reversed), the scale as a percent or Scale to fit, and where the page sits on the sheet.
4. **Marks and Bleed**: each printer's mark and the bleed have their own controls.
5. **Output**: the inks to separate.
6. **Summary**: every setting, before you print. The preview under the sections shows the sheet and says when part of the page falls off it.
7. Press Print. FormDesign prints through the system's `lp` or `lpr`. When no printer is found, the list says so and Print saves the pages as a PDF.

File > Print Booklet... imposes the pages two-up for saddle stitching or perfect binding, with creep, and saves the PDF.

## Websites and Publish Online

Export's **Website** format turns the document into a site: a folder (or a `.zip`) of pages that reflow for phones, in the document's own fonts and colours.

- **Web pages**: Automatic, One per article, One per page, or One long page.
- **Layout**: article, landing page, card, email or docs, or from the template.
- **Edition**: a page-by-page view of the layout as designed, with searchable text.
- **Address**: where the site will live; with it you get a sitemap, an RSS feed and links that work when shared.

The result lists what to fix: pictures without a description (Object > Object Export Options..., Alt Text), buttons with no link, placeholder art, and fonts whose licence does not allow the web. File > Publish Online... serves the site from this computer with a link you can open now; the list there opens, copies, shows, downloads or unpublishes each site. To put it on the public web, upload the exported folder to a static host.

## Books

File > Book... collects saved documents as chapters. Add documents from your Projects folder, put them in order and mark the style source, then **Update Numbering**, **Synchronize Styles** or **Export Book PDF**. A chapter open with unsaved changes has to be saved first.

## Interactive documents

Window > Interactive has Object States, Buttons and Forms, Page Transitions, Animation, Timing and Bookmarks. In an exported PDF, buttons work as links; form fields, video, sound and page transitions are kept in the document but not written into the PDF yet. A website plays the video and sound.

## XML

Window > XML Tags Panel and XML Structure Panel (`Alt+Ctrl+1`) tag frames and text, map styles to tags, load a DTD and validate. File > Export > XML... writes the structure; File > Import XML... fills tagged frames.

## Libraries

Window > Library Panel keeps pieces you use again with their styles and colours: choose or make a library, select objects and choose Add; drag a thumbnail onto the page to place a copy, or Place to put it back where it came from. Libraries are `.fdlib` files in your Libraries folder (or `FORMDESIGN_LIBRARIES_DIR`).
