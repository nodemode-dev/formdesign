# HASHOUT_LOG · native · FormDesign

Living log for the layout core. Source files stay comment-free; what they would have said lives here, indexed. Read it before editing `native/`.

Current build version: v1.0.0
Last updated: 2026-12-26 · 1.0.0: artwork (#artwork), SVG drawings placed as vectors and content replaced in its frame (#svg-replace), blended groups in PDF export as one picture, each document's own pictures; Rust 1.92 · 2026-12-23 · no core change in 0.99.1 (the version string only) · 2026-12-21 · no core change in 0.99.0 (the version string only) · 2026-12-17 · no core change in 0.98.1 (the version string only) · 2026-12-15 · 0.98.0: file.print's job options for the sheet · 0.97.0: no core change; the core builds for aarch64-linux-android · 2026-12-14 · 0.96.0: serialize any open document and mark saved by uid · 2026-12-11 · no core change in 0.95.1 (the version string only) · no core change in 0.95.0 (the version string only) · 2026-11-30 · no core change in 0.94.0 (the version string only) · 2026-11-29 · 0.93.2: recovery only opens and clears the snapshots it wrote itself (cmd/file.rs, tests/native_files.rs) · no core change in 0.93.1 (the version string only); `cargo test --locked -p formdesign-engine` on 0.93.0's sources, dev profile: 21 passed, 0 failed (layout_core 10, native_files 5, psd_files 6), compiled in 27 m 53 s · no core change in 0.93.0 (the version string only) · no core change in 0.92.0 (the version string only) · no core change in 0.91.0 (the version string only) · no core change in 0.90.0 (the version string only) · no core change in 0.89.0 (the version string only) · no core change in 0.88.0 (the version string and the repository address in Cargo.toml only); 2026-11-13 · no core change in 0.87.0 or 0.86.0 (version string only); 2026-11-11 · PSD header and image data checked before placing; 2026-11-10 · IDML stroke tint and image resolution; 2026-11-10 · HTML entities and intraword underscores on import; 2026-11-10 · IDML link paths decoded as UTF-8; 2026-11-10 · font names filtered in export CSS; 2026-11-10 · PSD formats and sizes checked before decoding; 2026-11-10 · raster scale from the determinant; 2026-11-10 · Separations preview leaves soft masks alone; 2026-11-10 · placed PDF renders bounded per asset; 2026-11-10 · font fallback probes the character map in place; 2026-11-10 · drop cap letters out of the first line's measure; 2026-11-10 · repaint of running headers and live captions; 2026-11-10 · No Break inside the run; 2026-11-10 · newer-format check before parsing; 2026-11-10 · Place reports unplaceable files; 2026-11-10 · thread cursor on groups and refused threads; 2026-11-10 · widow cut takes back its footnotes; 2026-11-10 · Sort Rows keeps exact heights; 2026-11-10 · small caps in website export; 2026-11-10 · Find index markers; 2026-11-10 · raster text brushes in the run's space; 2026-11-10 · unknown align edges refused; 2026-11-10 · hyphenated page names in ranges; 2026-11-10 · rows inserted in a table footer; 2026-11-10 · index order for accented topics; 2026-11-10 · XML tag names checked everywhere; 2026-11-10 · style based-on cycles refused; 2026-11-10 · Trace Image on a transparent picture; 2026-11-10 · Change Case per character; 2026-11-10 · grey percent read back; 2026-11-10 · colour arrays scaled as a whole; 2026-11-10 · RTF code page and Unicode fallback; 2026-11-10 · non-ASCII hex colours refused; 2026-11-10 · GPU tile budget ceiling and error handler; 2026-11-10 · overlapping row and column deletes; 2026-11-10 · page deletion cleans anchored objects and links; 2026-11-10 · native canvas shadows under every page; 2026-11-10 · preflight bleed inside groups; 2026-11-10 · numeric references in Import XML; 2026-11-10 · layer views of duplicated frames; 2026-11-10 · section starts follow duplicated and moved pages; 2026-11-10 · tool state left behind on a document change; 2026-11-10 · IDML OverrideList read back; 2026-11-10 · swatches carried with pasted text and styles; 2026-11-10 · table and cell style rename; 2026-11-10 · frame.thread target check; 2026-11-10 · IDML language names; 2026-11-10 · forced line breaks in IDML export; 2026-11-10 · Arrange on several objects; 2026-11-10 · bounded table import; 2026-11-10 · clipboard in table cells; 2026-11-10 · anchored release in text order; 2026-11-10 · format-only Change All; 2026-11-10 · `$$N` escape in batches; 2026-11-10 · size limit on zipped XML parts; 2026-11-10 · added fonts reach open documents; 2026-11-10 · stale text caret clamped and dropped; 2026-11-10 · XML nesting depth limit; 2026-11-10 · closing a background document; 2026-11-10 · IDML links read only as image files; 2026-11-10 · Change All reaches table cells after body edits; 2026-11-10 · text frames made plain drop their story; 2026-11-10 · a panicking request restores the document; 2026-11-10 · stale recovery snapshots; 2026-11-10 · batch undo entries past the 500-entry limit; 2026-11-10 · table cell lines placed whole; 2026-11-10 · text position map after markers and variables; 2026-10-31 · no core change in 0.85.2 (version string only; the Windows build links the C runtime statically, see the backend log); 2026-10-26 · layout core tests; 2026-10-23 · hyphenation without the GPL Slovak patterns

---

## after v0.99.1 · artwork: an SVG as the engine's own shapes, with its editor's document beside them (2026-12-26) {#artwork}

- refers-to: formdesign-engine/src/artwork.rs :: read_svg, window, linear, Reader, whole_svg, drawn_out, fill_group, release, take_over, drop_unused, as_placed, placed_copy, extent; formdesign-engine/src/cmd/artwork.rs; formdesign-engine/src/cmd/prod.rs :: svg_ops, svg_text; formdesign-engine/src/tools/geo.rs :: hit_item; formdesign-engine/src/tools/select.rs :: selection (Double); formdesign-engine/src/ops.rs :: duplicate, ungroup; formdesign-model/src/item.rs :: Item::artwork, Asset::is_artwork_source; formdesign-model/src/doc.rs :: bounds, follow_masks; formdesign-text/src/fonts.rs :: Shelf; formdesign-render/src/scene.rs :: items_scene; formdesign-core/src/web.rs
- kind: feat
- logged: after v0.99.1 · 2026-12-26

The drawing editor is the family's (formvector, TypeScript, in the window). It hands back an SVG and its own document. The choice here was how the page draws it. A placed SVG or PDF would need a new kind of content every older app shows as an empty frame, so the SVG becomes a group of shapes the engine already lays out, separates, exports and prints, and the editor's document is an asset named by `extra.artwork` on the group. Without artwork nothing new is written. The group's own `shape` is the frame, its first child is the same rectangle without paint and is the group's `clipMask`: an older app needs the child to clip, this one reads the shape for bounds and hits, so what hangs over the frame does not widen the selection and an empty spot of the drawing can still be clicked.

The shapes stay in the drawing's own points and the group's transform carries everything done to it on the page, so Edit Artwork replaces the children and touches no transform.

SVG is read through resvg's usvg (0.47, MIT OR Apache-2.0), which resolves CSS, `use`, units, text and nested viewports into paths; 0.47 is the last on the fontdb 0.23 this workspace has, so the font index is shared and not loaded twice. Its default resolver opens any file an `<image href>` names, so `resolve_string` is replaced: only data addresses are drawn.

- A linear gradient under any transform is still a linear function of the point, so its angle and the stops seen across the shape's box say it exactly; `window` restates the stops and writes out mirror and repeat. A radial one is exact when it stays a circle: off the box's centre it is a clipped square with the gradient at its middle. A stretched or focal radial gradient, a filter and an alpha mask have no shape form here and become a PNG at 300 ppi of that object alone; the reply counts them in `pictures`.
- A stroke under an uneven scale, a dash offset, or a radial or pattern stroke is outlined with kurbo. A clip of several shapes, or an even-odd one, goes through i_overlay because the renderers clip nonzero.
- Fill and stroke split into two objects when either is see-through, when the path is open, or when the stroke is painted first, which is what SVG draws.

IDML and EPUB have no place for the group's clip, masks, opacity and gradient geometry, and the IDML writer drops unnamed gradients and opacity, so `as_placed` gives them a copy of the document where each artwork is one graphic frame holding a PDF or an SVG drawn from the same operations. Ids are handed out in one order, so `web` and `web.asset`, two calls, name the same asset.

A blended group is also isolated. The raster canvas blends a group as one picture, but krilla's `push_blend_mode` sets the mode for each object drawn after it, so two overlapping circles in a Multiply group multiplied each other in the PDF only. `PushOpacity(1.0)`, which Isolate Blending has always emitted, did nothing in krilla either; it is now `push_isolated`, except in PDF/X, whose older levels allow no transparency group.

Two more faults showed on the way and are fixed for every group: a copied group (Duplicate, paste, snippet, library) kept `clipMask` and `opacityMask` pointing at the original's child, so the copy lost its mask; and SVG export wrote a mask as a bare `<g>`, so a drop shadow or feather came out as a flat block.

A double-click on artwork asks the window for `artwork.edit` through `requests` and enters no isolation; Direct Selection takes it whole, because a child changed on the page would be drawn over at the next edit. Ungroup is the way out, and drops the frame, the mark and the asset.

A placed .svg is a graphic frame, not artwork (#svg-replace). Making artwork of every .svg on Place was tried first and given up: the frame, the crop, the link and Replace went with it, and a person who places a file expects a link. `artwork.source` is where one becomes the other. `whole_svg` hands out the file's own text with `at`, the frame's full transform, so a turned or flipped frame stands where it stood; it answers only when the frame crops nothing and paints nothing. Every other frame goes through `drawn_out`, a copy of the document with the drawing as shapes under the frame's outline. A nested SVG picture would have been shorter, but the drawing editor takes one as a picture that cannot be edited. The frame's opacity and blending are left out of the source, because the artwork that takes the frame over keeps them. What the editor reopens has a type of its own, `application/vnd.formvector+...`, so `is_artwork_source` tells it from a placed file in Links and Package.

---

## after v0.99.1 · SVG drawings placed as vectors; content replaced in its frame (2026-12-26) {#svg-replace}

- refers-to: formdesign-render/src/svg.rs (new) :: read, size, to_pdf; formdesign-render/src/images.rs :: is_svg, is_vector, Images::with_fonts, Images::pdf_of; formdesign-render/src/pdf.rs; formdesign-engine/src/assets.rs :: make; formdesign-engine/src/cmd/replace.rs (new) :: over_old, swap_picture, into_frame, measure; formdesign-engine/src/cmd/imaging.rs :: content_replaced; formdesign-engine/src/cmd/prod.rs :: objects_scene, export_svg; formdesign-engine/src/artwork.rs :: as_placed (IDML); formdesign-engine/src/ops.rs :: visual_bounds; formdesign-engine/src/view.rs :: page_image
- kind: feat
- logged: after v0.99.1 · 2026-12-26

The window offered .svg in Place, but `assets::make` could not read one. The asset now keeps the SVG bytes, so Edit in FormPath sends back what was placed, and the renderer turns it into a one-page PDF with krilla-svg once per asset. From there it takes the path placed PDFs already had: rasterised by hayro on screen, vector in PDF export. IDML gets that PDF, because the IDML writer has no SVG element. The natural size is the drawing's CSS size at 96 px to the inch, in points; `pixels` is rounded up and `ppi` corrected, so `natural_size()` is exact.

An SVG is untrusted input. `resolve_string` answers None, because usvg's default opens any file an `href` names; only data URIs load. Sides over 14400 points are refused. `svg::read` is the one reader, for a placed drawing and for artwork, so the same file has the same fonts and the same faults in both. Text uses the layout's own font index: `Images` holds the `Shelf` of the renderer's `FontBook`, so a font added later is there too and nothing is loaded twice. `named_families` puts Inter Tight after Inter: Inter is the drawing editor's and FormPath's default typeface and is not bundled here, so on a computer without it their type came out in Source Serif 4.

krilla-svg 0.8.1 needs Rust 1.92, hence the workspace's `rust-version`. 0.7.0 would have pulled a second krilla.

`frame.replaceContent` always adds a new asset, never writes over the old id: the render caches are keyed by asset id, so an Undo would otherwise show the new pixels. Asset ids also start over in every document, and one renderer serves them all: two documents opened from parcels both had asset 7, and the second showed and exported the first one's drawing. `Images::same_file` drops what is kept when the id comes with another file's bytes. The new content is scaled over the old one's box when the shapes agree within one percent; otherwise it covers the box, centred, so no strip of the frame goes empty. Live adjustments are rebuilt on a raster picture and dropped for a vector one; layer choices belong to the old file and are dropped. A drawn object or a group becomes a graphic frame under its own id, so its place in the stack, its group, and a second round trip still work; its paint and effects are cleared because the drawing that comes back already has them.

`file.exportSvg` and `page.png` take `ids` (only these objects, cropped to their bounds with strokes, clear ground) and `clear` (the page without white). Effects drawn as soft masks are still left out of SVG, as before.
Current build version: v0.99.2
Last updated: 2026-12-23 · no core change in 0.99.1 (the version string only) · 2026-12-21 · no core change in 0.99.0 (the version string only) · 2026-12-17 · no core change in 0.98.1 (the version string only) · 2026-12-15 · 0.98.0: file.print's job options for the sheet · 0.97.0: no core change; the core builds for aarch64-linux-android · 2026-12-14 · 0.96.0: serialize any open document and mark saved by uid · 2026-12-11 · no core change in 0.95.1 (the version string only) · no core change in 0.95.0 (the version string only) · 2026-11-30 · no core change in 0.94.0 (the version string only) · 2026-11-29 · 0.93.2: recovery only opens and clears the snapshots it wrote itself (cmd/file.rs, tests/native_files.rs) · no core change in 0.93.1 (the version string only); `cargo test --locked -p formdesign-engine` on 0.93.0's sources, dev profile: 21 passed, 0 failed (layout_core 10, native_files 5, psd_files 6), compiled in 27 m 53 s · no core change in 0.93.0 (the version string only) · no core change in 0.92.0 (the version string only) · no core change in 0.91.0 (the version string only) · no core change in 0.90.0 (the version string only) · no core change in 0.89.0 (the version string only) · no core change in 0.88.0 (the version string and the repository address in Cargo.toml only); 2026-11-13 · no core change in 0.87.0 or 0.86.0 (version string only); 2026-11-11 · PSD header and image data checked before placing; 2026-11-10 · IDML stroke tint and image resolution; 2026-11-10 · HTML entities and intraword underscores on import; 2026-11-10 · IDML link paths decoded as UTF-8; 2026-11-10 · font names filtered in export CSS; 2026-11-10 · PSD formats and sizes checked before decoding; 2026-11-10 · raster scale from the determinant; 2026-11-10 · Separations preview leaves soft masks alone; 2026-11-10 · placed PDF renders bounded per asset; 2026-11-10 · font fallback probes the character map in place; 2026-11-10 · drop cap letters out of the first line's measure; 2026-11-10 · repaint of running headers and live captions; 2026-11-10 · No Break inside the run; 2026-11-10 · newer-format check before parsing; 2026-11-10 · Place reports unplaceable files; 2026-11-10 · thread cursor on groups and refused threads; 2026-11-10 · widow cut takes back its footnotes; 2026-11-10 · Sort Rows keeps exact heights; 2026-11-10 · small caps in website export; 2026-11-10 · Find index markers; 2026-11-10 · raster text brushes in the run's space; 2026-11-10 · unknown align edges refused; 2026-11-10 · hyphenated page names in ranges; 2026-11-10 · rows inserted in a table footer; 2026-11-10 · index order for accented topics; 2026-11-10 · XML tag names checked everywhere; 2026-11-10 · style based-on cycles refused; 2026-11-10 · Trace Image on a transparent picture; 2026-11-10 · Change Case per character; 2026-11-10 · grey percent read back; 2026-11-10 · colour arrays scaled as a whole; 2026-11-10 · RTF code page and Unicode fallback; 2026-11-10 · non-ASCII hex colours refused; 2026-11-10 · GPU tile budget ceiling and error handler; 2026-11-10 · overlapping row and column deletes; 2026-11-10 · page deletion cleans anchored objects and links; 2026-11-10 · native canvas shadows under every page; 2026-11-10 · preflight bleed inside groups; 2026-11-10 · numeric references in Import XML; 2026-11-10 · layer views of duplicated frames; 2026-11-10 · section starts follow duplicated and moved pages; 2026-11-10 · tool state left behind on a document change; 2026-11-10 · IDML OverrideList read back; 2026-11-10 · swatches carried with pasted text and styles; 2026-11-10 · table and cell style rename; 2026-11-10 · frame.thread target check; 2026-11-10 · IDML language names; 2026-11-10 · forced line breaks in IDML export; 2026-11-10 · Arrange on several objects; 2026-11-10 · bounded table import; 2026-11-10 · clipboard in table cells; 2026-11-10 · anchored release in text order; 2026-11-10 · format-only Change All; 2026-11-10 · `$$N` escape in batches; 2026-11-10 · size limit on zipped XML parts; 2026-11-10 · added fonts reach open documents; 2026-11-10 · stale text caret clamped and dropped; 2026-11-10 · XML nesting depth limit; 2026-11-10 · closing a background document; 2026-11-10 · IDML links read only as image files; 2026-11-10 · Change All reaches table cells after body edits; 2026-11-10 · text frames made plain drop their story; 2026-11-10 · a panicking request restores the document; 2026-11-10 · stale recovery snapshots; 2026-11-10 · batch undo entries past the 500-entry limit; 2026-11-10 · table cell lines placed whole; 2026-11-10 · text position map after markers and variables; 2026-10-31 · no core change in 0.85.2 (version string only; the Windows build links the C runtime statically, see the backend log); 2026-10-26 · layout core tests; 2026-10-23 · hyphenation without the GPL Slovak patterns

---

## v0.98.0 · file.print takes the sheet's paper, orientation, scale and position (2026-12-15)

- refers-to: formdesign-engine/src/cmd/prod.rs :: file_print, job_options, PAPERS, POSITIONS, registration of `file.print`; ../backend/app/command_meta.json (`file.print`)
- kind: feat
- logged: v0.98.0 · 2026-12-15

Issue #24 asked for a Print window laid out by task (Setup with paper size, orientation, scale and page position). The core printed one composite or the plates and handed them to `lp` or `lpr` with copies and a printer only, so the window had nothing to set for the sheet. `job_options` turns six new parameters into the print queue's own job options: `paper` (a named size, `media=`), `orientation` (`orientation-requested=` 3 to 6), `scale` (`fit` is `fit-to-page`, `fill` is `print-scaling=fill`, a percent from 1 to 1000 is `scaling=`, 100 adds nothing), `position` (`position=` with the nine names the queue knows), `collate` and `reverse` (`outputorder=reverse`). They follow every plate of a separations job. The queue lays the PDF out on the sheet, so the core's PDF stays page-sized and the same as an export; this is why the Setup section says some printers keep their own setting. Every value is checked against a fixed list or a range before it reaches the queue's command line, since it ends up there as an argument; a bad value is an error naming the allowed ones. The result gains `options`, the list passed, so an agent can see what was asked for. With no `lp` or `lpr` the PDFs are written as before and the options are not used.

---

## v0.97.0 · formdesign-core builds for aarch64-linux-android (2026-12-15)

- refers-to: ../setup/build_android (step 2); no source change
- kind: build
- logged: v0.97.0 · 2026-12-15

The core and every crate under it are pure Rust (no C library, no build script that needs a system tool), so `cargo build --release --locked -p formdesign-core --target aarch64-linux-android` with the NDK's `aarch64-linux-android34-clang` as linker builds it unchanged. The Android app carries it as `libformdesign_core.so`, a program of its own started by the engine over the same JSON-lines protocol. formdesign-gpu (wgpu) is not part of the core's tree and is not built for Android; the Android window draws with WebGPU, WebGL2 or the 2D canvas.

---

## v0.96.0 · serialize and docs.saved by document, so a save never marks later edits saved (2026-12-14)

- refers-to: `formdesign-core/src/core.rs` Core.serialized, the `serialize` and `docs.saved` methods
- kind: fix
- logged: v0.96.0 · 2026-12-14

`serialize` takes an optional `index` (any open document, not only the active one) and answers `{bytes, title, uid, dirty}`; it keeps the exact `Arc<Doc>` it wrote, keyed by the document's uid, in `Core.serialized`. `docs.saved` with a `uid` marks that kept snapshot as the saved state, so an edit made while the engine was writing the file leaves the document dirty instead of being marked saved; with no uid it marks the active document as before. A uid that was never serialized falls back to the document as it is now. The engine's autosave writes background documents through this without switching the active document.

---

## v0.85.6 · PSD header and image data checked before a PSD is placed (2026-11-11)

- refers-to: `formdesign-render/src/psd.rs` check, header_size, mode_name, MAX_SIDE; `formdesign-engine/src/assets.rs` make
- kind: fix
- logged: v0.85.6 · 2026-11-11

`header_size`, which `images::image_size` and so `assets::make` use to place a PSD, read only the width and height and accepted any size above 0, so a PSB, a 32-bit, indexed or Lab file, a header past the format's 30000 pixel limit, or a file cut short after the header was placed as an empty frame of the header's size and only failed later in decoding (a damaged 30000 x 30000 header made a frame of 30000 pixels a side). `check` reads the header and walks the colour mode, image resources and layer and mask sections by their lengths, then needs: version 1 (version 2, PSB, is refused by name with "save it as PSD"), 1 to 56 channels, 8 or 16 bits, colour mode greyscale, duotone, RGB or CMYK with at least that mode's colour channels, width and height 1 to 30000, compression 0 to 3, and enough bytes for the image data: raw data needs width x bytes per sample x height x channels, RLE needs its row count table and the sum of the row counts, zip needs at least one byte (its length is not known without inflating). `header_size` is `check(..).ok()`, and `assets::make` uses `check` for PSD files so the refusal says why ("NAME: cannot read this PSD file: the file is cut short"). The place gun shows that text as a toast (frontend log). Checked: `formdesign-engine/tests/psd_files.rs` (6 tests: whole raw, RLE, 16-bit grey and CMYK with alpha place at their header size; a truncated 30000 x 30000 raw and RLE file, a missing byte, a missing RLE row, a short header and missing sections are "cut short"; PSB and version 3 refused by name; 0 and 57 channels, 1 and 32 bits, bitmap, indexed, multichannel, Lab, RGB in one channel, width 0 and 30001, height 30001 and compression 4 refused; file.place into a frame refuses the damaged file and takes a whole one); 5 of the 6 fail on 0.85.5 (the whole-file test passes there too).

## v0.85.5 · IDML stroke tint and image resolution (2026-11-10)

- refers-to: `formdesign-interchange/src/idml/read.rs` build_item; `formdesign-interchange/src/idml/write.rs` W::item (ItemKind::Graphic)
- kind: fix
- logged: v0.85.5 · 2026-11-10

`common` writes `StrokeTint` from the same paint_ref as `FillTint`, but build_item only applied `FillTint`; a swatch stroke now takes `StrokeTint / 100` the same way. The `<Image>` element had no resolution, so the reader's `EffectivePpi`/`ActualPpi` lookup fell back to 72 and set `pixels` to the point size; the writer now adds `ActualPpi="px py"` from `asset.ppi` for images (not PDFs). Still open: a direct gradient that is not a swatch is written by `Colors::paint_ref` as `Swatch/None`, so the fill is lost; writing it needs an unnamed `<Gradient>` resource with its stops and a matching read. Checked: `cargo check -p formdesign-interchange`.

## v0.85.5 · HTML entities and intraword underscores on import (2026-11-10)

- refers-to: `formdesign-interchange/src/text.rs` entity, markdown
- kind: fix
- logged: v0.85.5 · 2026-11-10

entity was a chain of six `replace` calls, so `&rsquo;`, `&mdash;`, `&#8217;` and the like stayed literal in placed HTML (and in XLSX text, which also goes through it). It now scans once: `&#N;` and `&#xH;` become their code point, a short list of common named entities is mapped, and anything else (or an `&` with no `;` within 12 bytes) is kept as written; `&amp;lt;` still gives `&lt;`. markdown toggled italic at every `_`; a single `_` with a letter or digit on both sides is now text. Checked: `cargo check -p formdesign-interchange`; a scratch program outside the repo calling `text::html` and `text::markdown` on the reported cases.

## v0.85.5 · IDML link paths decoded as UTF-8 (2026-11-10)

- refers-to: `formdesign-interchange/src/idml/read.rs` uri_path
- kind: fix
- logged: v0.85.5 · 2026-11-10

uri_path pushed each percent-decoded byte as a `char`, so `caf%C3%A9.jpg` became `cafÃ©.jpg` (missing link, garbled asset name), and `&p[i + 1..i + 3]` panicked when a multi-byte character followed `%`, which failed the whole open. It now collects bytes, decodes `%` only before two ASCII hex digits (so the slice is always on a char boundary), and returns `String::from_utf8_lossy`. Checked: `cargo check -p formdesign-interchange`.

## v0.85.5 · font names filtered in export CSS (2026-11-10)

- refers-to: `formdesign-interchange/src/publish.rs` css (used by html and epub)
- kind: fix
- logged: v0.85.5 · 2026-11-10

css formatted `cp.font` straight into `font-family:"{}"` inside the export's `<style>`, so a paragraph style font from an imported IDML could close the string and the element and add a live `<script>`. The name now drops `<`, `>`, `"`, backslash and control characters; without a quote or backslash it cannot leave its CSS string, and without `<` it cannot end the style element. Checked: `cargo check -p formdesign-interchange`.

## v0.85.5 · PSD formats and sizes checked before decoding (2026-11-10)

- refers-to: `formdesign-render/src/psd.rs` Psd::decode, decode
- kind: fix
- logged: v0.85.5 · 2026-11-10

Psd::decode read depth 32 (and 1) with one byte per sample, and the placing path showed indexed (2), multichannel (7) and Lab (9) files as grey or RGB noise. It also sized `counts` and `plane` from header and layer values before reading data, so a layer rect of 0..2^31 or 65,535 channels asked for multi-GB or overflowing capacity. Psd::decode now returns None unless depth is 8 or 16 and 1 to 56 channels, computes `row * h * chans` with checked multiplication, and for RLE refuses a size more than 64 times the body (PackBits never expands better than 128 bytes from 2); `counts` starts empty. The public `decode` used for placing refuses modes other than greyscale, RGB, CMYK and duotone. Checked: `cargo check -p formdesign-render`.

## v0.85.5 · raster scale from the determinant (2026-11-10)

- refers-to: `formdesign-render/src/raster.rs` paint (Brush::Radial), draw_ops Op::Glyphs stroke
- kind: fix
- logged: v0.85.5 · 2026-11-10

paint scaled a radial gradient's radius by `|dev[0]|`, which is 0 under a 90 or 270 degree spread rotation (canvas.rs puts the rotation in the placed transform), so the radius became about 1e-6 of itself. Glyph strokes used `wgt * s`, the view scale only, while pdf.rs strokes inside `op.xf`, so a frame scaled 300% showed a thinner outline in raster. The radius now uses `sqrt(|a d - b c|)` of `dev`, and the stroke `wgt * px_size / size`, which is `wgt * s * sqrt(|det g.xf|)`. Checked: `cargo check -p formdesign-render`; [0, 1, -1, 0] gives 1 and a uniform scale of 2 gives 2.

## v0.85.5 · Separations preview leaves soft masks alone (2026-11-10)

- refers-to: `formdesign-render/src/raster.rs` draw_ops, Op::PushMask
- kind: fix
- logged: v0.85.5 · 2026-11-10

The mask's inner ops were drawn with the caller's `env`, so with `plate` set, plate_brush turned the mask's luminance greys into the plate's density (0 on C, M, Y and spot plates, so white): masks became opaque and feathers, drop shadow fades and opacity masks vanished on those plates. The PushMask arm now draws its content with a DrawEnv copied field by field with `plate: None`, matching sep.rs plate_ops, which leaves masks to the PDF. Checked: `cargo check -p formdesign-render`.

## v0.85.5 · placed PDF renders bounded per asset (2026-11-10)

- refers-to: `formdesign-render/src/images.rs` Images::get, Images::pixmap
- kind: fix
- logged: v0.85.5 · 2026-11-10

Both caches were keyed on (asset, quarter-step scale bucket up to 64) with no eviction, so every zoom step over a placed PDF kept a full-page render (up to 8,000 px on the long side) in `cache` and its premultiplied copy in `pix` until `forget`. Before inserting a PDF bucket, each cache now drops the asset's other buckets except the largest one present, so an asset holds at most two renders per cache (the largest, which export and deep zoom reuse, and the newest). Raster images keep their single bucket 0. Checked: `cargo check -p formdesign-render`; memory was not measured.

## v0.85.5 · font fallback probes the character map in place (2026-11-10)

- refers-to: `formdesign-text/src/fonts.rs` FontBook::fallback
- kind: fix
- logged: v0.85.5 · 2026-11-10

For a character no fallback family covers, fallback called `open` on up to 4,000 database faces; `open` copies the face's whole source file (`d.to_vec()`, once per index of a collection) and keeps every opened face in `faces` for the life of the process. Each candidate is now probed under `db.with_face_data` with `FontRef::from_index(d, i)` and `charmap().map(c)`, without a copy, and only a face whose cmap has the character is opened and checked with `covers`. The negative result is still cached in `fallback_for`. Checked: `cargo check -p formdesign-text`; memory was not measured.

## v0.85.5 · drop cap letters out of the first line's measure (2026-11-10)

- refers-to: `formdesign-text/src/compose.rs` trim_front and its call in compose
- kind: fix
- logged: v0.85.5 · 2026-11-10

`geom` already takes the drop cap width off the first `drop_lines` lines, but trim_front only moved the first word's mark past the dropped letters and kept its Box width, so breaking and build_line's justification ratio counted those letters twice (first lines broke early; justified first lines ended short). A word cut by the drop cap now gets `Box { w: sh.width(upto..b) }`. Words and Space marks wholly between the drop cap's start (`input.prefix`) and its end become zero-width at `(upto, upto)`, so build_line's `start` (the minimum mark start, and after_drop's first word) is the drop cap end and a space inside the drop cap is not drawn again. List prefix marks before `input.prefix` keep their old handling. Checked: `cargo check -p formdesign-text`.

## v0.85.5 · No Break inside the run (2026-11-10)

- refers-to: `formdesign-text/src/compose.rs` prepare
- kind: fix
- logged: v0.85.5 · 2026-11-10

The retain test kept any opportunity whose previous character was a space, including a space inside the No Break run, so the break after "New " in a No Break "New York" survived; hyphenation points were added regardless of `no_break`. `inside_no_break(i)` is true when the segment at `i` and the segment at the previous character are both No Break; opportunities and hyphenation points for which it is true are dropped, so breaks at either edge of the run stay. Checked: `cargo check -p formdesign-text`.

## v0.85.5 · widow cut takes back its footnotes (2026-11-10)

- refers-to: `formdesign-text/src/flow.rs` Flower::place_para
- kind: fix
- logged: v0.85.5 · 2026-11-10

The widow branch truncated `out.lines` and `out.anchors` but left the cut lines' footnotes in `out.notes` and their height in `note_height`; the lines were composed again in the next column and `place_note` placed the same ordinal again, so it printed twice and the first column kept its space. place_para now keeps `note_added`, the heights each placed line added (pushed beside `anchor_marks`), and the widow cut pops those notes in reverse, restores `note_cols` tops and subtracts the heights from each line's own `note_key`, as the `has_note` overflow branch does. Checked: `cargo check -p formdesign-text`.

## v0.85.5 · raster text brushes in the run's space (2026-11-10)

- refers-to: `formdesign-render/src/raster.rs` draw_ops, Op::Glyphs
- kind: fix
- logged: v0.85.5 · 2026-11-10

scene.rs run_fill makes a text gradient over `Rect(r.x0, -size, r.x1, 0)` in line space (the space of `GlyphOp.xf`), but raster painted it with `paint(brush, dev)` while the glyph paths go through `dev * glyph_xf`, so for any frame away from the page origin the ramp missed the text and it showed one end colour. When `per_glyph` is None the fill and stroke brushes are now painted with `dev * g.xf`; text on a path keeps `dev`. Still open: pdf.rs draw_glyphs uses the brush inside `op.xf * translate(x0) * scale(hscale, vscale) * skew`, so PDF gradients on text are shifted by the line's start x and scaled; underline, strike and kenten gradients are built in line space but drawn with page-space brushes. Both need the brush mapped through an affine that is not conformal under skew and non-uniform scale, which a point transform of the gradient ends does not give. Checked: `cargo check -p formdesign-render`.

## v0.85.5 · RTF code page and Unicode fallback (2026-11-10)

- refers-to: `formdesign-interchange/src/text.rs` rtf
- kind: fix
- logged: v0.85.5 · 2026-11-10

`\'xx` was pushed as the Latin-1 character, so cp1252 quotes and dashes (0x80 to 0x9F) became C1 controls; `uc_skip.max(1)` overrode an explicit `\uc0` and ate the next character; the fallback after `\u` was skipped by raw characters, leaving the tail of a `\'80` in the text. Bytes 0x80 to 0x9F now go through the cp1252 table while `\ansicpg` is 1252 (the default; the five unassigned bytes stay as they are), `uc_skip` starts at 1 and is used as given, and the skip counts `\'xx`, a control word with its number and delimiter space, or a control symbol as one character and stops at `{` or `}`. Checked: a scratch program outside the repo calling `text::rtf` on the three reported cases, a two-character fallback that is a control word, and `\ansicpg1251` (unchanged).

## v0.85.5 · IDML OverrideList read back (2026-11-10)

- refers-to: `formdesign-interchange/src/idml/read.rs` Ctx, build_item, read (spread pages)
- kind: fix
- logged: v0.85.5 · 2026-11-10

write.rs puts `page.detached` in each `<Page OverrideList>`, but the reader never read it, so pages overridden with Override All Parent Page Items reopened with an empty `detached` list and drew the parent item under its local copy. `Ctx.item_ids` now maps each item's IDML `Self` to its new ItemId as build_item inserts it (parent spreads are built before page spreads), and each page's `detached` is filled from the mapped OverrideList ids; unknown ids are skipped. Checked: `cargo check -p formdesign-interchange`.

## v0.85.5 · IDML language names (2026-11-10)

- refers-to: `formdesign-interchange/src/idml/write.rs` char_attrs; `formdesign-interchange/src/idml/read.rs` lang
- kind: fix
- logged: v0.85.5 · 2026-11-10

The model stores BCP-47 tags; char_attrs wrote them as `AppliedLanguage="$ID/de-DE"`, and `read::lang` maps only IDML names, defaulting to en-US, so a round trip reset every language and reflowed hyphenated text. char_attrs now writes the inverse of `read::lang` for the fifteen mapped tags (empty is `[No Language]`), and other tags as they are; `lang` returns a value of at most 16 characters with a hyphen and no space unchanged before the en-US default. Checked: `cargo check -p formdesign-interchange`.

## v0.85.5 · forced line breaks in IDML export (2026-11-10)

- refers-to: `formdesign-interchange/src/idml/write.rs` W::para
- kind: fix
- logged: v0.85.5 · 2026-11-10

W::para split text segments on U+2028 and wrote `<Br/>` between the parts; `<Br/>` is a paragraph return in IDML and in read.rs, so every soft return became a new paragraph on reopening. The segment is now written whole in one `<Content>`; `esc` already keeps U+2028, and the reader keeps it (and turns a raw newline in `<Content>` into U+2028). Checked: `cargo check -p formdesign-interchange`.

## v0.85.5 · bounded table import (2026-11-10)

- refers-to: `formdesign-interchange/src/idml/read.rs` table_of; `formdesign-interchange/src/text.rs` table_of, xlsx col_of and cell write
- kind: fix
- logged: v0.85.5 · 2026-11-10

Table sizes came straight from the file and gaps were found with `Table::cell`, a linear scan: a 3,000 by 3,000 IDML table with no `<Cell>` never finished, `r="ZZZZZZ1"` in an .xlsx resized a row to about 321 million strings and aborted the core, and text tables wrote each cell through `cell_mut` (quadratic). IDML now keeps at most 1,000 `<Column>` and 100,000 cells' worth of `<Row>`, skips `<Cell>` elements outside the grid (they would also index `col_x` past its end in the flow), and pushes filler cells from a `rows * cols` coverage mask with saturating span ends. Text tables keep at most 1,000,000 cells and write `cells[r * cols + k]` (Table::new lays cells out row-major). XLSX skips cells past column XFD (16,383) and col_of saturates. Checked: `cargo check -p formdesign-interchange`.

## v0.85.5 · size limit on zipped XML parts (2026-11-10)

- refers-to: `formdesign-interchange/src/idml/read.rs` read; `formdesign-interchange/src/text.rs` docx and xlsx `read` closures
- kind: fix
- logged: v0.85.5 · 2026-11-10

`read_to_string` inflated each entry with no limit, and the IDML reader read every `.xml` entry, referenced or not, so a 4 GB entry of zeros (about 4 MB deflated) made the core abort on a failed allocation. Each XML part is now refused when `size()` is over 64 MB and read through `take(cap + 1)`, refused if more than the cap arrives; IDML also stops past 512 MB of XML in total and names the part. In DOCX and XLSX an oversized part reads as missing. Checked: `cargo check -p formdesign-interchange`.

## v0.85.5 · XML nesting depth limit (2026-11-10)

- refers-to: `formdesign-interchange/src/idml/dom.rs` parse
- kind: fix
- logged: v0.85.5 · 2026-11-10

parse builds the tree with an explicit stack, but `El` clone, drop, `find`, `find_all` and `text` recurse per level, so 100,000 nested elements (a few KB deflated) overflowed the core's stack and aborted the process (SIGABRT, not a panic, so proto.rs could not catch it). parse now returns `Err("XML nested too deeply")` when a start tag would open a 513th level; no real IDML, DOCX or XLSX part comes near that. Checked: `cargo check -p formdesign-interchange`.

## v0.85.5 · IDML links read only as regular image files (2026-11-10)

- refers-to: `formdesign-interchange/src/idml/read.rs` build_item, read_link
- kind: fix
- logged: v0.85.5 · 2026-11-10

build_item ran `std::fs::read` on any `LinkResourceURI` of a frame without `<Contents>`: `/dev/zero` grew the core until it was killed, a FIFO hung it, a private file became the asset's data (mime from the extension, so HTML, EPUB and IDML export embedded it), and a UNC path on Windows made the OS authenticate to that host. read_link refuses paths starting with `\\` or `//` before touching the file system, needs `metadata().is_file()` and at most 256 MB, reads the first 12 bytes and keeps the file only for a PNG, JPEG, GIF, TIFF, WebP, PDF, PSD or EPS signature, then reads the rest through `take`. Anything else is a missing link. Checked: `cargo check -p formdesign-interchange`; a crafted IDML was not opened.

## v0.85.5 · table cell lines placed whole, with their paragraph (2026-11-10)

- refers-to: `formdesign-text/src/flow.rs` Flower::table_row, continued_row, the compose_cell closure in the table placer
- kind: fix
- logged: v0.85.5 · 2026-11-10

table_row and continued_row shifted only glyph runs and marks into the cell, so `carets`, `tabs`, `objects` and `left` stayed frame-relative at 0: celltext.rs hit-tests and draws the caret from `line.carets`, so clicks and the caret in every cell were wrong, and scene.rs drew tab leaders from x 0. compose_cell flattened all of a cell's paragraphs and every PlacedLine said `para: 0`, so a cell's later paragraphs had no caret line and borrowed paragraph 0's text ranges. Both now use `offset_line`, and compose_cell returns `(paragraph index, Line)` pairs that table_row writes into `PlacedLine.para`. Not changed: scene.rs still gives cell lines `Para::text()` rather than the built text, so a list prefix in a cell shifts that paragraph's text ranges. Checked: `cargo check -p formdesign-text -p formdesign-render`.

## v0.85.5 · paragraph position map after markers, variables and footnote numbers (2026-11-10)

- refers-to: `formdesign-text/src/para.rs` build_with; `formdesign-text/src/flow.rs` Flow::story_pos
- kind: fix
- logged: v0.85.5 · 2026-11-10

`Built::chars` is indexed by story character, and a marker, variable, cross-reference or footnote number is one story character however many characters it shows. build_with pushed one entry per shown character, so every later character mapped `count - 1` positions too far (page number 10 or later, any variable, a two-digit footnote): caret, clicks, selection and overset positions all drifted. The four extra-entry loops are gone. Hidden text and Note, Index and Anchor inlines still share a byte with the next character; story_pos now takes the last index of an equal run, so a click there lands after the zero-width inline. Checked: `cargo check -p formdesign-text`.

## v0.84.9 · layout core tests (2026-10-26)

- `formdesign-engine/tests/layout_core.rs` drives a `Session` through the same command ids the backend sends (`file.new`, `frame.create`, `frame.thread`, `frame.unthread`, `story.get`) with the core's bundled Source Serif and Source Sans: page geometry for Letter, A4 and Tabloid, facing spreads, custom sizes, overset detection, text threaded across frames on two pages with no line repeated or skipped (a line ends before its break space, so the next line may start one byte later), unthread and undo. `native_files.rs` checks the `.fdes` round trip (save, load, save is byte-identical and the loaded document serializes equal), `file.saveAs` and `file.open` keeping the thread, and the IDML package (mimetype first, `designmap.xml` listing every spread and story, reopening with the same pages and text). Run with `cargo test --release --locked -p formdesign-engine`, which shares the release build `install-core` makes.

## v0.84.4 · hypher without Slovak (2026-10-23)

- `formdesign-text/Cargo.toml`: hypher's default `full` feature compiles every pattern file into the core, and `patterns/hyph-sk.tex` at v0.1.8 is GPL-2.0-or-later (read from the file's own licence block, cloned at the tag). The dependency now turns default features off and lists `alloc` and the other 47 languages, so the Slovak trie is not linked; `Lang::from_iso("sk")` returns None and Slovak text is simply not hyphenated. Every other pattern is MIT, LPPL, BSD, the Unlicense, a free-use grant, or (Hungarian) MPL-1.1 among three options; NOTICE.md lists them per language. Checked: `cargo build -p formdesign-text` passes and `cargo tree -e features -i hypher --workspace` shows no `slovak` feature.

## Org-navi-map

```
native/
├── Cargo.toml                    workspace of FormDesign's own crates; no git dependencies
├── Cargo.lock                    resolved dependency graph (committed: a binary crate)
├── HASHOUT_LOG.md                this log
└── formdesign-core/
    ├── Cargo.toml                the binary crate, over formdesign-engine
    ├── fonts/                    Source Serif 4, Source Sans 3, Inter, JetBrains Mono (OFL), embedded at build
    ├── dict/                     the SCOWL en_US Hunspell dictionary and its notice, embedded at build
    └── src/
        ├── main.rs               flags (--version, --selfcheck), font loading, serve
        ├── proto.rs              JSON-lines framing, length-prefixed binary replies, stderr logger
        ├── core.rs               method dispatch, revision tracking, batches, documents, fonts, object styles
        ├── damage.rs             repaint rects from the items and stories a call changed
        ├── textloc.rs            story, table cell and footnote text addressing; line spans on the canvas
        ├── slots.rs              frames labelled slot:NAME or flow:NAME
        ├── find.rs               findChange: text, GREP, glyph and object find and change
        ├── spell.rs              spelling marks, checks and suggestions in each text's language
        ├── preflight.rs          preflight with profile checks
        ├── thumb.rs              snippetThumb: a library item rendered on its own as a PNG
        └── web.rs                web and web.asset: the document as structured content for website export
└── formdesign-model/             FormDesign's own document model (engine phase E1)
    ├── Cargo.toml
    └── src/
        ├── lib.rs                module list, re-exports, ModelError
        ├── ids.rs                typed u64 ids for items, stories, assets, layers, pages, spreads, parents
        ├── geom.rs               edges, rect helpers, units and page size names
        ├── attrs.rs              the attribute key registry, validation, the resolve stack, CharProps and ParaProps
        ├── color.rs              colours, gradients, swatches, paints
        ├── style.rs              named paragraph, character, object, table and cell styles
        ├── story.rs              paragraph-major stories of text and inline segments
        ├── item.rs               shapes, strokes, text frames, graphics, groups, states, wrap; assets
        ├── page.rs               pages, spreads, parents, sections, layers
        ├── doc.rs                the document arena, spread arrangement, lookups and checks
        └── format.rs             the .fdes zip: mimetype, doc.json, assets/<id>
└── formdesign-text/              FormDesign's own text engine (phase E2)
    ├── Cargo.toml
    └── src/
        ├── lib.rs                module list and re-exports
        ├── fonts.rs              FontBook: system and folder fonts, family and style matching, fallback per character
        ├── shape.rs              OpenType shaping of one run through harfrust
        ├── lang.rs               language names to BCP 47 tags and hyphenation languages
        ├── kp.rs                 the Knuth and Plass total-fit line breaker and a first-fit breaker
        ├── compose.rs            a paragraph: shaping, breaking, justification, tabs, drop caps, bidi, carets
        ├── para.rs               a story paragraph into composer input: styles, lists, nested and GREP styles, inlines
        ├── flow.rs               a story through threaded frames: columns, span and split, wrap, keeps, widows, notes, tables, carets
        ├── region.rs             path geometry for wrap and shaped frames: spans per band, arc length
        ├── onpath.rs             type on a path: one composed line placed glyph by glyph along a path
        └── layout.rs             a document's stories laid out: frame specs, wrap exclusions, markers and variables
└── formdesign-render/            FormDesign's own output (phase E3)
    ├── Cargo.toml
    └── src/
        ├── lib.rs                Renderer: fonts, outline and image caches; page PNG and PDF entry points
        ├── scene.rs              a page as drawing operations: parents, layers, items, text, decorations, links
        ├── outline.rs            glyph outlines as paths, cached per face and glyph
        ├── images.rs             placed images decoded and placed PDFs rasterised, cached per asset and scale
        ├── raster.rs             the operations drawn with vello_cpu; PNG and JPEG encoding
        ├── view.rs               canvas tiles: placed spreads drawn into one view at any zoom
        └── pdf.rs                the operations written with krilla: embedded subset fonts, CMYK, images, placed PDFs, links
└── formdesign-interchange/       file formats in and out (phase E4)
    ├── Cargo.toml
    └── src/
        ├── lib.rs                module list
        ├── text.rs               text import: tagged text, plain, Markdown, HTML, RTF, Word, CSV
        ├── publish.rs            HTML page and EPUB (reflowable or fixed layout) from the document
        └── idml/
            ├── mod.rs            IDML constants, base64
            ├── dom.rs            a small XML tree over quick-xml for the reader
            ├── read.rs           IDML package to a document: preferences, swatches, styles, parents, spreads, stories
            └── write.rs          a document to an IDML package
└── formdesign-engine/            the session, commands, tools and canvas views (phase E4)
    ├── Cargo.toml
    └── src/
        ├── lib.rs                module list, EngineError
        ├── session.rs            open documents, selection, undo history, batches with $N references, state and commands JSON
        ├── registry.rs           command specs (id, label, menu, shortcut, parameter summary, needs) and the builder
        ├── args.rs               parameter readers whose errors say "missing `name`"
        ├── target.rs             ids or the selection; text targets; UTF-8 byte offsets to story positions
        ├── wire.rs               window attribute keys to model keys and back; swatch and style display names; colours
        ├── walk.rs               every paragraph of a document, nested in footnotes and table cells
        ├── assets.rs             placed files: type, pixel size, resolution, modification time
        ├── ops.rs                item operations shared by commands: add, transform, duplicate, arrange, group, thread
        ├── canvas.rs             spreads stacked on the canvas, page rects, hit slots
        ├── view.rs               layout JSON, tiles and page images for the window
        ├── input.rs              pointer, key, text, cursor, tool and tools entry points; key routing; shortcut parsing
        ├── overlays.rs           guides, margins, columns, bleed, baseline grid, frame edges, selection, text and tool feedback
        ├── transplant.rs         copying items and paragraphs between documents with what they depend on
        ├── tools/                the toolbox: one gesture at a time over the session
        │   ├── mod.rs            tool list and shortcuts, gestures, live preview and commit, dispatch by tool
        │   ├── geo.rs            hit testing, handles, anchors, snapping, page and column geometry
        │   ├── select.rs         Selection, Direct Selection, Free Transform, Rotate, Scale, Shear; nudges
        │   ├── draw.rs           frames and shapes, line, pen, pencil, smooth, erase, anchor tools, scissors
        │   ├── text.rs           Type, Type on a Path; caret movement and editing keys
        │   └── misc.rs           eyedropper, colour theme, measure, gradient, note, page, gap, content conveyor, place gun
        └── cmd/                  the command catalogue, one file per area
            ├── mod.rs            registry assembly
            ├── edit.rs           undo, redo, selection, script.run
            ├── object.rs         frames, objects, transforms, states, media, buttons, form fields, threading
            ├── text.rs           typing, stories, character and paragraph formatting, paragraph, character and object styles
            ├── layout.rs         inspect, preferences, document setup, pages, parents, sections, guides, layers, transitions
            ├── file.rs           new, open, save, place, exports, booklet, package, recovery
            ├── swatch.rs         swatches, colour conversion and profiles, links, preflight, snippets
            ├── review.rs         track changes, conditions, notes, user dictionary, hyphenation exceptions
            ├── table.rs          tables, rows, columns, cells, table and cell styles
            ├── find.rs           find and change in text and objects
            ├── xml.rs            tags, structure, DTD, XML export and import
            ├── book.rs           books: chapters, numbering, synchronised styles, one PDF
            ├── clip.rs           copy, cut, paste, paste in place, paste into, step and repeat
            ├── guides.rs         guide list, delete, move, lock and colour; Create Guides
            ├── paths.rs          join, open, close, reverse, compound paths, Convert Shape
            ├── refs.rs           hyperlinks, bookmarks, text variables, footnotes, alt text, captions, placeholder text, rotate spread
            ├── generate.rs       table of contents, index, text anchors and cross-references, data merge
            └── art.rs            Pathfinder, QR codes, Create Outlines, anchored objects
```

---

## Table of contents

- [Cargo.toml](#cargo)
- [formdesign-core/src/main.rs](#main)
- [formdesign-core/src/proto.rs](#proto)
- [formdesign-core/src/core.rs](#core)
- [formdesign-core/src/damage.rs](#damage)
- [formdesign-core/src/textloc.rs](#textloc)
- [formdesign-core/src/find.rs](#find)
- [formdesign-core/src/spell.rs](#spell)
- [formdesign-core/src/preflight.rs](#preflight)
- [formdesign-core/src/thumb.rs](#thumb)
- [formdesign-core/src/web.rs](#web)
- [formdesign-model](#model)
- [formdesign-text](#text)
- [formdesign-render](#render)
- [formdesign-interchange](#interchange)
- [formdesign-gpu](#gpu)
- [formdesign-engine](#engine)

---

## formdesign-engine/src/cmd/art.rs, trace.rs, tools/mod.rs · names of FormDesign's own (v0.84.2) {#own-names}

- kind: rationale · logged: v0.84.2 · 2026-10-23
- The labels, undo names, menus and messages of the fill-by-region commands, the region merge, the image tracer and the image expander used another application's feature names. They are now Fill Regions (with Make, Expand, Release and the Bucket), Shape Crafter (with its tool), Trace Image and AI Expand, the names the family IP plan approved on 2026-10-23. Command ids (`path.livePaint*`, `path.shapeBuilder`, `object.imageTrace`, `ui.ai.expandImage`), the tool id `shapeBuilder` and its icon keep their names, so documents, shortcuts and agent calls are unchanged.
- Translations: the 12 English keys were renamed in place in `keys.json` and written new for the 23 tables (CSV per language through `./formdesign i18n import`); the old rows went with the new `i18n prune OLD.json`, which removes only the listed keys because some live strings (`PDF...`, `IDML...`, `Starts in`) have rows but are not collected into `keys.json`. The two variant tables lost their old Shape Builder overrides and now follow their base language. `keys.json` was not re-collected: `i18n keys` would also add about 20 strings no table has yet, which is separate work.

## Cargo.toml {#cargo}

### Cargo.toml · workspace.dependencies
- refers-to: native/Cargo.toml :: [workspace.dependencies]
- kind: rationale
- logged: v0.17.0 · 2026-10-10

Every crate the core builds on is FormDesign's own and lives in this workspace; nothing is fetched from git, so a build needs only the crates.io registry (or `cargo vendor` for an offline tree). The release profile uses thin LTO and 16 codegen units; dependencies build at opt-level 2 in dev so a debug core stays usable. Beyond the workspace crates the core takes fancy-regex (MIT, GREP) and spellbook (MPL-2.0, Hunspell spelling, used unmodified so the MPL's file-level terms ask nothing of FormDesign's own files).

---

## formdesign-core/src/main.rs {#main}

### main.rs · main
- refers-to: native/formdesign-core/src/main.rs :: main
- kind: explainer
- logged: v0.1.0 · 2026-10-07

`--version` prints the crate version and exits before the logger or the font scan start (the doctor and the installers call it). `--selfcheck` makes a Letter document, a text frame and a page render, and exits 0 when all three work; the desktop freeze step runs it on the copied sidecar. Fonts load before serving: the four embedded families first (the templates' fallback roles name them, so they must exist without an install step), then `FORMDESIGN_FONT_DIRS`, then the system fonts unless `FORMDESIGN_SYSTEM_FONTS=0`. Otherwise the core serves JSON lines on standard input and output until standard input closes.

---

## formdesign-core/src/proto.rs {#proto}

### proto.rs · serve
- refers-to: native/formdesign-core/src/proto.rs :: serve
- kind: explainer
- logged: v0.1.0 · 2026-10-07

One request per line: `{"id", "method", "params"}`. One reply line per request: `{"id", "ok", "result" | "error", "rev", "selRev", "changed", "damage"?, "requests"?}`. A reply with a binary payload carries `"bin": N` and the N raw bytes follow the newline immediately (tiles as premultiplied RGBA, page images as PNG or JPEG, serialized documents). Standard output carries only protocol; the logger writes warnings and errors to standard error, which the engine service forwards to its own log. A panic in a method becomes an error reply instead of a dead process (`catch_unwind`).

---

## formdesign-core/src/core.rs {#core}

### core.rs · settle
- refers-to: native/formdesign-core/src/core.rs :: Core::settle
- kind: explainer
- logged: v0.1.0 · 2026-10-07

After every method the core compares (active document uid, document Arc pointer, document revision) with what it saw last. A difference bumps `rev` and asks `damage.rs` for the rectangles to repaint, mapped from spread to canvas coordinates: a list the window repaints, or `null` for everything. `selRev` moves when the document, the tool, the selection or the engine's own selection counter changes, so the window refreshes overlays without re-rendering pixels. UI requests the engine queued (dialogs, file pickers, view changes) ride out in the reply's `requests`. The canvas methods (`layout`, `tiles`, `page.png`, `overlays`, `pointer`, `key`, `text`, `cursor`, `tool`, `tools`) are answered by formdesign-engine's `view` and `input` modules; the core adds only the protocol around them.

### core.rs · call restores the document after a panic
- refers-to: native/formdesign-core/src/core.rs :: Core::call
- kind: fix
- logged: v0.85.5 · 2026-11-10

The only panic boundary was `serve`'s `catch_unwind` around `call`, whose message promised a rollback that never happened: commands edit the live document, `Session::execute` restores it only on an `Err`, so a panic after the first edit left a half-applied document with no undo entry, and `call` skipped clearing the turn and `settle`, so that reply's `rev`, `changed` and `damage` were stale. `call` now keeps the active document and selection from before the request, catches a panic around `dispatch`, puts both back on the document with the same uid (bumping its revision), answers "`X` failed inside the layout core; the document was restored", and always clears the turn and settles. `serve`'s guard stays as a second line. Checked with `cargo check -p formdesign-core`; no panicking command was driven.

### core.rs · batch
- refers-to: native/formdesign-core/src/core.rs :: Core::batch
- kind: rationale
- logged: v0.17.0 · 2026-10-10

Batches run through formdesign-engine's `Session::batch`: one undo step, `$N` and `$N.field` references, and a failure restores the document and selection from before the batch, with the core adding the suffix the window strips. `atomic: false` runs the steps one by one with the same references and stops at the first failure without rolling back, for callers that want the earlier steps kept. A `script` parameter is accepted when it is a JSON array of steps.

### core.rs · fonts.styles, fonts.face, fonts.data
- refers-to: native/formdesign-core/src/core.rs :: Core::call
- kind: explainer
- logged: v0.7.0 · 2026-10-08

The Glyphs panel draws characters in the document's own fonts, which the window cannot otherwise reach. `fonts.styles` lists a family's styles; `fonts.face` answers the face's character map as JSON (every code point the cmap maps); `fonts.data` answers the font file as binary, served by the engine at `/api/core/font` with a private one-hour cache.

### core.rs · fonts.add invalidates layouts
- refers-to: native/formdesign-core/src/core.rs :: Core::dispatch ("fonts.add")
- kind: fix
- logged: v0.85.5 · 2026-11-10

The engine caches a document's layout and drawing operations by its revision (`DocState::layout`, `DocState::ops`), and `fonts.add` loaded faces into the shared font book without touching any revision, so a document drawn with a fallback face kept the fallback's metrics and glyphs on the canvas and in overset, preflight and export until an unrelated edit. When at least one face is added, every open document's revision now moves on and `prev_doc` is dropped, so the caches rebuild and the reply's damage is `null` (full repaint). Checked with `cargo check -p formdesign-core`; not driven with a missing font.

### core.rs · object_styles
- refers-to: native/formdesign-core/src/core.rs :: Core::object_styles
- kind: explainer
- logged: v0.17.0 · 2026-10-10

With no target it lists the styles (fill, stroke and paragraph style read from the style's own attributes) and the selection's applied styles. `edit` becomes one `style.object.edit`: fill and stroke are turned into the model's paint and stroke values (a stroke patch merges over the style's current stroke, so a weight alone keeps the swatch), `null` clears an attribute, `redefine` copies fill, stroke and text frame options from the first selected item, `to` renames; the engine re-applies the style to every item using it in the same undo step. `delete` is `style.object.delete`, whose items keep their look.

### core.rs · serialize and documents
- refers-to: native/formdesign-core/src/core.rs :: Core::call
- kind: rationale
- logged: v0.17.0 · 2026-10-10

`serialize` answers the active document as formdesign-model's `.fdoc` bytes with the title `<title>.fdoc`; the engine stores them as `document.fdoc` inside `.fdes`. `docs.saved` marks the document clean by pointing its saved copy at the current one, which is what the dirty flag compares. An unknown method answers an error instead of being passed on.

---

## formdesign-core/src/damage.rs {#damage}

### damage.rs · damage
- refers-to: native/formdesign-core/src/damage.rs :: damage
- kind: rationale
- logged: v0.17.0 · 2026-10-10

Items and stories sit behind `Arc`s that clone on write, so an unchanged one is the same pointer in the old and new document and the diff costs one pointer compare per object. A changed item damages its old and new bounds (inflated by its stroke, or by 48 points when it has effects such as a shadow); a changed story damages every frame of it in both documents, and its anchored objects; a change to an item with text wrap reflows every story, so all text frames are damaged. Changes the canvas cannot localise answer `null`: settings, styles, swatches, layers, sections, conditions, variables, document preferences, assets, parents (they show on many pages) and any change of pages or guides. A spread whose item list reordered damages those items.

### damage.rs · frames with running headers and live captions
- refers-to: native/formdesign-core/src/damage.rs :: damage
- kind: fix
- logged: v0.85.5 · 2026-11-10

A Running Header or Live Caption variable shows text from another story (the page's heading) or item (the nearest picture), but its own story and item keep their `Arc`, so editing a heading or moving a picture left the header or caption tiles stale. When a call changed any story or item, `damage` now also adds every story holding a variable whose kind is `runningHeader` or `liveCaption` (top-level paragraphs, not cells or footnotes), so their frames repaint; on a parent page that makes the repaint full, as parent items always do. The scan runs only when something changed and the document defines such a variable (every new document defines Running Header, so it is a scan of the story segments per edit). Cross-references are not tracked here. Checked with `cargo check -p formdesign-core`; not seen in a window.

---

## formdesign-core/src/textloc.rs {#textloc}

### textloc.rs · locations and marker text
- refers-to: native/formdesign-core/src/textloc.rs :: Loc, Sub, marker_text, view, put, locs, spans
- kind: rationale
- logged: v0.17.0 · 2026-10-10

Find and spelling see text as the window does: one character per model position, paragraphs joined by `\n`, and each inline object as the private-use marker the window's codes expect (page numbers U+E000, U+E007, U+E008, section U+E001, column, frame and page breaks U+E002 to U+E004, indent here U+E005, right tab U+E006, footnote U+E009, table U+E00A, anchored object U+E00E, note U+E00F, variable U+E010). Every marker is three bytes in UTF-8, as the model's own object character is, so byte offsets agree with the story text the window gets from `story.get`. A location is a story, or a table cell (addressed by the table's position in the story, row and column) or the n-th footnote of it; `view` copies that text into a standalone story so the model's editing methods work on cells and footnotes too, and `put` writes the paragraphs back. `spans` turns a character range into per-line segments in canvas space from the composed flow (line carets, baseline, ascent, descent), for match rects and spelling marks.

### textloc.rs · index markers have their own character
- refers-to: native/formdesign-core/src/textloc.rs :: marker_char; find.rs :: special
- kind: fix
- logged: v0.85.5 · 2026-11-10

`find.rs` searches `^I` / `~I` as U+E00D, but `marker_char` wrote index markers as U+E010 together with variables, anchors and cross-references, so an index-marker search never matched. Index markers are now U+E00D; the others keep U+E010. U+E00D is inside the structural range U+E009 to U+E010, so the replace and write guards still hold, and it is three bytes like every marker. Checked with `cargo check -p formdesign-core`; not driven.

---

## formdesign-core/src/find.rs {#find}

### find.rs · patterns
- refers-to: native/formdesign-core/src/find.rs :: text_pattern, grep_pattern, expand, special
- kind: explainer
- logged: v0.9.0 · 2026-10-08

Text mode escapes everything except the `^` codes, which become characters or wildcard classes; GREP mode passes the expression through but translates the `\r` (return, the story's `\n`), `\n` (forced line break, U+2028), `\h`, `\v`, `\l`, `\u`, `\<`, `\>` and `~` codes, inside or outside a character class. Story markers are the private-use characters of textloc.rs. Nonbreaking spaces swap between the modes (`^s` and `~S` are both U+00A0). The change string expands `$0` to `$9` in GREP and the same codes in both modes, and never writes a structural marker (U+E009 to U+E010), because inserting one without its footnote, table or anchor would break the story. fancy-regex (MIT) is used because the GREP syntax has lookbehind, lookahead and backreferences.

### find.rs · targets and hits
- refers-to: native/formdesign-core/src/find.rs :: places, targets, hits, fmt_ok
- kind: explainer
- logged: v0.9.0 · 2026-10-08

Stories are taken in reading order (spread, then the first frame's top and left), each followed by its table cells (row by row) and footnotes, all addressed through textloc.rs (a cell is sent as `cell: {table, row, col}` with `table` the table's position in the story, a footnote as `note: n`). Parent-page, hidden and locked stories are left out unless included; locked ones are found but never changed. A hit must have the find format at its start, at every segment boundary and at every paragraph start inside it; the format's character keys go through the window-to-model attribute mapping (so an unknown attribute is an error) and compare against the resolved style stack (paragraph style chain, paragraph overrides, character style chain, run overrides); paint values compare as paints, numbers within a thousandth. An empty pattern with a format finds maximal runs within each paragraph. Empty regex matches are skipped.

### find.rs · ops
- refers-to: native/formdesign-core/src/find.rs :: run, next, change_current, change_all, apply
- kind: rationale
- logged: v0.9.0 · 2026-10-08

`next` starts after the selection when it lies in a target, goes to the end, then round once to just before where it started, and selects the hit without bumping the document revision (a selection is not an edit). `change` acts only when the selection is exactly a match, so a stale selection never rewrites the wrong text. Edits are applied back to front within each text location so earlier offsets stay valid, in one undo step (`Session::edit_now`); cell and footnote text is edited as a standalone story and written back into its table or footnote. A selection set by `next` or `select` on a cell or footnote hit covers the anchor character in the story, because the engine's text selection addresses stories only. Replacing text across a structural marker is refused and counted as skipped rather than deleting the footnote or table with it. The match rect for scrolling is the union of the line quads in canvas space, or the anchor character's for cells and footnotes.

### find.rs · Change All edits a story's cells and footnotes before its main text
- refers-to: native/formdesign-core/src/find.rs :: apply
- kind: fix
- logged: v0.85.5 · 2026-11-10

`apply` sorted a story's main text first. A cell is addressed by its table's character position in the main story, captured before any edit, so a replacement before the table that changed the text's length left the cell hits pointing at a position with no table: they were skipped silently and the count came out low, or the change went into another table that now sat there (trigger: "cat" in the body above a table and in a cell, Change All to "kitten"). The main text now ranks after the cells and footnotes (`(3, ..)` instead of `(0, ..)`), so those edits run while their addresses still hold and the main text, edited last from the end backwards, moves nothing still in use. Checked with `cargo check -p formdesign-core`; not driven.

---

## formdesign-core/src/spell.rs {#spell}

### spell.rs · marks
- refers-to: native/formdesign-core/src/spell.rs :: found, marks
- kind: explainer
- logged: v0.9.0 · 2026-10-08

Misspellings are computed per story and cached in a static keyed by (document uid, document Arc pointer, revision), so the window's frequent overlay fetches cost nothing until the text changes. Marks are line segments a little below the baseline from textloc.rs's spans, in canvas space, only for stories with a frame overlapping the requested rect.

### spell.rs · suggest
- refers-to: native/formdesign-core/src/spell.rs :: suggest, rank, distance
- kind: rationale
- logged: v0.9.0 · 2026-10-08

Hunspell's suggestions come in its own order ("rivr" put "riv" before "river"). They are re-ranked by optimal string alignment distance with accents folded (a swapped pair is one edit, so "teh" ranks "the" first), then by whether the typed letters appear in order in the suggestion (a dropped letter is the commonest typo), then Hunspell's order. For US English, capitals follow the word: all caps stay all caps, a capitalised word gets capitalised suggestions.

### spell.rs · other languages
- refers-to: native/formdesign-core/src/spell.rs :: LANGS, files, dictionary, misses, check, languages, reload
- kind: rationale
- logged: v0.11.0 · 2026-10-08

Every language is checked with Hunspell dictionaries through spellbook (MPL-2.0, used unmodified, pure Rust). US English is built in: the SCOWL en_US dictionary is embedded in the binary (permissive licence, its full notice beside it in `dict/`) and also serves English text whose own dictionary is not installed. A run's language is its resolved `language` attribute (the model keeps BCP 47 tags such as `en-GB`; language display names are accepted too); text with no language, tracked deletions and hidden conditional text are not checked; a dictionary is found as `CODE.aff` and `CODE.dic` in a folder of `FORMDESIGN_DICT_DIRS`, or failing that any dictionary of the same language (Swiss German uses de_DE), read as UTF-8 (the engine converts when it installs; Latin-1 is decoded byte for byte as a last resort). Dictionaries load on first use and are kept until `spellReload`, which the engine calls after adding or removing one; a non-English language with no dictionary is left unchecked. Runs are grouped into spans of one language before words are cut, so a word whose formatting changes halfway is still one word. Words are cut on letters and inner apostrophes, the typographic apostrophe is straightened for the dictionary (French elisions are written with it), one-letter words and short all-capital words are skipped, and the document's own words (`userWords`) count in every language. `spellCheck` is what the window's Check Spelling uses because it carries each word's language (`null` for the built-in US English).

### spell.rs · suggestions in other languages
- refers-to: native/formdesign-core/src/spell.rs :: suggest, fold
- kind: rationale
- logged: v0.11.0 · 2026-10-08

spellbook's suggestions are good but put an accent fix after unrelated words ("trés" offered "tirés" before "très"), and split forms such as "Tag g". They are re-sorted by: no space unless the word had one, then edit distance with accents folded away (so a wrong accent costs nothing), then spellbook's own order.

---

## formdesign-core/src/preflight.rs {#preflight}

### preflight.rs · run
- refers-to: native/formdesign-core/src/preflight.rs :: run, Profile
- kind: explainer
- logged: v0.9.0 · 2026-10-08

formdesign-engine's `preflight.run` gives overset (the message ends with the number of overset characters), missing font and missing or modified link issues, kept as the profile allows; its resolution issue is dropped because the core computes resolution itself. The core adds empty text frames (a first frame whose story is blank, unless it is a labelled slot), resolution both ways regardless of intent, RGB swatches when the profile asks (by default only in print documents, which matches the old behaviour with no profile). Added checks: painted top-level objects (a fill other than [None], or a graphic) that reach a spread's outer trim without the bleed asked for; text frames nearer the trim than the safety distance on a page's outer edges, top and bottom; the smallest resolved type size per story; spot inks in use by item fills, strokes and text against the allowed number; opacity under 100 percent or a blend mode other than Normal; the page count as a multiple. Vector graphics and media are told apart by the asset's MIME type.

### core.rs · pathType
- refers-to: native/formdesign-core/src/core.rs :: Core::call
- kind: rationale
- logged: v0.9.0 · 2026-10-08

A read-only look at a type-on-path item's start, flip and align for the options dialog; calling `type.pathOptions` with no changes would have answered the same values but left an undo step.

### preflight.rs · edges looks inside groups
- refers-to: native/formdesign-core/src/preflight.rs :: edges
- kind: fix
- logged: v0.85.5 · 2026-11-10

`edges` iterated a spread's top-level items only, and a group (fill none, not a graphic) is not `painted`, so a grouped full-bleed image or colour block raised no `bleed` error and a grouped text frame no `trimSafety` warning. It now walks `d.walk(&sp.items)` and checks the members in spread coordinates (`Doc::bounds`), skipping the Group and States containers themselves; members of every state are checked, hidden ones too. Parent-page items are still not mapped onto the pages that use them (in `edges` or `on_pages`); that needs per-page placement and is left open. Checked with `cargo check -p formdesign-core`; not driven.

## formdesign-core/src/thumb.rs {#thumb}

### thumb.rs · snippet
- refers-to: native/formdesign-core/src/thumb.rs :: snippet, unbase64
- kind: rationale
- logged: v0.10.0 · 2026-10-08

A library item is a snippet (`snippet.export`, base64 of a `.fdoc` holding only the exported items). The thumbnail loads that snippet as its own document, lays it out, and renders the first spread with items, cropped to the union of their bounds, fitted to `size` with a 4 percent margin, on a transparent background with no paper and printing-only content, so the panel decides the ground it sits on. Rendering it inside the open document instead would have needed a place, render and undo, touching the person's undo history and revision. The decoder accepts both base64 alphabets and ignores padding and whitespace, which spares a crate for one call; the engine calls this once per Add, never per frame.

## formdesign-core/src/web.rs {#web}

### web.rs · content and asset
- refers-to: native/formdesign-core/src/web.rs :: content, asset, placed, block, story_paras, run_attrs, para_style_json, char_style_json
- kind: rationale
- logged: v0.12.0 · 2026-10-08

The core hands the engine data, not HTML: the site builder lives in Python where its rules can change without a core build. Placed items are walked through groups and kept when visible and on a page (the pasteboard is not content); a story appears once, where its first frame is, with the pages all its frames touch. Runs carry only what differs from their paragraph's resolved character properties (weight over 600, italic, underline, strike, caps, sup and sub, colour, family, a size ratio, the character style and a link), merged when equal, so a long story stays small. Text hyperlinks split runs at their character offsets; item hyperlinks become the item's `href` and page hotspots. Variables are written out with their values for the block's page, right tabs become tabs and then spaces, other inline objects (anchors, footnote, table and note marks) are dropped, forced line breaks become `\n`, deleted tracked changes and hidden conditional text are skipped. Styles are resolved through `basedOn` here because only the core can, and colours go out as hex from the document's paint resolution (tints applied). Style and swatch names go out in the window's spelling (`[Basic Paragraph]`, `[Black]`). Assets are fetched one at a time by `web.asset` so the `web` reply stays JSON.

### web.rs · allSmallCaps exports as small caps
- refers-to: native/formdesign-core/src/web.rs :: char_style_json
- kind: fix
- logged: v0.85.5 · 2026-11-10

The caps match listed `"allSmall"` but attribute validation stores `"allSmallCaps"`, so a character style in all small caps went out as `"caps": "none"`. `"allSmallCaps"` now maps to `"small"`. Checked with `cargo check -p formdesign-core`.

## formdesign-model {#model}

### formdesign-model · shape of the model
- refers-to: native/formdesign-model/src/doc.rs :: Doc; story.rs :: Story, Para, Seg; attrs.rs :: KEYS, Stack
- kind: rationale
- logged: v0.13.0 · 2026-10-10

The first piece of FormDesign's own engine, designed from the IDML and PDF specifications and published typesetting literature rather than from any other engine's source. Items live in one flat arena keyed by id, each behind an `Arc` so an undo snapshot of the whole document is a cheap clone and an edit copies only the item it touches (`item_mut` is `Arc::make_mut`). Spreads, parents and groups hold ordered id lists, which are the z-order. Stories are paragraph-major: a story is a list of paragraphs, each a style, its overrides and a list of segments that are either text runs or inline things (anchored items, footnotes, tables, variables, markers, breaks), so nothing hides in private-use characters and a paragraph's formatting is never inferred from a separator. Formatting is a key-value bag checked against one registry of keys (`KEYS`), resolved through a stack of default, style chain, paragraph and run into typed `CharProps` and `ParaProps`; a new attribute is one registry line and one field. The native file is a zip with an uncompressed `mimetype` first, `doc.json` and one `assets/<id>` per embedded file, and `load` also takes bare JSON so documents can be written by hand or by an agent.

### color.rs · from_hex refuses non-ASCII
- refers-to: native/formdesign-model/src/color.rs :: Color::from_hex
- kind: fix
- logged: v0.85.5 · 2026-11-10

The length check counted bytes and the 6 and 8 digit forms sliced `h[..6]` by byte, so a value of that byte length holding a multi-byte character panicked at a char boundary; a stored bad fill, stroke or kenten colour made every layout of its text panic. A string that is not all ASCII now returns `None` before slicing. Checked with `cargo check -p formdesign-model`.

### color.rs · colour arrays scaled as a whole
- refers-to: native/formdesign-model/src/color.rs :: Color::from_value
- kind: fix
- logged: v0.85.5 · 2026-11-10

The `scale` closure divided only the components above 1, so the 0-255 or percent form was guessed per component: `{"rgb": [255, 1, 0]}` became yellow and `{"cmyk": [100, 1, 0, 0]}` full cyan and magenta. It now divides every component when any is above 1, and reads the array as fractions otherwise. The `gray` guess just below (above 1 means percent) is unchanged here, because a bare `{"gray": n}` carries no model to say which it is; the engine's `wire::color_in` handles the `model: "gray"` form. Checked with `cargo check -p formdesign-model`.

### format.rs · the newer-version check comes first
- refers-to: native/formdesign-model/src/format.rs :: load, not_newer
- kind: fix
- logged: v0.85.5 · 2026-11-10

`load` read `format` from the fully deserialized `Doc`, so a later format whose fields changed failed first with a serde message ("missing field ...") and the newer-version message never showed; raw JSON documents had no check. Both paths now parse only `format` first (`Head`, missing reads as 0) and refuse with "this document was saved by a newer FormDesign (format N)" before deserializing the document. Checked with `cargo check -p formdesign-core`; no newer file was opened.

## formdesign-text {#text}

### formdesign-text · fonts and shaping
- refers-to: native/formdesign-text/src/fonts.rs :: FontBook, Face; shape.rs :: shape
- kind: rationale
- logged: v0.13.0 · 2026-10-10

fontdb indexes system fonts and any folder in `FORMDESIGN_FONT_DIRS`; a face's bytes are read on first use and kept behind an `Arc`, with its harfrust `ShaperData` built once. skrifa 0.46 is pinned because it shares read-fonts 0.43 with harfrust 0.13, so one parse of the bytes serves metrics, the cmap and shaping. A style name ("Semibold Italic") is matched first against the face's own typographic subfamily name and then by weight, width and slope; a character the face lacks falls back through a fixed family list and then any installed face, cached per face and character. Shaping returns advances in points in logical order (right-to-left output is reversed), so cluster indices rise through a paragraph and widths of any byte range can be summed.

### formdesign-text · the composer
- refers-to: native/formdesign-text/src/kp.rs :: breaks, greedy; compose.rs :: shape_para, prepare, Composer::compose, build_line
- kind: rationale
- logged: v0.13.0 · 2026-10-10

A paragraph is shaped once per run and font, then cut into boxes, glue and penalties at the UAX 14 break opportunities (`unicode-linebreak`); hyphenation points from `hypher` inside alphabetic words become flagged penalties carrying the hyphen's width, and soft hyphens and hard hyphens break the same way. The breaker is Knuth and Plass's total-fit algorithm (Breaking Paragraphs into Lines, 1981): badness from the adjustment ratio cubed, demerits with flagged and fitness-class penalties, a limit on consecutive hyphens, and active nodes keyed by line number only while line widths differ, because wrap and drop caps make widths vary per line. Ragged alignments get Knuth's end-of-line stretch of three ems instead of stretchable spaces, so the composer still evens the rag. When no break set fits the tolerance a second pass raises it with emergency stretch, and the first-fit breaker is the last resort and the composer for paragraphs with tabs, whose widths depend on position. Justification spends word-space stretch first, then letter spacing within the paragraph's limits, then spaces again. Bidirectional paragraphs are reordered per line with `unicode-bidi`'s visual runs. Drop caps are shaped at the size whose cap height spans the drop lines, and the first lines narrow by their width.

### formdesign-text · flow through frames
- refers-to: native/formdesign-text/src/flow.rs :: Flower::flow, plan, place_para, place_table, finish
- kind: rationale
- logged: v0.13.0 · 2026-10-10

Line slots are planned ahead down the chain of columns and frames from an estimated leading: each band's free intervals are the column minus any wrap exclusions, so text runs on both sides of an object as two slots on one baseline, a jump object skips the band and a next-column wrap ends the column. The paragraph is composed against those slots, then placed with each line's real leading; if a line no longer fits, the rest of the paragraph is recomposed from that line in the next column, so a change of width between columns is never stretched over. Keep together and keep first lines move the paragraph's start; keep last lines cuts the paragraph earlier and recomposes the tail in the next column. Space before is dropped at the top of a column. Footnotes are composed at the column width and stack up from its foot, shortening the column. Tables are laid out row by row with header rows repeated after a break. Vertical justification and balanced columns run last, per frame.

### formdesign-text · spanning, splitting, shaped frames and contour wrap
- refers-to: native/formdesign-text/src/flow.rs :: intervals, place_split, balance, span handling in Flower::flow; region.rs
- kind: rationale
- logged: v0.14.0 · 2026-10-10

A paragraph that spans columns first balances the text above it in that frame (rows of lines that share a baseline move together, so wrapped bands stay intact), is then placed across the frame's full width, and sets a region top from which the following columns start; this is the span behaviour. A split paragraph is composed once at the sub-column width and laid out row by row inside its column as one block. Free space in a band is computed on polylines flattened from paths: a shaped frame keeps only the spans inside the shape at every sample height of the band, a contour wrap removes the union of the object's spans widened by its offset, an inverted wrap keeps only what lies inside the object, and "largest" keeps the wider side. Frames with wrap or a shape are not rebalanced, because their line widths depend on position.

### formdesign-text · optical margins, glyph scaling, balanced rag, carets, type on a path
- refers-to: native/formdesign-text/src/compose.rs :: optical, hang, Composer::compose (run_breaks), build_line; flow.rs :: Flow::caret, Flow::hit; onpath.rs :: lay
- kind: rationale
- logged: v0.14.0 · 2026-10-10

Optical margin alignment hangs quotes, hyphens, dashes and stops outside the measure by a share of their advance, widening the line by what hangs on each side. Justification uses the paragraph's glyph scaling range after word and letter spacing, and records the factor on the run so outlines are scaled to match their advances. Balance ragged lines breaks once, then again at the paragraph's average line length plus six percent, and keeps the second result only when the line count is unchanged. A flow keeps each paragraph's character map and text, so story positions convert to a line and an x for the caret, and a point converts back to the nearest caret on the nearest line band. Type on a path composes the story as one line and places each glyph at the arc-length position of its centre, rotated to the path's direction; flip walks the path backwards.

## formdesign-render {#render}

### formdesign-render · scenes and two back ends
- refers-to: native/formdesign-render/src/scene.rs :: page_scene, Ctx::emit; raster.rs :: rasterize; pdf.rs :: export
- kind: rationale
- logged: v0.14.0 · 2026-10-10

A page becomes a list of drawing operations in page points (fills, strokes, glyph runs, images, clips, opacity and blend groups, links) and two back ends consume the same list, so the screen and the PDF cannot disagree about what is on a page. Layers are listed top first, as in the Layers panel, and drawn bottom first; within a layer the parent page's items go under the page's own, a parent based on another draws its base first, and overridden items are skipped. Colours stay in their document model until a back end needs them: the raster converts to sRGB, the PDF writes CMYK as CMYK and gray as gray, so process colour survives export. Text runs keep their source text and per-glyph text ranges, so the PDF's text is searchable and copies as written. Glyph outlines come from skrifa and are cached per face and glyph; the PDF embeds subset fonts through krilla. Placed PDFs are drawn as vector pages in PDF output and rasterised through hayro on screen; JPEG, PNG, GIF and WebP pass through to the PDF without recompression. Frame fill, then text, then stroke is the stacking within a text frame. Anchored objects are drawn where the flow placed them, not at their stored position.

### formdesign-render · parent text per page, table cells, stop opacity
- refers-to: native/formdesign-render/src/scene.rs :: Ctx::text, page_scene, spread_ops, table drawing; native/formdesign-text/src/layout.rs :: layout_doc, layout_story_at, DocLayout::frame_on
- kind: rationale
- logged: v0.15.0 · 2026-10-10

A parent text frame holding a page number, a next or previous page number or a text variable is laid out once for every document page that uses its parent (directly or through a based-on parent), and the scene asks for the layout of the page it is drawing, so folios read 1, 3, 5 rather than `#`. Stories with no such marker keep their single layout. Table cells take their fill from the cell, or from the table's alternating rows for body rows, their stroke weight and colour from the table border, and their insets and vertical justification from the cell. Gradient stops carry their own opacity, multiplied into the brush in both back ends.

### formdesign-text · hidden text and hyphenation exceptions
- refers-to: native/formdesign-text/src/para.rs :: Context::hidden, Context::exceptions, build; compose.rs :: parse_exceptions, syllables
- kind: rationale
- logged: v0.15.0 · 2026-10-10

Text marked as a tracked deletion, and text whose conditions are all hidden, is left out of the composed paragraph while its story positions still map to the next visible character, so carets and offsets stay valid. A document's hyphenation exceptions (`ex~am~ple`) are parsed once per story layout; a listed word breaks only at its tildes and a word listed without tildes never breaks. Notes take no space in the line.

## formdesign-interchange {#interchange}

### formdesign-interchange · reading IDML
- refers-to: native/formdesign-interchange/src/idml/read.rs :: read, build_item, paragraph_range, table_of, styles, graphic; dom.rs :: parse
- kind: rationale
- logged: v0.15.0 · 2026-10-10

The package is read into a small element tree (`dom.rs`) and walked: Preferences give page size, facing pages, bleed, slug, margins and the baseline grid; Graphic gives named colours, tints and gradients as swatches and unnamed colours as direct paints, keyed by their `Self` so `FillColor` references resolve; Styles gives paragraph, character and object styles with their attributes mapped back to model keys. Spread coordinates in IDML have their origin at the spine and the vertical centre, so each spread's offset is the smallest page origin and every top-level item's `ItemTransform` is composed with it; group children keep their transforms relative to the group. Paths become rectangles, ellipses and lines when they are exactly that and paths otherwise. Stories are parsed after the frames: `Br` ends a paragraph, `<?ACE 18?>` is a page number, notes, footnotes, tables and anchored frames become inlines, and frames are threaded by following `PreviousTextFrame` and `NextTextFrame`. Embedded images come from `Contents`; linked ones are read from their path when it exists and are otherwise kept as missing links with their size from `GraphicBounds`.

### formdesign-interchange · text import, HTML and EPUB
- refers-to: native/formdesign-interchange/src/text.rs :: import, tagged, docx, rtf, html, markdown, csv; publish.rs :: html, epub
- kind: rationale
- logged: v0.15.0 · 2026-10-10

Placed text arrives as paragraphs with style names; a paragraph with no style takes the frame's first paragraph style, and names the document lacks are created empty so the text keeps its structure. Tagged text follows the format the template compiler writes (`<ParaStyle:>`, `<CharStyle:>` runs, `<0xHHHH>` escapes, backslash escapes). Word files read `word/document.xml` with style ids resolved to names through `word/styles.xml`; bold and italic runs become font style overrides. HTML and EPUB take stories and images in reading order: articles when the document has them, otherwise first frames and images by page, then by row, then left to right. Paragraph styles become CSS classes from their resolved attributes and pick a heading element from their export tag or their name. The fixed-layout EPUB draws each page as an image and keeps the page's text, transparent, over it.

## formdesign-gpu {#gpu}

### composite.rs · plan draws all shadows, then all pages, then tiles
- refers-to: native/formdesign-gpu/src/composite.rs :: Compositor::plan
- kind: fix
- logged: v0.85.5 · 2026-11-10

`plan` emitted shadow, paper and tiles page by page, and a page's shadow quad reaches twice the blur past its edge, so on a facing spread the right page's shadow was drawn over the left page's tiles: a grey band at every spine on the native canvas only. `plan` now stable-sorts its items by kind (shadows, pages, tiles) before returning, keeping each kind's order (and the order of reported missing tiles), as `frontend/src/gpu/webgl2.ts` and the Canvas 2D compositor already draw. Checked with `cargo check -p formdesign-gpu`; `examples/headless.rs` was not run (no GPU adapter here).

### budget.rs, lib.rs · a fixed ceiling and a logging error handler
- refers-to: native/formdesign-gpu/src/budget.rs :: CEILING, budget_for; lib.rs :: Gpu::build
- kind: fix
- logged: v0.85.5 · 2026-11-10

The tile budget was 60 percent of RAM with nothing bounding it by video memory (19 GB on a 32 GB machine with a 4 GB card), and no uncaptured-error handler was set, so a failed texture allocation reached wgpu's default handler, which panics, and the shell (release `panic = "abort"`) quit. `budget_for` now takes the smaller of that share and `CEILING` (1.5 GiB, about 6,100 tiles), and `Gpu::build` sets an uncaptured-error handler that writes the error to standard error. The module comment's "60 percent" is now the share below the ceiling. Not added: halving the budget and evicting when such an error arrives. Checked with `cargo check -p formdesign-gpu --examples`; no GPU here to exercise either.

## formdesign-engine {#engine}

### formdesign-engine · the session, undo and batches
- refers-to: native/formdesign-engine/src/session.rs :: Session::execute, Session::group, Session::batch, substitute, state_json, commands_json
- kind: rationale
- logged: v0.15.0 · 2026-10-10

Documents are immutable behind an `Arc`; a command that changes one calls `Ctx::doc_mut`, which clones on write, so the snapshot taken before the command is the undo step and costs only the parts that changed. A command that fails after changing the document is rolled back to that snapshot. Queries never call `doc_mut`, so they never bump the revision or add history, which the window's caches depend on. A batch runs its steps inside one group: every step's own history entries are replaced by one entry labelled with the steps' common label (or "Script"), and any failure restores the document and selection from before the batch, naming the step that failed. A string parameter that is exactly `$N` or `$N.field` is replaced by step N's result or that field of it, counting from 0, anywhere in the parameters.

### session.rs · group keeps a batch's steps off the undo stack
- refers-to: native/formdesign-engine/src/session.rs :: Session::group
- kind: fix
- logged: v0.85.5 · 2026-11-10

`group` used to remember the undo stack's length and cut the stack back to it after the steps. Once the stack holds `UNDO_LIMIT` (500) entries, each step's own entry evicts the oldest one, so the step entries slid below that length and stayed: after 500 edits and a 3-step batch, Undo went back to before the batch and the next Undos re-applied the batch's half-finished states, and older edits were lost; a failed batch left the same entries. Now the document's undo stack and agent-turn mark are taken out before the steps run and put back afterwards (on the document with the same uid, also when a step panics, which is caught and re-raised), so the steps never touch the real stack and the batch records its one entry as before. A batch step that is itself an Undo now finds an empty stack and fails the batch. Checked with `cargo check -p formdesign-engine`; the 500-edit case was not run.

### session.rs · close_doc keeps the active document
- refers-to: native/formdesign-engine/src/session.rs :: Session::close_doc
- kind: fix
- logged: v0.85.5 · 2026-11-10

The new active index came from the closed index, so closing a background tab switched documents (A active, close C: B became active; C active, close A: B again) and later commands acted on the wrong one. Now an active index after the closed one moves down by one, one before it stays, and only closing the active document itself takes the next (or last) document. Checked with `cargo check -p formdesign-engine`; not driven.

### session.rs · `$$N` escapes a step reference
- refers-to: native/formdesign-engine/src/session.rs :: reference, substitute
- kind: fix
- logged: v0.85.5 · 2026-11-10

Any string parameter exactly `$N` or `$N.field` was a step reference with no escape, so a price "$5" at step 0 failed the batch and at a later step it, or a GREP change "$1", became that step's whole result. Now `$$N` and `$$N.field` pass as the literal `$N` and `$N.field`, and a bare `$N` pointing past the steps run so far stays literal text; `$N.field` with no such step still fails. Non-atomic batches in core.rs share `substitute`. Checked with `cargo check -p formdesign-engine`; not driven.

### ops.rs · arrange keeps a selection's own stacking
- refers-to: native/formdesign-engine/src/ops.rs :: arrange
- kind: fix
- logged: v0.85.5 · 2026-11-10

`arrange` moved the ids one at a time in the order given and the command reversed them for front and forward, which suits only one of the two orders a selection can arrive in: with X, A, B, Y and A, B marquee-selected, Bring to Front gave X, Y, B, A and Send to Back B, A, X, Y, and with the other order Forward and Backward changed nothing. Now the ids are sorted by their index in their home list first: front moves the lowest first to the top, back the highest first to the bottom, forward the highest first and backward the lowest first by one place, with a per-home bound so an object never hops over a selected one that could not move. The input order (and the caller's `reverse` in cmd/object.rs) no longer matters. Checked with `cargo check -p formdesign-engine` and by tracing [X, A, B, Y] by hand (front and forward X, Y, A, B; back and backward A, B, X, Y).

### transplant.rs · swatches named in text and styles travel along
- refers-to: native/formdesign-engine/src/transplant.rs :: Mapper::attr_paints, Mapper::paras, Mapper::style
- kind: fix
- logged: v0.85.5 · 2026-11-10

`Mapper` copied the swatches of an item's own fill and stroke, never those named in its text or styles, so text coloured "Brand Red" (or a style with a swatch fill) pasted or imported into a document without that swatch lost its colour and the swatch never showed in the target. `attr_paints` reads the paint-valued attributes of an attribute map (`fill`, `stroke` or its `paint`, `underlineColor`, `strikeColor`, and `color` inside `ruleAbove`, `ruleBelow`, `shading`, `border`, `kenten`) and copies each missing swatch through `paint`; it runs on every paragraph's and segment's overrides in `paras` and on every style copied in `style`. Keys are listed rather than every value tried, because `Paint::from_value` reads any plain string as a swatch name. Checked with `cargo check -p formdesign-engine`; no paste was driven.

### tools/mod.rs · reset_tools when the active document changes
- refers-to: native/formdesign-engine/src/tools/mod.rs :: Session::reset_tools; session.rs :: open_doc, close_doc; formdesign-core/src/core.rs :: "docs.activate"
- kind: fix
- logged: v0.85.5 · 2026-11-10

`Session.tools` holds item ids and spread slots of the document that was active when they were set (pen anchors, the loaded thread cursor, the isolated group, collected content, artboard, mesh point, a gesture, the drawing mode's target object), and nothing reset it on a document change: pen points from A became a path in B, and a thread cursor loaded on frame 7 in A threaded B's item 7. `reset_tools` clears it, keeping the drawing mode without its target and the eyedropper sample (a look, not a reference); `open_doc` calls it, `close_doc` when the closing document is the active one, and `docs.activate` when the index really changes. An unfinished pen path is dropped, not drawn. Checked with `cargo check -p formdesign-core`; not driven.

### wire.rs · color_in reads model gray as percent
- refers-to: native/formdesign-engine/src/wire.rs :: color_in, color_out
- kind: fix
- logged: v0.85.5 · 2026-11-10

`color_out` always writes grey as a percentage, but `color_in` guessed percent or fraction from the number's size, so `{"model": "gray", "gray": 1.0}` (a 1 percent grey sent back by a swatch edit, a convert round trip or an agent) read as 100 percent black. With `model: "gray"` the value is now always a percentage; the size guess stays only when no model is given. Checked with `cargo check -p formdesign-engine`.

### ops.rs, tools · thread target rule and edit_now_if
- refers-to: native/formdesign-engine/src/ops.rs :: thread; tools/mod.rs :: Session::edit_now, Session::edit_now_if; tools/select.rs :: finish (G::Thread)
- kind: fix
- logged: v0.85.5 · 2026-11-10

`ops::thread` turned any storyless second object into a text frame, and the loaded thread cursor reaches it with `hit_top`, which returns top-level groups: a group's children list was replaced, its members vanished from the page and stayed in the file, and a graphic frame lost its picture. The `frame.thread` command checks its target in cmd/object.rs; `ops::thread` now applies the same rule itself (an empty closed plain or graphic frame, else an error), so the tool path is covered too. `edit_now` always cloned the document, so a refused thread still recorded "Thread Text Frames" and set the dirty flag; `edit_now_if` takes a closure that returns whether it changed anything and drops the edit when not, `edit_now` calls it with "always", and the thread tool returns false when `ops::thread` fails (a frame it made for an empty-space click goes with it). The eyedropper's no-op case is not covered. Checked with `cargo check -p formdesign-core`; not driven.

### tools/misc.rs · Place reports what cannot be placed
- refers-to: native/formdesign-engine/src/tools/misc.rs :: finish (G::Place)
- kind: fix
- logged: v0.85.5 · 2026-11-10

The Place tool discarded the error of `assets::make` (and of the text import) with `.ok()` and made the frame anyway, so a picked .svg or .eps (offered by the window's picker, unreadable by the asset maker) left an empty graphic frame and a "Place" undo step, used up the gun entry and said nothing. The error is now kept: with one, a toast "cannot place NAME: REASON" is queued and nothing is edited (the gun entry is still used up, as for an unreadable file); otherwise the placement runs through `edit_now_if` and returns whether `place_text` / `place_image` succeeded, so a failure there drops its frame and step. Checked with `cargo check -p formdesign-core`; not driven.

### formdesign-engine · the command catalogue and the window's wire format
- refers-to: native/formdesign-engine/src/cmd/*.rs :: register; wire.rs :: char_in, char_out, para_in, para_out; target.rs :: items, text_targets, story_char
- kind: rationale
- logged: v0.15.0 · 2026-10-10

Every command the window, the backend, the template compiler and the agent recipes send is registered with a label, a menu path, a shortcut, a one-line parameter summary and what it needs (a document, objects, text), so menus can be built and enabled from the catalogue. Object commands take `ids` or fall back to the selection; text commands act on the text selection or on whole stories of selected text frames. The window speaks UTF-8 byte offsets and its own attribute names (`fontFamily`, `firstLineIndent`, `leftJustified`, leading as `{kind, value}`); the model counts characters and keeps its own keys, so `target.rs` converts offsets at the boundary and `wire.rs` maps attributes both ways, which lets Redefine Style send back exactly what `type.selectionAttrs` returned. Character changes at a bare caret are kept as pending formatting for the next typed text. Missing parameters fail with "missing `name`", which opens the window's parameter box. Page indices are 0-based except `layout.pageSize`, `layout.section` and `button.set`, which take page numbers, as the window sends them.

### formdesign-engine · pages, parents, overrides and books
- refers-to: native/formdesign-engine/src/cmd/layout.rs :: insert_pages, delete_pages, pages_move, duplicate_spread, override_all; book.rs
- kind: rationale
- logged: v0.15.0 · 2026-10-10

Page changes go through the model's repaginate, which carries each spread item with the page under its centre and re-forms spreads, so inserting, deleting, moving and resizing pages keeps objects on their pages. Deleting a page deletes its objects and removes their frames from threads, leaving the story overset rather than losing text. Override All Parent Page Items copies the parent's items for that page onto the page, records the parent item on the copy and hides the original on that page; removing overrides deletes those copies, and detaching forgets the link. A book holds its chapters as loaded documents; Update Numbering starts each chapter after the previous one's last page and Synchronize copies the style source's paragraph and character styles and swatches; both write the chapter files back in place, as the backend expects.

### formdesign-engine · gestures, live preview and one undo step
- refers-to: native/formdesign-engine/src/tools/mod.rs :: Session::begin_edit, preview, edit_now, commit, restore; Gesture, G
- kind: rationale
- logged: v0.16.0 · 2026-10-10

A pointer down starts at most one gesture, which remembers the slot it began in (the spread under the pointer, with its canvas transform), the start point in spread space and, for gestures that change the document, the document and selection before them. Every drag rebuilds the change from that saved document rather than adding to the last frame, so a drag never accumulates rounding and the window sees one revision per drag batch. Releasing commits one undo step labelled for the gesture (Move, Resize, Rotate, Edit Path, Gap...); a release without movement, or Escape, restores the saved document and adds nothing. Clicks that change the document at once (eyedropper, convert to text frame, place) go through `edit_now`, one step each. Tool switches finish an open pen path, drop the loaded thread and turn a text selection back into its frame.

### formdesign-engine · what each tool does with a click and a drag
- refers-to: native/formdesign-engine/src/tools/select.rs, draw.rs, text.rs, misc.rs
- kind: rationale
- logged: v0.16.0 · 2026-10-10

Selection checks, in order: a loaded thread, the out port of a single selected text frame (14 screen pixels above its bottom right corner, so it does not collide with the corner handle the window draws there), the eight handles, the rotate zone just outside a corner, then the topmost selectable item (unfilled closed shapes count only on their edge); Alt drags a copy, Shift adds or removes, empty space starts a marquee. Clicking the out port loads the text; the next click threads into the frame under it or makes a new frame the size of the source, and a drag makes one that size. Double-click enters text, a group's child, or the image inside a graphic frame. Direct Selection grabs an anchor or handle of a selected path, or of the path under the pointer, so a corner can be dragged in one gesture. Drawing tools snap to page edges, margins, columns, guides and other objects' edges and centres (6 screen pixels) unless the view turns snapping off; Shift squares or constrains to 45 degrees, Alt draws from the centre, and a click with no drag asks the window for the size dialog. The Type tool sets the caret, drags a selection across threaded frames, turns an empty shape into a text frame, or draws a new one. The place gun takes the first loaded file: a click into an empty frame fills it, a click on empty space places at natural size (text fills the column under the click), a drag sets the frame.

### formdesign-engine · keys
- refers-to: native/formdesign-engine/src/input.rs :: key, Combo; tools/text.rs :: key; tools/select.rs :: key
- kind: rationale
- logged: v0.16.0 · 2026-10-10

Key routing keeps the contract's order: the tool first while typing or mid-gesture, then a command whose shortcut matches the exact modifiers (not while typing unmodified), then a tool shortcut (not while typing, not with Cmd or Ctrl), then the tool, then typing. Command shortcuts are written with `Mod` for the platform command key, which matches `cmd` in the event. In text, arrows move by character or, with Alt or Cmd, by word; Up and Down keep the caret's x across lines; Cmd+Up and Down go by paragraph; Home and End go to the line's ends (the story's with Cmd); Shift extends. Backspace and Delete go through `text.delete`, so tracked changes are respected; typing runs coalesce into one "Typing" undo step until the selection moves. Outside text, arrows nudge by 1 point, 10 with Shift.

### formdesign-engine · overlays
- refers-to: native/formdesign-engine/src/overlays.rs :: overlays, furniture, selection_json, text_json
- kind: rationale
- logged: v0.16.0 · 2026-10-10

Overlays are the contract's shape, in canvas coordinates rounded to 0.01 and flattened at a quarter of a screen pixel. Furniture is limited to spreads within 400 points of the visible rect. The baseline grid is sent from 75 percent zoom up. Frame edges cover items without a stroke and every text and graphic frame; empty graphic frames add the cross. Parent items appear per page, from the parent's matching side, through its based-on chain, minus items overridden on that page. Text selections become one quad per line, extended to the line end when the selection runs on; a caret in an empty story sits at the frame's top left. Selected table cells become quads too. The pen path in progress is sent as tool feedback and its anchors with the selection's, the last one picked. Guides carry their own colour beside the contract's fields.

### formdesign-engine · tiles, ink limit and proof
- refers-to: native/formdesign-engine/src/view.rs :: tiles, view_opts, proof_of, proof_px, layout_json
- kind: rationale
- logged: v0.17.0 · 2026-10-10

Tiles render every placed spread's cached drawing operations into the requested device rect, pasteboard colour behind, page paper and shadow outside Preview. `plate` renders one separation as greys (ink as darkness). `inkLimit` renders the four plates, sums the coverage per pixel and paints red where the total passes the limit, skipping pasteboard pixels. `proof` is an approximation until a colour engine with ICC profiles is in: CMYK targets round-trip each pixel through CMYK with a 300 percent total ink limit (perceptual intent first pulls saturation in by 6 percent), paper simulation (or the absolute intent) maps white to a warm paper and black to a lifted ink black, `legacyMacRgb` applies the 1.8 to 2.2 gamma difference, and protanopia and deuteranopia use the Vienot matrices in linear light; `srgb` and `monitorRgb` change nothing. Unknown targets and intents are errors, as the contract asks. A plate or the ink limit wins over a proof. Not yet drawn: overprint preview, note and tracked-change markers, and the highlight modes. `layout` sends each slot's spread as `{kind, index}`, the shape `guide.add` takes back.

### formdesign-engine · start page and sides
- refers-to: native/formdesign-engine/src/cmd/layout.rs :: document_setup; cmd/file.rs :: new_doc
- kind: rationale
- logged: v0.17.0 · 2026-10-10

In a facing document an even start page number makes the first page a left page, so `startPage` sets the document's first side and re-forms the spreads (the template compiler sends `startPage: 2` for templates whose first page is a left page, and their items assume pages 1 and 2 share a spread).

### formdesign-engine · line.create
- refers-to: native/formdesign-engine/src/cmd/object.rs :: line_create
- kind: explainer
- logged: v0.17.0 · 2026-10-10

`{spread?, a, b, weight?}` draws a graphic line between two spread points with a 1 point black stroke (or `weight`) on the target layer, selects it and answers its id; the template compiler draws rules with it and styles the stroke next.

### formdesign-engine · the clipboard and transplant
- refers-to: native/formdesign-engine/src/cmd/clip.rs :: Clip, take, do_paste, paste_items, paste_into_text, paste_into; transplant.rs :: Mapper
- kind: rationale
- logged: v0.18.0 · 2026-10-10

The clipboard lives on the Session, not a document, so it survives switching documents, and it holds an `Arc` of the source document as it was at copy time plus the ids (or the sliced paragraphs): copying is free and later edits to the source never change what pastes. One `Mapper` copies items and paragraphs into any document, the same one or another, bringing their stories, anchored objects, pictures (shared when the same asset data is already there), swatches, styles with their based-on chain and text variables; copying within a document goes through the same path so there is one behaviour to reason about. A selected child of a group pastes at its place on the page (its world transform), and a group whose child is also selected is copied once. Objects pasted onto the spread they came from move 12 points so the copy is visible; `at` centres them on a point (the window sends the view's centre); Paste in Place never moves them. Objects pasted into text become inline anchored objects. `text` is the system clipboard's text: it wins only when it differs from what FormDesign copied last, so formatting survives a round trip through the system clipboard. Paste Into is the picture case only: the frame takes the copied picture's asset at the same place on the page; arbitrary objects inside a frame need a clipping container the model does not have.

### formdesign-engine · guides and Create Guides
- refers-to: native/formdesign-engine/src/cmd/guides.rs :: where_of, create
- kind: explainer
- logged: v0.18.0 · 2026-10-10

Guides are addressed by index on a spread or parent spread (`guide.list` gives the indices). Delete without `index` clears the spread, as View > Grids & Guides > Delete All Guides on Spread does. Create Guides divides each page's margin box (or the page) into rows and columns with gutters, one guide at each side of a gutter, a single guide when the gutter is 0, all limited to their page.

### formdesign-engine · paths and Convert Shape
- refers-to: native/formdesign-engine/src/cmd/paths.rs :: subpaths, join, compound, release, convert; formdesign-render/src/scene.rs :: emit (fillRule)
- kind: rationale
- logged: v0.18.0 · 2026-10-10

Every shape kind turns into a `Shape::Path` through `to_path` before a path edit, so rectangles, ellipses and polygons can be opened, reversed and joined like drawn paths. Join takes exactly two open single-run paths, picks the pair of end points closest together, reverses either path to suit, and adds a straight segment when the ends are more than half a point apart. A compound path is one `Path` whose sub-paths keep their own winding and whose `extra.fillRule` is `evenodd`, which the scene passes to the fill so holes show however the parts were drawn; Release splits the sub-paths back into copies of the item. Convert Shape keeps the bounding box and maps the corner shapes onto the model's corner kinds (rounded, bevel, inset, inverse).

### formdesign-engine · references
- refers-to: native/formdesign-engine/src/cmd/refs.rs; formdesign-render/src/pdf.rs :: export (outline)
- kind: explainer
- logged: v0.18.0 · 2026-10-10

Hyperlinks use the model's `hyperlinks` (text ranges in story positions, or an object) and are drawn as PDF links by the scene; a bare web address gets `https://`. Bookmarks live in `prefs.bookmarks` as `{name, page, level, y}` sorted by page; PDF export turns them into the outline, a level-2 bookmark nesting under the one before it. Text variables, footnotes and their editing use the model's `Inline::Variable` and `Inline::Footnote`; a date variable defined without a date takes today's. Fill with Placeholder Text lays the document out with more and more sentences (doubling, then a binary search) and keeps the most that fit without overset. Rotate Spread is a view setting on the document state (`rotations`), not a document change, so it bumps the revision without an undo step.

### formdesign-engine · contents, index, cross-references and data merge
- refers-to: native/formdesign-engine/src/cmd/generate.rs :: page_of_pos, toc_build, collect_index, xref_text, data_merge, fill_record; formdesign-model/src/story.rs :: Inline::Index, Anchor, Xref
- kind: rationale
- logged: v0.18.0 · 2026-10-10

Page numbers come from the laid-out text: `page_of_pos` finds the line holding a story position and the page of that line's frame. The table of contents and the index remember their settings and target story in `prefs.toc` and `prefs.index`, so Update rebuilds the same frame and the generated stories are never collected into themselves. Entries sort by page, then reading order (page, top, left of each story's first frame). TOC entry styles get a right tab at the column width with the leader, so page numbers align right. Index markers and text anchors are inlines that take no room, so they move with the text they mark through every edit; a cross-reference stores its text, shown like a variable, and `xref.update` recomputes it after the layout changes (the model of out-of-date cross-references). Data merge builds a new document: the first record fills the original pages, and for each further record the pages are appended and the items copied onto them through `Mapper` and moved by `repaginate`'s carried page index; `<<Field>>` in text and frames labelled or named `<<@Field>>` (a picture path) are filled. Threaded stories are copied per frame, so a story threaded across pages does not stay threaded in the merged document.

### formdesign-engine · Pathfinder, QR codes, outlines and anchored objects
- refers-to: native/formdesign-engine/src/cmd/art.rs :: pathfinder, qr_path, qr_code, create_outlines, anchored_insert, anchored_release
- kind: rationale
- logged: v0.18.0 · 2026-10-10

Pathfinder flattens each shape in page coordinates (0.05 point tolerance), normalises an even-odd item through i_overlay first, and combines them in paint order (back to front); the result replaces the back object for Subtract, the front one otherwise, and is written back in that object's own coordinates. Results are straight segments, which is why the tolerance is fine. A QR code is one path of module runs (a rectangle per run of dark modules in a row), centred and square in the box, with the text kept in `extra.qr` so running the command on it again re-encodes in place; an empty selected frame is replaced, any other selected frame is covered. Create Outlines renders the frame alone in a copy of the document (its spread holding only the frame, parent pages off, its own fill and stroke cleared) and turns the glyph runs into paths with the renderer's own glyph transform, one item per text colour, grouped when there are several, keeping the frame's place in the stacking order. Releasing an anchored object puts it on its frame's spread where the text placed it, using the same placement the scene draws with.

### formdesign-model · joined pages
- refers-to: native/formdesign-model/src/page.rs :: Page.joined; doc.rs :: arrange
- kind: rationale
- logged: v0.19.0 · 2026-10-10

A page with `joined` stays in the spread of the page before it, so `arrange` closes a spread only when the next page is not joined. That is how Add Page to Spread builds gatefolds of up to ten pages without a separate spread list to keep in step with page moves, inserts and deletes; Allow Spread to Shuffle off is the same flag set on every page after the first in the spread.

### formdesign-engine · production commands
- refers-to: native/formdesign-engine/src/cmd/prod.rs :: ink_options, type_open_type, change_case, attrs_catalog, type_attrs, font_replace, style_load, file_print, export_svg, list_define, page_rule, liquid_object, create_alternate, adapt_page
- kind: rationale
- logged: v0.19.0 · 2026-10-10

Ink settings live in `prefs.inks` (`toProcess`, `alias`) and `$allToProcess`, which preflight and the separations read, so the document's swatches never change. `type.attrs` sets any character or paragraph attribute by its model name and `type.attrsCatalog` lists the names, kinds and current values; the Paragraph and Character Options dialogs are built from it, so a new model attribute appears in them without window code. Load Styles reads a .fdes, .fdoc or .idml into a scratch document and copies the chosen kinds through the same `Mapper` paste uses. Print hands the exported PDF to `lp` or `lpr` when either exists and otherwise reports where the PDF was written. `adapt_page` moves and resizes a page's items when its size or margins change: `scale` scales everything, `recenter` keeps sizes and centres, `guide` maps positions from the old margin box to the new one, and `object` follows each item's pins (`liquid.object`); Document Setup, Margins and Columns with adjustLayout, Resize Pages and Create Alternate Layout all call it.

### formdesign-engine · canvas marks and Overprint Preview
- refers-to: native/formdesign-engine/src/marks.rs :: spread_marks; view.rs :: tiles; formdesign-render/src/scene.rs :: SceneOpts.overprint
- kind: explainer
- logged: v0.19.0 · 2026-10-10

Note flags, inserted-text highlights and deleted-text carets are drawn as extra ops after the spread's own, from the laid-out lines, so they follow the text and never print. Overprint Preview wraps overprinting fills and strokes in a multiply blend, which is how ink on ink looks; the session's op cache keys on the overprint flag so turning it off redraws.

### formdesign-engine · ICC soft proofing
- refers-to: native/formdesign-engine/src/view.rs :: IccProof, proof_of
- kind: rationale
- logged: v0.19.0 · 2026-10-10

A proof is two moxcms transforms (working RGB to the output CMYK profile and back) built once per profile and intent and cached for the session, applied to the rendered tile's pixels. `cmyk:<name>` resolves through the profiles the session found; without one the working CMYK from Color Settings is used. Paper simulation maps white to the profile's paper white, so the proof greys as the press sheet would.

### formdesign-engine · typing in table cells
- refers-to: native/formdesign-engine/src/celltext.rs :: CellText, hit, edit, key
- kind: explainer
- logged: v0.19.0 · 2026-10-10

The cell cursor is a `CellText` on the selection (story, table position, row, column, anchor and focus as offsets in the cell's own paragraph text). The Type tool's click hits a cell before the frame's text; typing, deleting and pasting edit the cell text; arrows move inside it, Tab and Shift+Tab move between cells and Tab in the last cell adds a row, Escape returns to the table's anchor in the story.

### formdesign-engine · Smart Text Reflow
- refers-to: native/formdesign-engine/src/reflow.rs :: smart_reflow; session.rs :: execute
- kind: rationale
- logged: v0.19.0 · 2026-10-10

After typing, pasting, placing, placeholder text or Replace Text, a story still overset whose last frame fills at least 60 percent of its page's margin box gets new pages, each with a copy of that frame threaded on, until it fits or forty pages are added. The pages join the same undo step as the edit, so one Undo takes both away. Smaller frames (captions, pull quotes) are left overset, since reflow follows the primary text frame.

### formdesign-engine · tables, endnotes and selection
- refers-to: native/formdesign-engine/src/cmd/more.rs :: text_to_table, table_to_text, select_container, endnote_insert, renumber_endnotes
- kind: rationale
- logged: v0.19.0 · 2026-10-10

Endnotes are cross-reference inlines with format `endnote`, numbered in page order and gathered into one endnote frame with Endnote Title and Endnote styles; `xref.update` leaves them alone so a cross-reference update never renumbers them. Convert Text to Table splits the selected paragraphs by tab, comma or semicolon; Convert Table to Text joins cells with tabs and rows with paragraph breaks.

### formdesign-render · tagged PDF and the standards
- refers-to: native/formdesign-render/src/pdf.rs :: PdfOpts, configuration, TagTree; scene.rs :: Op::Tag, heading_level
- kind: rationale
- logged: v0.19.0 · 2026-10-10

The scene marks paragraphs and pictures with `Op::Tag` (a style named Title is level 1, a heading style with a digit takes that level, any other heading style level 2), and the PDF writer builds krilla's tag tree from them, with alt text on figures and links. krilla validates PDF/A-2a, 2b, 2u, 3b, 4 and PDF/UA-1; it has no PDF/X, so an X standard exports a plain PDF with a warning and the window no longer offers one. PDF/A needs an output intent, so CMYK goes out with the Color Settings profile or is converted to RGB when there is none; PDF/UA needs a title, an outline (the bookmarks, or the headings when there are none) and alt text on every link.

### formdesign-interchange · tables from CSV and Excel
- refers-to: native/formdesign-interchange/src/text.rs :: table_of, csv_rows, xlsx
- kind: explainer
- logged: v0.19.0 · 2026-10-10

A .csv or the first sheet of an .xlsx (shared strings, inline strings, and a formula's cached value; nothing is recalculated) places as a table with a header row; the engine scales its column widths to the frame column. `csv_as_tabs` keeps the old tab-separated paragraphs for callers that want text.

## Package fonts and autocorrect (0.23.0) {#parity0230}

### file.rs · Package copies fonts
- refers-to: native/formdesign-engine/src/cmd/file.rs :: package, fonts_used, font_restricted
- kind: rationale
- logged: v0.23.0 · 2026-10-12

Package writes each used face into `Document fonts/` from the bytes the renderer's FontBook already holds (the face that actually drew the text, so the packaged file is the right one), named by its PostScript name with the extension its header implies (OTTO, ttcf, else ttf). Fonts whose licence restricts embedding are skipped, by the OS/2 fsType low nibble being 2 (restricted licence), found by walking the table directory (inside a collection, from the face's own offset table). A face resolved to a different family is a substitute and is reported missing rather than copied, so a package never carries the wrong font under the right name. `fonts_used` now returns family and style pairs, since resolving needs both.

### input.rs and edit.rs · autocorrect
- refers-to: native/formdesign-engine/src/input.rs :: text, autocorrect, match_case; native/formdesign-engine/src/cmd/edit.rs :: autocorrect
- kind: rationale
- logged: v0.23.0 · 2026-10-12

Correction happens in the engine's typing path, not the window, so typing from any client (the window, MCP `text`, the CLI) behaves the same. It runs only when one separator character is typed (space, tab, return, closing punctuation and quotes) with a collapsed caret and `raw` off, reads the word before the caret in character offsets (the same offsets the selection uses), selects it and inserts the replacement through `text.insert`, so it joins the typing undo step and tracked changes record it like typing. An exact key wins; otherwise a lower-case key is matched and the typed word's case (Capitalised or ALL CAPS) is applied to the correction. Settings live in `Session.prefs.autocorrect` (session scope, set by `edit.autocorrect`); the window keeps the person's list and sends it on every engine connection.

## Decorations, list levels and parent options (0.24.0) {#parity0240}

### attrs.rs and scene.rs · underline and strikethrough options
- refers-to: native/formdesign-model/src/attrs.rs :: Deco, CharProps.underline_style, strike_style; native/formdesign-render/src/scene.rs :: decorations in the run painter
- kind: rationale
- logged: v0.24.0 · 2026-10-12

Underline Options and Strikethrough Options set weight, offset and colour with tint. The model keeps them as optional keys so existing documents read unchanged: an empty weight or offset falls back to the face's own underline and strikeout metrics scaled to the run size, an empty colour to the run's fill brush. The renderer now draws a decoration even when the text itself has no fill (an underline is allowed under paper-coloured text). Offsets are entered as positive distances (below the baseline for underline, above for strike) and signed in the renderer. IDML does not carry the new keys yet.

### flow.rs and para.rs · list levels
- refers-to: native/formdesign-text/src/flow.rs :: list counters; native/formdesign-text/src/para.rs :: ListNo, build
- kind: rationale
- logged: v0.24.0 · 2026-10-12

Counters are keyed by list (its name, or the paragraph style when unnamed) and level; numbering a paragraph at level L clears the counters of every deeper level, which is the restart-after-higher-level default, and collects the current numbers of the levels above for `^1` to `^9`. `build` takes a `ListNo` (number and ancestors) instead of a bare number; callers that never numbered still pass None.

### layout.rs · Parent Page Options
- refers-to: native/formdesign-engine/src/cmd/layout.rs :: parents_options
- kind: rationale
- logged: v0.24.0 · 2026-10-12

Based-on parents were already in the model, the layout and the renderer; what was missing was a way to set one after creation. The cycle check walks the proposed base's chain (16 steps at most) and refuses any chain that reaches the parent being edited.

## Effects, mixed inks, marks and separations (0.25.0) {#parity0250}

### scene.rs · drop shadow blur and gradient feather
- refers-to: native/formdesign-render/src/scene.rs :: shadow, feather
- kind: rationale
- logged: v0.25.0 · 2026-10-12

Drop Shadow Size is the blur: a luminance mask of vector bands (white outside the edge, black inside) over one flat fill, so the PDF keeps a vector soft mask; Spread moves the 50 percent point outward. Gradient Feather is a mask whose fill is a grey gradient of the opacity stops (linear by angle over the bounding box, or radial), drawn through the same Op::PushMask as Basic Feather.

### color.rs and doc.rs · mixed inks and plates
- refers-to: native/formdesign-model/src/color.rs :: Color::Ink, SwatchValue::Mixed; native/formdesign-model/src/doc.rs :: mix_eval, swatch_ink_color, plate_names, plate_density; native/formdesign-render/src/sep.rs
- kind: rationale
- logged: v0.25.0 · 2026-10-12

A spot or mixed ink swatch reaches the renderer as `Color::Ink` (swatch index, tint, display RGB, process equivalent) so plates can split it into its inks; it is never stored in a document. A mixed ink shows as the product of its components' transmittances and its process equivalent is their union per channel. krilla 0.8 writes Separation colour spaces but not DeviceN, so a mixed ink goes into the PDF as its process CMYK equivalent. Plates are `Doc::plate_names` (C, M, Y, K, then spots that neither print as process nor alias another); Separations Preview, the ink limit, file.exportSeparations and file.print with separations all use `Doc::plate_density`.

### marks.rs · printer's marks
- refers-to: native/formdesign-render/src/marks.rs :: Marks; native/formdesign-render/src/pdf.rs :: export
- kind: rationale
- logged: v0.25.0 · 2026-10-12

Marks are vector ops in page coordinates drawn in a slug (offset raised to the bleed, plus 20 points) that enlarges the PDF media box; TrimBox and BleedBox stay on the page and bleed. A plate PDF or PNG recolours scene and marks together, so registration colour lands at full density on every plate.

## Variable fonts, clipping paths and placed layers (0.26.0) {#parity0260}

### fonts.rs, shape.rs, outline.rs · variable font instances
- refers-to: native/formdesign-text/src/fonts.rs :: Face.variations, Face.location, FontBook::varied, instance_face; native/formdesign-model/src/attrs.rs :: fontVariations; native/formdesign-engine/src/cmd/prod.rs :: font_axes
- kind: rationale
- logged: v0.26.0 · 2026-10-12

A variable font stays one file; each distinct set of axis values is its own `Face` (new id, same bytes, `root` pointing at the file's default face) cached by `FontBook::varied`, so shaping (harfrust `ShaperInstance`), advances and metrics (skrifa `Location`), glyph outlines (keyed by face id) and the PDF font cache (keyed by face id) all follow without a variation parameter anywhere else. A named instance that matches `fontStyle` resolves to the instance's coordinates (`styles_of` lists them too); the char attribute `fontVariations` ({tag: value}, clamped to each axis range) is applied on top. `type.fontAxes` is the query for the Character panel: axes (hidden ones left out), named instances and the current value of each axis. PDF: krilla 0.8 embeds a variable font at a location through `Font::new_variable`, which writes a static subset with the instance baked in (a TrueType subset with ToUnicode, so text stays extractable); nothing is drawn as outlines. Automatic optical size is not applied (opsz stays at the style's value until set). The bundled check font is the system Lora variable (wght 400 to 700 only), so multi-axis behaviour is by construction, not by test.

### clippath.rs, psd.rs · clipping paths
- refers-to: native/formdesign-render/src/clippath.rs :: from_decoded, invert_path; native/formdesign-render/src/psd.rs :: psd_clip_paths; native/formdesign-engine/src/cmd/imaging.rs :: clipping_path, clip_to_frame, wrap_contour; native/formdesign-model/src/item.rs :: Item::image_path, contour_path
- kind: rationale
- logged: v0.26.0 · 2026-10-12

A clipping path is `item.extra.clipping` = {type, options, d} where `d` is an SVG path in the picture's natural point space (the same space the graphic's content transform places), so the scene clips with `xf * content * path` (one more `Op::PushClip` inside the frame clip) and the PDF writer's existing clip handles it. Detect Edges treats the background as the most common colour on the picture's border (or alpha when the picture has any transparency) and counts a pixel as picture when it is more than `threshold` away from it; outside pixels are found by flood fill from the border, so without Include Inside Edges interior holes are filled; `inset` is a signed distance (Euclidean distance transform on a field of at most 1100 pixels), `tolerance` drives Douglas-Peucker and speckle removal, and the outline is marching squares on the coverage field. Invert adds the picture rectangle wound opposite to the contours so the non-zero fill rule clips the inside out. Embedded paths are read from JPEG APP13 8BIM blocks, the TIFF tag 34377 and a PSD's image resources (ids 2000 to 2997, clipping path name 2999); path records are 8.24 fixed point, vertical first. Alpha Channel uses transparency, or a PSD alpha channel by name or index from the merged image data. Text wrap reads `item.extra.wrapContour` ({type: graphicFrame | sameAsClipping | detectEdges | alphaChannel | embeddedPath, ...}) through `Item::contour_path` in `exclusions`. Convert Clipping Path to Frame turns the path into the frame's `Shape::Path` (the content stays put). A clipping path is not recomputed when the link updates.

### pdflayers.rs, psd.rs · Object Layer Options
- refers-to: native/formdesign-render/src/pdflayers.rs :: layers, apply, for_export; native/formdesign-render/src/psd.rs :: Psd::composite; native/formdesign-engine/src/cmd/imaging.rs :: apply_layers, relinked
- kind: rationale
- logged: v0.26.0 · 2026-10-12

hayro already honours a PDF's default optional content state when it draws (`OcgState` from `/OCProperties /D`), but it has no way to override it, and krilla's page embedding drops OCGs and copies every marked-content section, so a layer that is off by default would have appeared in an exported PDF. `pdflayers::apply` therefore rewrites the page's content: it tokenizes the decoded content stream, drops `/OC /Name BDC ... EMC` sections (and `Do` of XObjects with an `/OC` entry) whose group is hidden, turns the shown ones into plain `/Layer BMC` so no consumer consults the catalog again, and appends an incremental update (new content stream, the page object with `/Contents` replaced, a classic xref section with `/Prev`) that hayro reads on screen and krilla embeds. Optional content groups used inside Form XObjects are not filtered. `for_export` applies the file's own default state at the one place the PDF writer embeds a placed PDF. The override lives on the item as `extra.layers` = {source, view, overrides: {id: bool}, update: keep | file}; `view` is a derived asset (the patched PDF, or for a PSD the PNG composite) that the scene substitutes for the graphic's asset, so no `Op` changed; Links lists skip view assets. PSD layers come from `psd::Psd` (8-bit RGB or grey, raw and RLE channels, layer groups from `lsct`, hidden groups hide their children, normal blend and opacity only; zip-compressed channels and other blend modes are not composited); with no overrides the file's own merged image is used. PSD placing is new: header size and resolution come from the file, the picture decodes to its composite. Link updates call `relinked`: keep rebuilds the view from the new file with the same overrides, use file's drops them.

### formdesign-model corners.rs, cmd/paths.rs · corners at anchor points
- refers-to: native/formdesign-model/src/corners.rs :: round_vertices, anchor_count, CornerAt; native/formdesign-model/src/item.rs :: Corner.each, Shape::to_path; native/formdesign-engine/src/cmd/paths.rs :: round_corners, expand_corners; native/formdesign-engine/src/tools/geo.rs :: editable_anchors, set_anchors
- kind: rationale
- logged: v0.26.0 · 2026-10-16

Designed from the live corners and Corner Options: a corner per anchor point, kinds round, inverted round, chamfer and inset (fancy draws as round). `Corner.each` holds one entry per anchor in the order `geo::anchors_of` numbers them (subpath by subpath; a closed subpath's repeated end point is not an anchor), so Direct Selection's picked anchors map straight onto it. The shape keeps its base geometry and the rounding is applied when the path is built, so it stays live: moving anchors keeps the corners while the anchor count is unchanged; adding or deleting an anchor clears them. Each joint trims its two segments by arc length (kurbo's inverse arclength), so a corner beside a curve meets the curve exactly, and the trim is capped at half of each segment so neighbouring corners cannot cross. Round uses the circular-arc cubic for the turning angle; inverted round is an arc centred on the anchor; inset is the square notch. A uniform Corner Options radius now rounds polygons, stars and paths too (it used to apply to rectangles only). Expand Corners bakes the geometry and clears the corner, the same as the other path commands that rebuild a shape.

### cmd/art.rs · Offset Path and Outline Stroke
- refers-to: native/formdesign-engine/src/cmd/art.rs :: offset_path, outline_stroke, outline_of, stroke_style, seam_mid
- kind: rationale
- logged: v0.26.0 · 2026-10-16

Offset Path and Outline Stroke (Object > Path). Both stroke the path with kurbo's stroker (caps, joins, miter limit, dashes) and clean the outline with i_overlay, the crate Pathfinder already uses. An offset is the shape united with a stroke twice the distance wide, or minus it for a negative offset; an open path gets the closed outline. Offset makes a copy above the original by default (`copy: false` changes the shape in place). Outline Stroke puts the stroke's outline in a new shape above the object when the object keeps something (a fill, text or a picture) and removes the stroke from the original; a plain unfilled path is replaced. The stroker drew a wrong join where a closed subpath starts (a sliver at a star's first tip, a rectangle's top edge offset unevenly), so `seam_mid` restarts every closed subpath halfway along its first segment before stroking, putting the seam where no join is drawn. Results are flattened to straight segments at 0.05 pt, as Pathfinder's are.

### cmd/art.rs, cmd/paths.rs, tools · Pathfinder pieces, Simplify, Smooth, Average, the corner widget
- refers-to: native/formdesign-engine/src/cmd/art.rs :: pathfinder_pieces; native/formdesign-engine/src/cmd/paths.rs :: simplify, smooth, average; native/formdesign-engine/src/tools/geo.rs :: corner_handles, radius_for, apply_corners; native/formdesign-engine/src/tools/select.rs :: direct (G::Corner); native/formdesign-engine/src/overlays.rs (corners)
- kind: rationale
- logged: v0.27.0 · 2026-10-16

The Pathfinder panel, Object > Path and live corners. Divide builds the arrangement incrementally: each new shape splits every existing piece into its inside and outside part and adds whatever of it no piece covered, so each face's owner is the topmost shape over it and takes that shape's fill. Trim keeps what of each shape is not covered by the shapes above it; Merge then unites trimmed pieces whose fills are equal; Crop intersects every shape with the front one and drops the front one; Outline is Divide with each face's fill moved to a 0.5 pt stroke. Every piece is a copy of its owner, so styles and layers follow; strokes are removed except by Crop and Outline. Simplify fits Béziers with kurbo's simplifier (angle threshold from the corner angle) and keeps the original when the fit would not reduce the anchor count; Straight Lines uses the Pencil's RDP. Smooth gives picked (or all) corner anchors handles along the neighbour chord, a sixth of it. Average moves picked (or all) anchors to their mean in spread coordinates, horizontal keeping x and vertical keeping y. Corner handles sit on each corner's arc midpoint (r / sin(half interior) minus r from the vertex along the bisector), at least 10 pt and 14 screen pixels inside; dragging inverts that distance into a radius applied to the dragged corner, or to every picked corner when the dragged one is picked, previewed from the saved document and committed as one undo step; Alt-click without moving cycles round, inverted round, chamfer.

### cmd/draw.rs · Spiral, Arc, grids, Reflect, Shear, Transform Each
- refers-to: native/formdesign-engine/src/cmd/draw.rs :: spiral, arc, grid, polar_grid, reflect, shear, each
- kind: rationale
- logged: v0.27.0 · 2026-10-16

The Spiral, Arc, Rectangular Grid and Polar Grid tools and Object > Transform, as commands (their options dialogs come from the signatures). A spiral is quarter-circle cubics (the 0.5523 circle constant), each radius the decay of the one before, its centre walked so consecutive quarters meet tangentially. An arc bows from a to b toward the corner chosen by the slope's sign, the control arms scaled by the slope; closed adds the two straight sides to the opposite corner. Grids are one open path each (lines, or rings and spokes), so a single stroke edit restyles them. Reflect mirrors across an axis through the selection's centre at any angle (rotate, flip, rotate back); Shear is an x or y skew about the centre; Transform Each applies scale, rotation, reflection and a move about each object's own centre. All three can work on copies.

### formdesign-render scene.rs · miter limit, arrowheads, aligned dashes
- refers-to: native/formdesign-render/src/scene.rs :: stroke, join_parts, aligned_dashes, path_end, arrowhead; native/formdesign-render/src/raster.rs :: stroke_of; native/formdesign-render/src/pdf.rs :: kstroke; native/formdesign-engine/src/cmd/prod.rs (SVG); native/formdesign-model/src/item.rs :: Stroke.miter, start_scale, end_scale, align_dashes
- kind: rationale
- logged: v0.28.0 · 2026-10-16

The Stroke panel. The renderer builds a stroke style in fifteen places, and only the item stroke has a person's miter limit, so the limit travels inside the join value ("miter 10") from that one site, and `join_parts` splits it where a style becomes a raster stroke, a PDF stroke or an SVG attribute; every other style keeps the plain join and the default of 4. Arrowheads were stored on strokes but never drawn: they are now drawn at the ends of open paths along the end tangent, sized by the stroke width times the start or end scale, filled in the stroke's paint (triangle, wide triangle, barbed, curved, solid circle and square) or stroked (simple, wide simple, circle, square, bar); the path is not shortened under them. Aligned dashes scale the pattern so a closed path holds a whole number of periods and an open path ends on a dash; aligning per segment between corners is not done, so this is the whole-path approximation.

### tools/draw.rs, cmd/art.rs · Curvature tool and Knife
- refers-to: native/formdesign-engine/src/tools/draw.rs :: curvature, resmooth; native/formdesign-engine/src/tools/mod.rs :: Pen.corners; native/formdesign-engine/src/cmd/art.rs :: knife
- kind: rationale
- logged: v0.28.0 · 2026-10-16

The Curvature and Knife tools. The Curvature tool shares the Pen's in-progress anchors and its finish rules (Enter or Escape ends an open path, clicking the first point closes it, changing tool or spread ends it); every click re-smooths all interior points with the Pencil's chord-based handles, so the curve changes shape as points are added, and Alt-click marks a corner kept without handles. Knife subtracts a 0.05 pt slit stroked along the given polyline from each crossed closed shape and turns every resulting piece into a copy of the original; it is a command with a points list (agents and the dialog) rather than a freehand canvas tool for now.

### table cells · fill opacity
- refers-to: native/formdesign-engine/src/cmd/table.rs :: set_cell; native/formdesign-render/src/scene.rs (cell fills)
- kind: rationale
- logged: v0.28.0 · 2026-10-16

From the user request "Opacity of a cell fill" (106 votes). Cell Options passes `fillOpacity` (0 to 100) into the cell's attributes with its other pass-through keys, so cell styles carry it the same way, and the renderer uses it as the solid brush's alpha; alternating row and column fills take it from the cell as well.

### path.shapeBuilder · regions under points
- refers-to: native/formdesign-engine/src/cmd/art.rs :: shape_builder, inside
- kind: rationale
- logged: v0.29.0 · 2026-10-16

The Shape Builder: a drag across regions merges them, Alt erases them, and the merged shape takes the style of the region where the drag began. The command takes the drag as a list of points. The regions are Divide's arrangement in paint order (each overlap owned by the upper shape), split into single faces; a face is hit when any point falls inside it by the even-odd test; hit faces are unioned (or dropped with mode erase) and every other face stays its own shape. The merged shape copies the owner of the face under the first point, which is what makes it red rather than blue in the test where the drag starts in the lower square.

### object.blend · steps between two objects
- refers-to: native/formdesign-engine/src/cmd/draw.rs :: blend, mix, mix_paint
- kind: rationale
- logged: v0.29.0 · 2026-10-16

The Blend (Specified Steps). Steps are copies of the first object at t = k / (steps + 1). When both paths have the same subpath and anchor counts the anchors and handles interpolate in world space (a true morph); otherwise the first object's outline moves and scales between the two bounding boxes, so a square to circle blend steps as squares (resampling to match anchors is open). Colours mix in CMYK when both are CMYK, in gray when both are gray, otherwise in RGB; stroke weight and opacity interpolate. The steps are spliced into the stacking list between the two objects, nearest-to-top last; the blend is not live (no spine, no editing the ends) and is undone as one step.

### object.blend · unlike shapes resampled (0.30.0)
- refers-to: native/formdesign-engine/src/cmd/draw.rs :: cubics, fractions, cut_at, matched
- kind: rationale
- logged: v0.30.0 · 2026-10-16

When the anchor structures differ but both are single subpaths, both open or both closed, each becomes a list of cubics. Closed ones are first given the same winding (signed area) and the second is restarted at its point nearest the first's start, mapped through the two bounding boxes (a square's top-left corner meets a circle at its upper-left diagonal, not its top). Each is then cut at the other's anchor arc-length fractions, so both have the same segments at the same fractions and corners land at the same fraction on the other shape; the steps interpolate the cubic control points. Splitting the longest segment until the counts matched (the first try) paired a square's sides with uneven arcs and the steps came out twisted. Several subpaths fall back to moving and scaling.

### widthProfile · variable-width strokes
- refers-to: native/formdesign-model/src/widths.rs; native/formdesign-render/src/scene.rs :: stroke; native/formdesign-engine/src/cmd/draw.rs :: width_profile; native/formdesign-engine/src/cmd/art.rs :: outline_stroke
- kind: rationale
- logged: v0.30.0 · 2026-10-16

The Width tool and width profiles. The profile lives in the item's `extra.widthProfile` (a preset name, or [at, left, right] entries with the sides as multiples of the stroke weight) so files without it are unchanged and no StrokeStyle literal had to change. The renderer draws such a stroke as a filled outline: each subpath flattened (tolerance 1 percent of the weight), widths interpolated by arc length with a smoothstep between entries, normals averaged at vertices with a miter factor capped at 4, open subpaths closed into one polygon, closed ones as an outer and an inner ring filled even-odd. Because it is a fill, raster, PDF and SVG all draw it with no exporter changes; dashes, caps, joins and stroke alignment do not apply to a width-profiled stroke. A flattened subpath whose last point repeats the first (Ellipse paths carry no ClosePath) drops the repeat, which removed a spike at the seam. Outline Stroke turns a profiled stroke into the same outline, filled even-odd. The canvas Width tool (dragging width points) is not built yet; the command sets profiles.

### effects · live distort and transform effects
- refers-to: native/formdesign-model/src/effects.rs; native/formdesign-render/src/scene.rs :: emit; native/formdesign-engine/src/cmd/draw.rs :: effect, expand_appearance
- kind: rationale
- logged: v0.31.0 · 2026-10-16

Effect > Distort & Transform and Stylize > Round Corners. The stack lives in the item's `extra.effects` as an ordered list of `{kind, ...params, on?}` so the shape itself never changes and every value stays editable; the renderer applies the list to the local path before fill, stroke, shadows and width profiles, so every exporter draws the result. Round Corners reuses corners.rs; Zig Zag puts ridges + 1 alternating normal offsets on each segment (corner or smooth through Catmull-Rom); Roughen displaces points spread at `detail` per inch by a seeded hash so a document renders the same every time; Pucker & Bloat moves anchors toward the centre and handles away by half the amount (negative gives spikes); Twist rotates densely sampled points by the angle scaled down linearly with distance from the centre; Transform repeats a scale, rotate and move about the centre `copies` times, adding each copy to the path. Expand Appearance writes the applied path into the shape and empties the stack. Hit testing, bounds and text wrap still use the plain shape (visual bounds that include effects are open).

### appearance · extra fills and strokes
- refers-to: native/formdesign-render/src/scene.rs :: appearance; native/formdesign-engine/src/cmd/draw.rs :: appearance, expand_appearance
- kind: rationale
- logged: v0.31.0 · 2026-10-16

The Appearance panel, where an object carries several fills and strokes, each with its own opacity and effects. The main fill and stroke stay where they are (every other tool and exporter already knows them); `extra.appearance` adds entries `{kind: fill|stroke, paint (the serialized Paint), opacity, weight, cap, join, dash, effects, above, on}`. Entries without `above` draw before the main fill, in list order, which is where the common wide under-stroke goes; entries with `above` draw after the main stroke. Each entry's effects apply after the object's own effect stack. Expand Appearance makes one plain object per entry (the stroke kept as a stroke), splices them under or over the original in the stacking list, groups them with it, and then bakes every remaining effect stack in the group. A stroke entry has no width profile or arrowheads; those stay on the main stroke.

### masks · opacity masks, clipping masks, isolated blending
- refers-to: native/formdesign-render/src/scene.rs :: emit (group branch); native/formdesign-engine/src/cmd/draw.rs :: mask_group, opacity_mask, clipping_mask, isolate_blending
- kind: rationale
- logged: v0.32.0 · 2026-10-16

Make Opacity Mask, Make Clipping Mask (and Draw Inside, which makes one) and Isolate Blending. All three are group options in the group's extra (`opacityMask` and `clipMask` hold the mask child's id, `maskClip`, `isolate`) so ungrouping, saving and the other tools need nothing new. Making one groups the selection in paint order and takes the topmost object as the mask. The renderer skips the mask child when drawing the children: a clip mask becomes a PushClip of its path (with its effects), so its own fill and stroke never draw; an opacity mask is drawn into its own op list and pushed as the existing luminance PushMask that raster and PDF already support (built for feathers and glows), with a white page-sized fill under it when clip is off so what lies outside the mask stays visible. Isolation is a PushOpacity(1.0) layer, which both backends turn into a transparency group. Release removes the option and leaves the group, so the mask becomes an ordinary visible child. Invert mask and editing the mask in place in the window are open.

### freeform · freeform gradients (points)
- refers-to: native/formdesign-render/src/scene.rs :: freeform; native/formdesign-engine/src/cmd/draw.rs :: freeform_gradient
- kind: rationale
- logged: v0.32.0 · 2026-10-16

The freeform gradient in Points mode. The command resolves each point's colour (a swatch or #rrggbb) to RGB once and stores `extra.freeform` as [u, v, r, g, b] in the object's bounds, so a later swatch edit does not change it (freeform stops are fixed colours). The renderer replaces the ordinary fill with a grid of solid cells clipped to the path: inverse-distance weighting with power `freeformSpread` (default 2), a cell size of about 3 device points capped at 96 cells a side, each cell grown by 30 percent on every side so antialiased edges overlap and no seams show. Plain fills keep raster, PDF and SVG output identical without a mesh-shading writer; the cost is size (up to 9,216 small fills per object in PDF). A PDF type 6 or 7 mesh shading is the better encoding and is open, as are Lines mode and on-canvas point editing.

### warp · Effect > Warp styles
- refers-to: native/formdesign-model/src/effects.rs :: warp, dense, WARPS
- kind: rationale
- logged: v0.33.0 · 2026-10-16

Effect > Warp (and Object > Envelope Distort > Make with Warp, which uses the same styles). Thirteen of the fifteen styles as one `warp` kind in the effect stack, with `bend` -100..100 and `horizontal`; fish and twist are left out (Twist already exists as its own effect). The path is sampled every 2 points and each point mapped in the bounds normalised to -1..1: Arc is a true polar bend (the width becomes an arc of bend times 180 degrees), Arch, Arc Lower and Arc Upper move points vertically by a parabola weighted by row, Bulge and the Shells scale distance from the centre line, Flag and Wave move by a sine of the column, Rise shears, Fisheye scales by the distance from the centre normalised so the corners sit at 1 (the plain unit circle missed every edge of a rectangle), Inflate and Squeeze scale both or one axis. Vertical mode swaps the axes before and after. The result is a polyline, so Expand Appearance gives many points; fitting curves back (Simplify) is the follow-up. Warping applies per object with its own bounds; a warp on a group as one envelope is open.

### repeat · Repeat radial, grid, mirror
- refers-to: native/formdesign-render/src/scene.rs :: repeat_xfs, emit (group branch); native/formdesign-engine/src/cmd/draw.rs :: repeat
- kind: rationale
- logged: v0.33.0 · 2026-10-16

Object > Repeat. A Repeat is a group whose `extra.repeat` holds the kind and its values; the renderer draws the group's children once per placement from `repeat_xfs`, composing each placement in spread space before the children's own transforms, so editing the original changes every copy at once. Radial turns `count` copies about a centre `radius` below the art (the default puts the art at the top of the ring); Grid steps by the art's size plus the gaps with optional mirroring of alternate rows or columns; Mirror adds a reflection across an axis at `angle` through a point `gap / 2` beyond the right edge. One object is grouped by grouping it with a temporary duplicate and removing the duplicate, since group() refuses a single item. Expand writes the copies as real children with the placement folded into their transforms through the group's world transform. Selecting and hit testing see only the original; on-canvas handles for the ring and grid are open.

### symbols · masters and instances
- refers-to: native/formdesign-engine/src/cmd/symbol.rs; native/formdesign-render/src/scene.rs :: symbol_master, emit (instance), Ctx.depth
- kind: rationale
- logged: v0.34.0 · 2026-10-16

The Symbols panel (New Symbol, place, Break Link, Redefine, delete). The document keeps `prefs.symbols` as name to master id; a master is the selection (grouped when it is several objects) detached from its spread with its world transform folded into its own, so it stays in `doc.items`, saves with the document and draws nowhere by itself (only snippet export prunes unplaced items, and it never sees masters). An instance is a Plain item with no paint whose rectangle is the master's bounds in the master's own coordinates and whose transform places it; the renderer draws the master through the instance's transform, so moving, scaling and rotating an instance carry the art, and a redefinition shows in every instance at once. Redefine centres the new art on the old one and refits every instance's rectangle; it refuses art that contains an instance of the same symbol, and the renderer stops at depth 6 for any other loop. Break Link duplicates the master into the instance's home with the instance's transform composed in. Not yet: effects and appearance on an instance apply to its invisible rectangle rather than to the drawn art, the Symbols panel in the window, symbol sprayer tools, 9-slice scaling.

### object.recolor · Recolor Artwork
- refers-to: native/formdesign-engine/src/cmd/draw.rs :: recolor, hsl_adjust
- kind: rationale
- logged: v0.34.0 · 2026-10-16

Recolor Artwork, reduced to its two common uses: swapping named colours and shifting the whole palette. Every object under the selection (groups walked) has its fill, stroke, extra appearance paints and freeform points resolved to RGB; a colour within `tolerance` percent per channel of a map entry's `from` takes the `to` paint as given, so mapping to a swatch name keeps the object linked to that swatch; otherwise, when a hue, saturation or brightness change is set, the colour moves through HSL and is written as a plain RGB colour (a swatch link is lost). The plan is built from a read-only pass and applied in one undo step. Gradient paints and gradient swatches are skipped (no single colour to resolve); harmony rules, the colour wheel and recolouring placed images are open.

### brushes · calligraphic and scatter
- refers-to: native/formdesign-model/src/widths.rs :: nib, outline_by; native/formdesign-render/src/scene.rs :: stroke (brush), along; native/formdesign-engine/src/cmd/draw.rs :: brush; native/formdesign-engine/src/cmd/art.rs :: outline_stroke
- kind: rationale
- logged: v0.35.0 · 2026-10-16

The Calligraphic and Scatter brushes. `extra.brush` holds the kind and its values. The width-profile outliner became `outline_by`, which asks a closure for each point's two half widths given its position and normal; profiles use it with the profile and the nib with the ellipse's extent along the normal (size across at `angle`, the other axis `roundness` percent), so a 45 degree flat nib draws thick downstrokes and thin crossings like a pen. Scatter draws a symbol's master at every `spacing` along the device-space path (flattened at 0.1, restarted per subpath, capped at 5,000 copies), centred on the path, scaled by `scale` and the view, turned to the path's direction unless `rotate` is false; it reuses the symbol depth guard. Applying a brush gives an unstroked object a 1 pt black stroke, because the stroke paints calligraphic strokes and gates drawing. Outline Stroke turns a calligraphic stroke into its filled outline (even-odd) and drops the brush. Pattern brushes, pressure, random size and spacing for scatter, and Expand Appearance for scatter are open.

Art brushes (`kind: art`, same release) stretch a symbol's art along the first subpath of the stroke: `Spine` flattens that subpath with its running length, and every non-group piece of the master is flattened, resampled at about 1/200 of the art's width (the closing edge too, so closed pieces stay bent), and mapped so x across the art's bounds becomes distance along the spine and y from the art's centre line becomes offset along the normal, times `width` percent and the view scale (`flip` mirrors it across the path). Each piece is drawn with its own fill and stroke, so a multi-colour symbol keeps its colours; gradients are laid over the bent bounds rather than bent.

### object.imageTrace · Image Trace
- refers-to: native/formdesign-engine/src/cmd/trace.rs
- kind: rationale
- logged: v0.36.0 · 2026-10-16

Image Trace (Black and White, and Limited Colors) followed by Expand. The placed image is decoded with the renderer's decoder (PDF and vector placements are refused), box-averaged down to `detail` pixels on the long side, and turned into masks: brightness under `threshold`, or one mask per colour of a k-means palette (12 rounds, seeded farthest-point first from a 4,000-pixel sample; seeding from evenly spaced pixels picked several near-whites on a mostly white image and fused the red and blue regions into one purple). Each mask's outline is followed along pixel edges into closed loops directed so holes come out reversed (nonzero fill works); loops under `noise` pixels of area are dropped; each loop is moved to its edge midpoints, smoothed twice with a 1-2-1 kernel, split at its farthest point (a closed polyline gives the simplifier a zero-length chord, which first collapsed every loop to a point), simplified by Ramer-Douglas-Peucker at `paths` pixels and closed with Catmull-Rom curves. Shapes are copies of the image frame turned into plain paths in the frame's local space through the image's content transform, stacked light to dark, grouped, with a clipping mask of the frame's shape when the image was cropped by it; the image is removed unless `keep`. Not yet: abutting rather than stacked colour regions, grayscale and photo presets, live (re-editable) tracing, outlines-only mode, colour by an existing swatch group.

### path.livePaint · Live Paint Bucket
- refers-to: native/formdesign-engine/src/cmd/art.rs :: live_paint, faces_of
- kind: rationale
- logged: v0.36.0 · 2026-10-16

The Live Paint Bucket, where the regions between overlapping shapes and crossing lines can be filled without building the shapes first. Shape Builder's arrangement became `faces_of`, which can also subtract cuts; Live Paint passes the selection's open paths (lines, arcs, pen paths) as 0.05 pt slits, the same blade Knife uses, so a line crossing a shape divides its region. Each point's face becomes a new plain shape filled with the swatch, spliced into the stacking list just under the lowest selected object so the outlines stay visible above the fills. It is a one-time fill, not a live paint group: moving a line later does not reflow the fills. Gap detection, painting edges (a stroke bucket) and a live group are open.

### envelope · Envelope Distort with Top Object and Mesh
- refers-to: native/formdesign-model/src/effects.rs :: envelope, coons_grid, envelope_of; native/formdesign-render/src/scene.rs :: emit (envelope); native/formdesign-engine/src/cmd/draw.rs :: envelope
- kind: rationale
- logged: v0.37.0 · 2026-10-16

Object > Envelope Distort (Make with Top Object, Make with Mesh, Release, Expand). Every leaf object under the selection gets the same `extra.envelope`: the frame (the art's combined bounds in spread coordinates), the grid size and the warped grid points in spread coordinates, so a group of separate objects bends as one piece; the renderer maps the object's path (after its effects) to spread space, moves every densely sampled point by bilinear interpolation in its grid cell, and maps it back. Top Object builds the grid as a Coons patch over the top shape's outline, its four sides running between the outline points nearest the corners of its bounds (so an ellipse's sides meet at its diagonals), sampled 16 by 16, and consumes the top shape; Mesh starts with an even grid moved by `moves`, and `moves` on an existing envelope edits it. Release drops the envelope; expand writes the bent outline into each path. Because the frame is stored in spread coordinates, moving an object after enveloping leaves it outside its frame; moving the whole envelope with its art and a canvas editor for mesh points are open, as are bending text glyphs and images (only their frames bend).

The pin-based warp is a third envelope kind, `puppet`: pins are [x, y, dx, dy] in spread points (a zero move holds the pin), and every point of a 16 by 16 grid over the art moves by the moving-least-squares rigid deformation of Schaefer, McPhail and Warren (2006), in complex form: weights 1 / distance squared, weighted centroids of the pins before and after, the best rotation normalised from the sum of conj(p) times q, then rotation about the centroid plus the moved centroid. One pin translates, two pins rotate rigidly about the still one, three or more bend the art between them. It shares the envelope's storage, so release, expand and moves edits apply; dragging pins on the canvas is open.

### character styles · several on the same text
- refers-to: native/formdesign-model/src/style.rs :: CHAR_STACK, char_stack_names, char_stack; native/formdesign-model/src/story.rs :: stack_char_style; native/formdesign-text/src/para.rs (run style chain); native/formdesign-engine/src/cmd/text.rs :: char_style_add, char_style_remove, style from selection; native/formdesign-interchange/src/idml/write.rs :: para (character ranges)
- kind: rationale
- logged: v0.38.0 · 2026-10-16

From the user request to apply several character styles to the same text (503 votes, the fourth most voted). A run keeps one style name, so the stack is written into it bottom first, joined by " + " (`CHAR_STACK`); no model type, file field or existing caller changes, and a run with one style is exactly what it was. Everywhere a run's style is resolved goes through `char_stack_names`, which splits the name, so each style's chain is layered in order and a later style wins only for what it sets (the paragraph's style below, the run's own overrides above). The composer resolved the run's style with its own direct `chain(cs)` lookup, which found no style named "Emph + Hot" and drew stacked text plain until it was changed. Add moves a style already present to the top, Remove keeps the others, Apply still replaces the whole stack with one style. IDML cannot stack, so IDML export writes the top style as applied and folds the lower styles into the range's local attributes, which keeps the look when the package is opened elsewhere. The window's Character Styles panel shows the combined name; a panel control to reorder the stack is open.

### underline and strikethrough · no colour drew nothing
- refers-to: native/formdesign-model/src/attrs.rs :: Deco::resolve
- kind: fix
- logged: v0.38.0 · 2026-10-16

Found while checking stacked styles: no underline or strikethrough was drawn anywhere, from a style or set directly. `underlineColor` and `strikeColor` have no default, so the stack lookup returned null, `Paint::from_value(null)` is `Paint::None`, and the renderer drew the line with a paint that has no brush. A missing or None colour now means the text's own colour, which is what the renderer's fallback was written for.

### tables · rounded corners, alt text and summary
- refers-to: native/formdesign-engine/src/cmd/table.rs :: options; native/formdesign-render/src/scene.rs :: text (table cells); native/formdesign-interchange/src/publish.rs (table HTML)
- kind: rationale
- logged: v0.39.0 · 2026-10-16

From the user requests for rounded table corners (233 votes) and alt text and summaries on tables (accessibility). Table Options takes `cornerRadius`, `alt` and `summary` into the table's own attributes (not table-style keys, so the style validator is untouched; a radius of 0 or less, or an empty string, clears them). The renderer clips the table's part in each frame to a rounded rectangle around that part's cells (the radius capped at half the smaller side), draws fills, edges, images and text inside the clip, then strokes the rounded outline in the table's border weight and colour, so the corner cells' square edges never show. A table split across frames rounds every part on all four corners; rounding only the outer corners of the first and last parts is open. HTML, EPUB and website exports write `alt` as the table's aria-label and `summary` as its caption; a Table structure element with the summary in tagged PDF is open.

### footnotes · stacked notes and document footnote options
- refers-to: native/formdesign-text/src/flow.rs :: place_note, note placement at the frame bottom; native/formdesign-render/src/scene.rs :: text (notes); native/formdesign-text/src/para.rs :: Context::footnote_label; native/formdesign-text/src/layout.rs :: footnote_number, footnote_label; native/formdesign-engine/src/cmd/refs.rs :: footnote_options
- kind: fix and rationale
- logged: v0.39.0 · 2026-10-16

Fix: two or more footnotes in one column were all placed at the same top (the frame bottom minus the column's total note height), so they printed over each other; each note now starts where the one before it ended, and the renderer draws the separator rule once per column instead of above every note (once the notes no longer overlapped, the extra rules showed as underlines). Options, from the Document Footnote Options and the user request for more footnote options (801 votes): `prefs.footnotes` holds the numbering style (the page-number formats plus a symbol sequence * dagger double-dagger section parallel pilcrow, doubled after six), the first number, and the prefix, suffix and separator around the number where the note begins (the reference in the text stays the bare number); `footnote_label` joined the layout context so the note label and the reference number can differ. Restarting numbers per page or section, footnotes in their own column count or spanning the frame, and run-in notes need the paging pass to know the page of each reference and stay open.

### tables · rows that split across frames
- refers-to: native/formdesign-text/src/flow.rs :: place_table (split_rows); native/formdesign-engine/src/cmd/table.rs :: options (splitRows)
- kind: rationale
- logged: v0.40.0 · 2026-10-16

From the most-voted user request, "Split table rows across pages and frames" (1,021 votes). With the table's `splitRows` on, a row that does not fit the space left in the frame is split at a line of text when at least one line of its cells fits: each cell keeps the lines whose leading, descent and bottom inset fit the room, the first part is placed as a row cut at the frame's foot, the remaining lines replace the cell's lines with the row's height re-measured, and the loop places the same row again after the frame break, under repeated header rows, so a row may run over several frames. Without the option the earlier behaviour stands (a row moves whole, and a row taller than a frame is lost to overset), which is why it is an option and not a default. Rows covered by a cell spanning several rows and rows with rotated cells are never split. Cell fills and strokes are drawn per part, so a split row shows a closing edge at the frame foot and an opening edge in the next frame; a per-row option and keep-lines-together settings are open.

The same request asks for continued headers. The table's `continued` text is composed in Basic Paragraph and placed as a full-width row above the repeated header rows in every frame after the first (`continued_row`). It is recorded with row index usize::MAX, so table styles, alternating fills, cell edges and cell hit testing (celltext.rs skips it) never treat it as a real row, and it draws as a plain bordered box. A paragraph or cell style for the label and an automatic table number are open.

### markdown import · pipe tables
- refers-to: native/formdesign-interchange/src/text.rs :: markdown, pipe_table, pipe_cells
- kind: fix
- logged: v0.41.0 · 2026-10-16

Found while testing split rows: Markdown pipe tables were placed as lines of text with their pipes. The importer now recognises a pipe row followed by a separator of dashes (colons and spaces allowed) and the pipe rows after it, and builds the table with the same `table_of` the CSV importer uses (first row as header when there are two or more rows). Bold and underscore markers inside cells are dropped rather than styled; column alignment from the colons is not applied yet.

### anchored objects · text wrap where the flow places them
- refers-to: native/formdesign-text/src/layout.rs :: layout_story_at, anchored_wraps
- kind: rationale
- logged: v0.41.0 · 2026-10-16

From the user request to make text wrap work for anchored objects placed before their anchor (299 votes). Wrap exclusions are built before the flow from objects' stored positions and skip the story's own anchored objects, whose real position is only known once the flow places their anchors, so a custom-positioned anchored object with wrap pushed no text aside. `layout_story_at` now flows once, takes every custom-positioned anchored object with a wrap mode, sets its bounds at the anchor point in the frame's coordinates (the same corner the renderer uses) grown by its offsets, adds them to the frames' exclusions and flows again, up to three passes and stopping when the anchored positions stop moving (text before the anchor can reflow and move the anchor itself). Text both before and after the anchor wraps, which is what the request asks for. Contour wrap on anchored objects uses the bounds; inline and above-line anchored objects are unchanged; vertical frames are skipped.

### footnotes · numbering restarts per page or section
- refers-to: native/formdesign-text/src/layout.rs :: DocCtx.notes, note_numbers, layout_story_at, footnote_number; native/formdesign-engine/src/cmd/refs.rs :: footnote_options (restart)
- kind: rationale
- logged: v0.42.0 · 2026-10-16

The reference number is composed into the text before the flow knows which page its note lands on, so restarting per page cannot be decided in one pass. With `prefs.footnotes.restart` page or section, layout_story_at flows, counts the placed notes in order per page (or per section start, from the page's section), stores ordinal to number in the context, and flows again; it repeats once more if a renumbered note moved page (a narrower or wider number can move a line), and stops when the numbering is stable. footnote_number reads the map before the continuous formula, so the reference, the note label, prefix, suffix and style all follow. Numbering is per story; numbering per page across stories needs a document-level pass and is open. Found while testing, and fixed in the same version: in a frame too short for its notes, a line's note grew the note area over the line itself, so the rule and notes overlapped the body text. After placing a line's notes the flow now checks the line against the new foot; if it no longer clears it and it is not the column's first line, its notes are taken back out (and their height off the column's total) and the flow restarts from that line in the next column, so a reference and its note move together. A first line keeps its notes even when they overflow, so a line whose note can never fit does not loop.

### cell styles · width and row heights
- refers-to: native/formdesign-text/src/flow.rs :: place_table (widths, heights); native/formdesign-engine/src/cmd/table.rs :: validate_cell_style; native/formdesign-engine/src/cmd/prod.rs (cell style edit signature)
- kind: rationale
- logged: v0.43.0 · 2026-10-16

From the user request to keep dimensions in table and cell styles (IDML cell styles cannot hold a row height or a column width). A cell style, or a cell's own attributes, may set `width` (the column's width, from any single-column cell in it, the last one read winning), `minHeight` (the row is at least this tall) and `height` (the row is exactly this tall, content or not); the flow applies them when it builds the column positions and the row heights, after content has been measured, so re-applying a style re-sizes every table using it. Values must be above 0 and are refused otherwise. Distributing a fixed table width when a style changes one column, and auto-fit of columns to content, are open.

### table cells · slanted header text
- refers-to: native/formdesign-text/src/flow.rs :: cell_rotation, cell_xf, place_table (slanted measure), table_row (slanted box); native/formdesign-engine/src/cmd/table.rs :: set_cell, validate_cell_style
- kind: rationale
- logged: v0.43.0 · 2026-10-16

From the user request for slanted table headers. A cell's `slant` (10 to 80 degrees, from Cell Options or a cell style) is carried through the existing rotation code as 1000 plus the angle, so CellOut and every consumer keep their types. The cell's text is composed on one unbroken line; the row is sized to the rotated text: (longest line plus the lean) times sin(angle), plus the line height times cos(angle), plus insets. table_row lays the lines in a strip just above the cell's top edge, moved along its baseline by the lean (line height times tan(angle), capped at half the cell width) so the glyph tops do not cross the left border, and cell_xf turns that strip about the cell's top-left onto its bottom-left corner. Borders stay rectangular and long labels at shallow angles run on over the next columns, as in spreadsheets; skewed cell borders, text editing directly inside a slanted cell in the window, and slanted text in IDML export are open.

### artboards · data in prefs, the tool moves rects
- refers-to: native/formdesign-engine/src/cmd/artboard.rs :: artboards, artboard_rect, find, export_pdf; native/formdesign-engine/src/tools/misc.rs :: artboard, artboard_at, set_artboard_rect; native/formdesign-render/src/scene.rs :: artboard_scene
- kind: rationale
- logged: v0.61.0 · 2026-10-17

Artboards (0.59.0 to 0.61.0) are a list of `{name, spread, rect}` in document prefs rather than items, so they never select, lock, stack or export as page content, and undo, save and IDML round trips carry them with no model change. The scene for one is the spread's own items cut to the rect, pasteboard included, with no parent page items, so an artboard shows whatever art lies under it. The Artboard tool (Shift+O, in the Page tool's group) works on spread coordinates: a press inside an artboard starts a move that previews through the gesture's `before` snapshot, so the outline follows live and one undo step is committed on release; a press elsewhere draws with the marquee overlay and adds `Artboard N` (first unused N) on release, and a click without a drag does nothing. Resize handles on the canvas, Delete with the tool, and artboards on parent spreads are open.

Since 0.62.0 the tool keeps `ToolState::artboard`, the artboard it last drew, moved or resized, cleared whenever the tool changes. Corners of any artboard are hit first (6 px), so a press on a corner resizes against the opposite corner (Rect::from_points, so dragging past it flips without going negative) and a press inside moves. Delete is the subtle part: command shortcuts are matched before the tool in `input::key`, and the window matches its own shortcut table before that, so both had to let Delete and Backspace through while the Artboard tool is current. The core only claims the key when an artboard is active; otherwise the Delete command runs as before.

### Mesh tool · points as shares of the local box
- refers-to: native/formdesign-engine/src/tools/misc.rs :: mesh, mesh_points, mesh_shares, mesh_box; native/formdesign-engine/src/overlays.rs :: overlays (mesh); native/formdesign-render/src/scene.rs :: mesh
- kind: rationale
- logged: v0.63.0 · 2026-10-17

A stored mesh point is a share of the box of the shape's local path after effects, because that is what the scene's `mesh()` reads; the tool maps the pointer back through `world_xf(item).inverse()` into that box, so rotated or scaled shapes drag correctly and the stored mesh stays independent of the item's transform. `mesh_shares` fills the even grid when no point was ever moved, so the first drag writes the whole `points` array once. Making a mesh from a click goes through `object.mesh` with the clicked object selected rather than a second copy of its defaults. Click-to-add rows and columns, per-point colour from the tool, and point tangents are open; colour a point with `object.mesh {point, color}`.

Since 0.64.0 a click inside a selected mesh calls `mesh_split`: it finds the gap holding the click along the means of the column lines (then the row lines), inserts a line at the click's fraction of that gap, interpolating both points and colours between the two neighbours, so the picture does not change until a new point is moved or coloured. The tool's `mesh_point` (the last pressed or created point) is what a fill swatch colours while the Mesh tool is current; `object.fill` checks it before changing the fill. Splitting close to an existing line exposed hairline seams in the renderer (quads grown only relative to their own size); they now also grow by one device pixel.

Since 0.65.0 Alt-click removes (`mesh_line_at`, `mesh_remove`): points are tested first (6 px), then the straight segments between neighbouring points (4 px), which are what the window draws, rather than the Catmull-Rom curves the renderer fills; on a mesh with moved points the two differ slightly, and hitting what is on screen is the better rule. Removal drops whole lines of points and colours, so the remaining points keep their places and colours.

### PDF mesh shading · Op::Mesh carries patches and quads
- refers-to: native/formdesign-render/src/scene.rs :: Op::Mesh, MeshPatch, flat_meshes, mesh; native/formdesign-render/src/pdf.rs :: mesh_pdf, export (mesh_quads); native/formdesign-render/src/sep.rs :: plate_ops, plate_used
- kind: rationale
- logged: v0.66.0 · 2026-10-17

The renderer's mesh surface is uniform Catmull-Rom over the points, which is exactly one bicubic Bezier patch per cell, so the PDF needs no approximation of shape: each cell's 4 by 4 net is the CR-to-Bezier matrix applied both ways. Colour is the catch: a PDF patch mixes its four corner colours bilinearly, which drew a star around a coloured inner point, while the raster mixes bicubically; cutting each cell into 4 by 4 sub-patches (de Casteljau, still exact in shape) with corners sampled from the bicubic colour brings poppler's render within a mean of 1.5 levels. The shading lives in a one-page PDF drawn as a form because krilla has no mesh shading of its own; pdf-writer was already in the lock through krilla. Op::Mesh keeps the quads as `fallback`, and `flat_meshes` swaps them in for every consumer that cannot use the patches (raster, SVG, plates, CMYK-only, PDF/A, PDF/UA, PDF/X), so those outputs draw the same op sequence as before.

Since 0.67.0 PDF/X and CMYK-only output keep the shading too, written in DeviceCMYK through the page's own `cmyk_color`, so the mesh and every other colour on a PDF/X page take the same conversion; only PDF/A, PDF/UA and separations still use the quads. Mesh point tangents (direction handles on mesh points) are deferred: the stored mesh has points and colours only, and the Catmull-Rom surface derives its tangents from the neighbours, so handles need a model change (a per-point tangent pair that overrides the derived one) and a matching renderer change.

### image.edit · an edited copy, never the original
- refers-to: native/formdesign-render/src/pixedit.rs :: Edit, Edited, edit, png_with_density; native/formdesign-engine/src/cmd/imaging.rs :: image_edit
- kind: rationale
- logged: v0.70.0 · 2026-10-17

Pixel edits leave the placed file as the source of truth. `image.edit` keeps that: it decodes the asset (or the linked file when the document holds only the link), applies crop, quarter turn, flip and tones in that fixed order in one pass, and writes `stem-edit.ext` beside a linked original or embeds the result when the original was embedded. A second edit of an edited copy strips the `-edit`/`-editN` suffix first, so the names read photo-edit, photo-edit2 rather than photo-edit-edit. The copy keeps the original's ppi (JPEG out with its JFIF density, PNG with a pHYs chunk written by hand, since the png encoder in the lock writes none), so effective resolution in Links does not change. The frame's content transform is shifted by the crop offset and recentred for a turn, so the kept area stays where it was on the page and a crop does not jump. The tones are deliberately simple and per channel (levels, exposure as 2^stops, a contrast curve that never inverts, saturation around Rec.709 luma, temperature as a red/blue shift) because the window's preview reproduces them in TypeScript; anything that needs a neighbourhood (sharpen, healing) belongs to the retouch item, not here. PDF, PSD and vector assets are refused with a pointer to Edit Original.

### image.retouch · healing, clone and red-eye strokes
- refers-to: native/formdesign-render/src/retouch.rs :: Stroke, Tool, apply, clone_or_heal, red_eye, Sums, retouch, preview; native/formdesign-engine/src/cmd/imaging.rs :: raster_of, relink_copy, strokes_of, image_retouch, image_retouch_preview
- kind: rationale
- logged: v0.71.0 · 2026-10-17

Strokes are points and a radius in shares of the picture (radius against the longer side) with a clone and heal offset in shares too, so `image.retouchPreview` on a 720 px copy and `image.retouch` on the full file draw the same marks; the dialog shows the engine's preview rather than a TypeScript port, because heal is a neighbourhood operation that would not stay in step. Dabs fall every quarter radius and the strongest coverage wins, so a slow and a fast stroke cover alike; each stroke samples a snapshot taken before it, so a clone never copies its own fresh paint. Heal is a mean-value blend, not a Poisson solve: the cloned texture plus the difference between the destination's and the source's light, both averaged over the same ring (weight 1 - coverage, within 1.5 radius, by summed-area tables). Two wrong turns on the way: a soft edge (full strength to half the radius) left a ring of the blemish where the brush was only partly on, so heal uses hardness 0.8; and an unweighted source mean reached the blemish through the offset and lifted the patch into a light disc. As with any healing brush, a source whose ring overlaps the flaw still smears it; the dialog's note asks for a clean area. Red-eye only moves pixels whose red is at least 1.5 times the green-blue mean (and above 60), easing in to 2 times, and pulls red to that mean, so eye whites and skin inside the brush are untouched. `image.edit`'s read and relink were split into `raster_of` and `relink_copy` so both commands write copies and relink the same way.

### undo per agent turn · DocState::record
- refers-to: native/formdesign-engine/src/session.rs :: DocState::record, turn_mark, Session::turn, execute, group, AGENT_TURN; native/formdesign-engine/src/tools/mod.rs :: commit; native/formdesign-core/src/core.rs :: Core::call
- kind: rationale
- logged: v0.73.0 · 2026-10-17

The engine cannot see an agent's turn, so the host names it: any request may carry `turn`, which `Core::call` puts on the session for that request alone and clears after (a person's request between two agent requests therefore never inherits it). The three places that used to push undo snapshots (command execute, `group` for batches, the tool commit) now go through `DocState::record`, which joins a change to the top entry only when `turn_mark` names the same turn and the top entry is the one the mark points to, compared by the entry's document `Arc` rather than by index: `UNDO_LIMIT` drops the oldest entries with `remove(0)`, which shifts indices, and an index check would then have let a turn swallow a person's newer edit. The joined entry keeps the state from before the turn's first change, which is all Undo needs, and is relabelled Agent Turn on the second change, so a one-command turn still reads as that command. Anything else that reaches the top (a person's edit, Undo, another turn) breaks the run, and Redo restoring the turn's entry lets the same turn continue on it. A batch inside a turn works because its inner commands join (or push and are truncated) before `group` records once. Failed commands restore the document as before and record nothing.

### layout.pages.import · pages from another document
- refers-to: native/formdesign-engine/src/cmd/layout.rs :: source_doc, import_parent, pages_import; native/formdesign-engine/src/transplant.rs :: Mapper::frames
- kind: rationale
- logged: v0.75.0 · 2026-10-17

The import is one `repaginate`: the closure splices copies of the picked pages (new ids, parents mapped, overrides dropped) into the flat page list, shifts the carried items after the insert point, and transplants each source item with the shift that makes it page-local before pushing it onto `carried` at its new page, so `arrange` lays the pages into this document's spreads (a single-page source arrives as facing spreads in a facing target) and places every item by the same rule. Which page an item belongs to uses repaginate's own rule, the page under the centre of its bounds, so an item straddling a spread goes where repaginate would put it. The transplant mapper gives every text frame a story of its own (right for the clipboard, where frames are copied one by one); here two frames of one story would each have carried the whole text, so the mapper now records the frames it carries and the import threads them back into one story in the source's frame order, removing the duplicate stories and anything anchored in them. Layers are created by name before any item moves, because the mapper falls back to a layer with the same numeric id, which in another document can be an unrelated layer. Parents are reused when this document has one with the same label (reusing keeps the target's look) and otherwise copied, bases first, under the source prefix or the next free letter. Section starts on imported pages come along, so the pages after the inserted block continue that section's numbering. Move edits the other document directly and records an undo entry in its own history (`DocState::record`), because `execute` only records for the active document. Files are read but never written: .idml through the interchange reader, .fdes by taking document.fdoc out of the zip.

### image.adjust · live adjustments as a view picture
- refers-to: native/formdesign-render/src/pixedit.rs :: Adjust, apply_adjust, curve_lut, adjusted, adjusted_preview; native/formdesign-render/src/scene.rs :: Graphic image op (shown); native/formdesign-engine/src/cmd/imaging.rs :: adjust_of, adjust_json, adjust_source, set_adjust, refresh_adjust, image_adjust, image_adjust_preview, relinked; native/formdesign-engine/src/cmd/swatch.rs :: links list (views)
- kind: rationale
- logged: v0.76.0 · 2026-10-17

Two designs were open: give `Op::Image` an adjustment field and teach every consumer (raster, PDF, separations, the GPU canvas, book and preflight passes) to apply it, or reuse the placed-layers precedent, where the frame keeps its settings plus a derived view picture and the scene draws that view instead of the file. The second was taken: one line in the scene makes every output show the adjustments, and the settings stay editable because the view is only ever rebuilt from them. The scene's order is adjust view, then layer view, then file, and the adjust view is built from the layer view when there is one, so the two stack. Each rebuild makes a new asset id rather than overwriting the old one, because the renderer caches decoded pictures by id and Undo brings the old document (and its old view) back; the old view is removed only when no other frame (a duplicate) still shows it. `refresh_adjust` runs after Edit Image, Retouch Image, a layer change and a link update, so the view always follows the picture underneath. The cost is document size: the view is embedded, as layer views are. The curve is monotone cubic (Fritsch-Carlson), so a curve that only rises never folds back; the dialog draws it with a TypeScript port of the same function, but its preview of the picture is the engine's (`image.adjustPreview`), since hue and the curve would otherwise need a second implementation kept in step.

### file.recovery · stale snapshots never come back over a newer save
- refers-to: native/formdesign-engine/src/cmd/file.rs :: recovery_save, recovery_open
- kind: fix
- logged: v0.85.5 · 2026-11-10

A snapshot was removed only by `file.recovery.save`, and only for a document still open and clean, so a document saved or closed after the 60 s autosave left its `<uid>.fdoc` behind and the next launch reopened it, dirty and holding the original path; saving it wrote the older content over the newer file. `recovery_save` now also removes every `<number>.fdoc` (and its `.json`) whose uid is not an open dirty document, and `recovery_open` skips and removes a snapshot whose source file was written after it. The backend calls `file.recovery.save` only while something is dirty, so a save of the last dirty document is cleaned up by the open-time check until the backend calls it on every tick. Checked with `cargo check -p formdesign-engine`; the relaunch sequence was not run.

### art.rs · drop_text · a text frame made plain leaves its story
- refers-to: native/formdesign-engine/src/cmd/art.rs :: drop_text, pathfinder, pathfinder_pieces, live_paint, shape_builder, knife, outline_stroke, offset_path; native/formdesign-engine/src/cmd/paths.rs :: compound, convert; native/formdesign-engine/src/cmd/draw.rs :: blend_into, expand_appearance
- kind: fix
- logged: v0.85.5 · 2026-11-10

These commands set a text frame, or a duplicate of one (which `ops::duplicate` gives a fresh story), to `ItemKind::Plain` without taking it out of its story. The story kept the shape as its frame, laid out overset with no text frame, and stayed visible to find, preflight, exports and IDML; Smart Text Reflow then picked it after typing and could thread new pages onto the shape until the page limit. `drop_text` removes the frame from `story.frames` and, when the list is empty, removes the story and its anchored items, the same steps as `Doc::remove_item`; each command calls it right before the kind change. Trace Image needs a placed image, so it never meets a text frame. Checked with `cargo check -p formdesign-engine`; not run through the app.

### text caret · clamped before use, dropped after commands that rewrite a story
- refers-to: native/formdesign-engine/src/cmd/text.rs :: insert_at_selection, text_delete; native/formdesign-engine/src/cmd/review.rs :: change_one, change_all, note_delete, note_to_text; native/formdesign-engine/src/cmd/xml.rs :: import_xml; native/formdesign-engine/src/cmd/file.rs :: file_place
- kind: fix
- logged: v0.85.5 · 2026-11-10

Accept or Reject Change (one or all), deleting a note or converting it to text, Import XML and placing a text file into a frame edited a story and left the caret where it was. After Reject All removed tracked insertions at the end of a story, the caret sat past the end; a word delete then read `chars[k - 1]` with `k` beyond the text and panicked, and typing went to the wrong place. Typing and `text.delete` now clamp the selection to `story.len()` first. The review commands drop a text selection in a story they changed (the two "All" commands drop any text selection once they changed something), Import XML drops it once it placed anything, and placing text selects the frame as placing an image does. Checked with `cargo check -p formdesign-engine`; not run through the app.

### find.rs · Change All with a format-only find
- refers-to: native/formdesign-engine/src/cmd/find.rs :: matches, change
- kind: fix
- logged: v0.85.5 · 2026-11-10

With an empty `find` and a `findFormat`, `matches` gave each matched run its own text as the replacement, so Change All deleted the run and put the same text back: `change` was ignored and the reinserted text took the formatting before it, losing the matched format. The format branch now replaces with `change` and keeps the matched text only when `change` is absent; a format-only find with neither `change` nor `changeFormat` is refused, since it could only strip formatting. Checked with `cargo check -p formdesign-engine`; not run on a document.

### art.rs · anchored_release · markers deleted from the end
- refers-to: native/formdesign-engine/src/cmd/art.rs :: anchored_release
- kind: fix
- logged: v0.85.5 · 2026-11-10

The release removed each object's one-character inline marker by position, in reverse selection order. When the selection listed the later object first, the earlier marker went first, the later one moved down by one, and the delete at its old position removed a real character while the object stayed anchored and was also put on the spread. The plan is now sorted by story and position and deleted from the end. Checked with `cargo check -p formdesign-engine`; not run on a document.

### clip.rs · the clipboard with a caret in a table cell
- refers-to: native/formdesign-engine/src/cmd/clip.rs :: take, do_paste
- kind: fix
- logged: v0.85.5 · 2026-11-10

`take` and `do_paste` looked only at `selection.text`. With a cell caret (`selection.cell_text`), Paste made a new text frame on the first spread and moved the selection to it, and Copy and Cut answered "nothing to copy". A text clip pasted with a cell caret now goes through `insert_at_selection`, which already types into cells; Copy and Cut of a selected cell range slice the cell's paragraphs (through a scratch story, as `celltext` does) into a text clip, and Cut deletes it through `text.delete`, which handles cells. A clip of objects still pastes onto the spread. Checked with `cargo check -p formdesign-engine`; not run through the app.

### object.rs · thread · only text frames and empty frames take a thread
- refers-to: native/formdesign-engine/src/cmd/object.rs :: thread
- kind: fix
- logged: v0.85.5 · 2026-11-10

`ops::thread` turns `to` into a text frame, and the handler checked only that `to` existed. A group or multi-state object lost its kind while its children still named it as their group, so they were never drawn, selected or deleted; a graphic frame's picture was dropped silently. The handler now takes as `to` only a text frame, an empty closed plain frame or an empty closed graphic frame, and refuses anything else with a message. Checked with `cargo check -p formdesign-engine`; not run on a document.

### prod.rs · rename_table_refs · renaming a table or cell style
- refers-to: native/formdesign-engine/src/cmd/prod.rs :: table_style_edit, rename_table_refs
- kind: fix
- logged: v0.85.5 · 2026-11-10

`table_style_edit` wrote `rename` straight into the style's name: no `style_key`, no duplicate check, and every table, cell and table style that named the old style kept the old name and lost its styling. The rename now goes through `Styles::rename` (which also moves based-on and next links), and `rename_table_refs` walks every paragraph with `walk::paras_where` (so tables in cells and footnotes too): a table style rename updates `Table.style`; a cell style rename updates `TableCell.style`, the five region keys (`headerCellStyle` and the rest) in each table's attrs, and the same keys in every table style. Checked with `cargo check -p formdesign-engine`; not run on a document.

### layout.rs · section starts after Duplicate Spread and Move Pages
- refers-to: native/formdesign-engine/src/cmd/layout.rs :: duplicate_spread, pages_move
- kind: fix
- logged: v0.85.5 · 2026-11-10

Unlike `insert_pages` and `pages_import`, these two never touched `doc.sections`, so after inserting a spread's copy (or reordering pages) a section start stayed on its old page index and the numbering restarted on the wrong page. Duplicate Spread now moves every start at or after the insert point (never the first, at 0) on by the inserted page count. Move Pages sends every start other than 0 through the same index map as the pages, sorts the list and drops a start that lands on another. Checked with `cargo check -p formdesign-engine`; not run on a document.

### imaging.rs · layer views shared by duplicated frames
- refers-to: native/formdesign-engine/src/cmd/imaging.rs :: drop_view, apply_layers
- kind: fix
- logged: v0.85.5 · 2026-11-10

A duplicate carries the original's `extra.layers.view` asset id. `apply_layers` rebuilt the view under that same id, so a layer change on the copy also changed the original, and `drop_view` removed the shared asset, leaving the original on the full file with its overrides still listed. A rebuilt view now gets a fresh id (as adjustment views do) and the old one goes through `drop_view`, which removes a view only when no other frame names it; the fresh id also keeps the renderer's decoded-picture cache, keyed by id, from showing the wrong version after Undo. Checked with `cargo check -p formdesign-engine`; not run with a layered file.

### xml.rs · parse_children · numeric character references
- refers-to: native/formdesign-engine/src/cmd/xml.rs :: parse_children
- kind: fix
- logged: v0.85.5 · 2026-11-10

quick-xml 0.38 reports `&#233;` and `&#x2014;` as `Event::GeneralRef`, and the arm mapped only the five named entities and put "" in for the rest, so Import XML dropped every numerically escaped character. The arm now tries `BytesRef::resolve_char_ref` first and falls back to the named entities. Checked with `cargo check -p formdesign-engine`; not run on a document.

### layout.rs · delete_pages · deleted objects go through remove_item
- refers-to: native/formdesign-engine/src/cmd/layout.rs :: delete_pages
- kind: fix
- logged: v0.85.5 · 2026-11-10

The objects of deleted pages were removed by hand (children, story frame, empty story, item), skipping the parts of `Doc::remove_item` that remove a dropped story's anchored objects and the object's hyperlinks and article entries. Anchored objects then stayed in `doc.items` with `anchored_in` naming a missing story and still showed in the button and form lists and in find. Each doomed object now goes through `remove_item`; it is already off every spread, so `detach_from_home` does nothing and the rest of the cleanup runs. Checked with `cargo check -p formdesign-engine`; not run on a document.

### table.rs · each_delete · overlapping row and column ranges
- refers-to: native/formdesign-engine/src/cmd/table.rs :: each_delete, each
- kind: fix
- logged: v0.85.5 · 2026-11-10

Delete Row and Delete Column ran once per selected range, highest start first, and the selection keeps overlapping ranges (only identical ones are merged). After rows 3 to 4 went, the range "2 to 3" removed row 2 and the old row 5. `each_delete` merges overlapping and adjacent ranges on the deleted axis into disjoint ones, writes them back as the selection and then runs `each` as before. Checked with `cargo check -p formdesign-engine`; not run on a table.

### prod.rs · change_case · one character at a time
- refers-to: native/formdesign-engine/src/cmd/prod.rs :: change_case
- kind: fix
- logged: v0.85.5 · 2026-11-10

Story positions count characters, so a run was replaced only when its changed form kept the same count; one letter whose case form is longer (ß, the ﬁ ligature, a dotted capital I) left the whole run unchanged without an error. Each character now takes its mapped form when that form is one character and stays as it is otherwise, so the length holds and the other letters change. Checked with `cargo check -p formdesign-engine`; not run on a document.

### trace.rs · trace · colours mode on a transparent picture
- refers-to: native/formdesign-engine/src/cmd/trace.rs :: trace, kmeans
- kind: fix
- logged: v0.85.5 · 2026-11-10

`kmeans` stops seeding when there is no opaque pixel to sample and returns one centre, but `trace` built its colour order from the requested count and indexed missing centres, a panic on a fully transparent picture. The order now uses the count `kmeans` returned, and such a picture ends in the existing "nothing to trace" error. Checked with `cargo check -p formdesign-engine`; not run on a picture.

### text.rs · style_edit · based-on cycles through other styles
- refers-to: native/formdesign-engine/src/cmd/text.rs :: style_edit
- kind: fix
- logged: v0.85.5 · 2026-11-10

The check refused `basedOn` only when it named the style itself or when the chain was already a loop, so with A based on B, basing B on A was accepted; resolution survived through its guard, but .fdoc and IDML carried a circular BasedOn. The check now follows `based_on` from the new base, up to 32 steps, and refuses when it meets the edited style or does not end. Checked with `cargo check -p formdesign-engine`; not run on a document.

### xml.rs · tag names checked in Tag Text and Map Styles to Tags
- refers-to: native/formdesign-engine/src/cmd/xml.rs :: tag_text, map_style, valid_name
- kind: fix
- logged: v0.85.5 · 2026-11-10

Only `new_tag` and `tag_items` called `valid_name`; `tag_text` and `map_style` added any string to the tag list, and Export XML wrote it as an element name (`<body text>`), a file no parser reads. Both now refuse a name `valid_name` rejects, with the message Tag Frame gives. Checked with `cargo check -p formdesign-engine`; not run on a document.

### generate.rs · index_fold · index order and heads for accented topics
- refers-to: native/formdesign-engine/src/cmd/generate.rs :: index_build, index_fold
- kind: fix
- logged: v0.85.5 · 2026-11-10

The index walked topics in byte order of the lower-case key and made the head letter with `to_ascii_uppercase`, so "Émile" came after "Zola" under a lower-case "é". `index_build` now orders topics on `index_fold` (lower case with common Latin accents folded, the table `formdesign-core/src/spell.rs::fold` uses plus a few letters; no normalization crate is linked), ties broken by the plain key, and takes the head from the folded first letter with full Unicode upper case. `index.list` keeps its order. Letters outside the table still sort by code point. Checked with `cargo check -p formdesign-engine`; not run on a document.

### table.rs · insert_rows · footer rows keep their place
- refers-to: native/formdesign-engine/src/cmd/table.rs :: insert_rows
- kind: fix
- logged: v0.85.5 · 2026-11-10

Footer rows are the last `footer_rows` rows, and `insert_rows` adjusted only `header_rows`, so a row inserted below the last footer row became the footer and the real footer turned into a body row. The body end is taken before the insert, and `footer_rows` grows by the inserted count when the insert point is past it (inside the footer or after it); rows inserted right above the first footer row stay in the body. Checked with `cargo check -p formdesign-engine`; not run on a table.

### file.rs · page_list · page names with a hyphen
- refers-to: native/formdesign-engine/src/cmd/file.rs :: page_list
- kind: fix
- logged: v0.85.5 · 2026-11-10

Each part of a page range was split at its first hyphen before it was tried as a name, so with the section prefix "A-" the page "A-3" read as the range "A" to "3" and failed. A part is now first looked up whole as a page name and read as a range only when that fails. Checked with `cargo check -p formdesign-engine`; not run on a document.

### object.rs · align · unknown edges refused
- refers-to: native/formdesign-engine/src/cmd/object.rs :: align
- kind: fix
- logged: v0.85.5 · 2026-11-10

The edge match ended in a catch-all vertical-centre arm, so "Left", "centre" or a typo centred the objects vertically. `align` now takes left, hcenter (or center), right, top, vcenter (or middle) and bottom, and refuses anything else with the list. Checked with `cargo check -p formdesign-engine`; not run on a document.

### table.rs · sort_rows · exact-height flags move with their rows
- refers-to: native/formdesign-engine/src/cmd/table.rs :: sort_rows
- kind: fix
- logged: v0.85.5 · 2026-11-10

Sort Rows remapped cells and `heights` but not `exact`, so the "exactly" height mode stayed with the row position instead of the row's content. `exact` is filled out to one flag per row and remapped with the same map as `heights`. Checked with `cargo check -p formdesign-engine`; not run on a table.

## v0.99.2 · kept references, text flow and exports (2026-12-25)

- The picture cache is keyed by the data's address, page and PDF scale, and each entry holds a `Weak`; `Images::forget` and its three calls are gone.
- A deleted page leaves its link with an empty anchor, marks its button action `pageGone` and removes its bookmark. Preflight reports both as `missingDestination`.
- Text hyperlink ranges follow command edits and canvas tool gestures; a change in several places is mapped stretch by stretch.
- Data merge takes every record asked for, paginated in blocks of 500. A source holds up to 100,000 rows or 32 MB of cell text; one merged document stops at 200,000 objects or 512 MB of pictures and says where to go on. The limits are constants in `cmd/generate.rs`. The rows live in `Doc.data_rows` (`dataRows`) so undo steps do not copy them; rows in the old place (`prefs.dataMerge.records`) still read. FormDesign 0.99.1 opens a newer file but drops `dataRows` when it saves it.
- A running header shows the first heading that starts on its page, or the last when its variable says `use: last` (Heading On Page in Define Text Variables). The layout collects the headings (`DocLayout.heads`) for the web view, the variable list and HTML and EPUB export; `Doc::running_header` is gone.
- IDML carries hyperlinks, bookmarks, text anchors, index entries and object, cell and table styles; what it has no attribute for travels in the style's Label. Element names follow the IDML 15.0 schema; not opened in another application.
- IDML export warns for cross-references (plain text there) and links it cannot write; fixed-layout EPUB warns for an anchor in overset text.

