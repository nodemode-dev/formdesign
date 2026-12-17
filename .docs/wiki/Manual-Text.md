# Text

Typing, styling and checking text, tables and long documents. Part of the [[User-Manual]].

## Typing and threading

1. Pick the Type tool (`T`), drag a frame and type, or click into an existing frame.
2. To continue a story in another frame, select the frame's out port and click the other frame.
3. When typing, pasting or placing runs a story past its last frame, Smart Text Reflow adds pages with a threaded frame; one Undo removes them with the edit.

Type > Fill with Placeholder Text fills a frame with sample text. The Type on a Path tool (`Shift+T`) puts type along any line, shape or path; Type > Type on a Path > Options... sets where it sits.

## Formatting

- The **Character** (`Ctrl+T`) and **Paragraph** (`Alt+Ctrl+T`) panels and the control bar set fonts, sizes, leading, tracking, indents, spacing, hyphenation and keep options. The composer is Knuth-Plass.
- **Type > Paragraph Options...** and **Character Options...** hold every setting in one place: justification, hyphenation, keeps, drop caps, rules and shading, span and split columns, optical margin alignment, balanced ragged lines, direction, bullets and numbering, nested and GREP styles (entered as JSON for now).
- **Type > OpenType...** turns ligatures, fractions, ordinals, stylistic sets and figure styles on and off. **Change Case...**, **Clear Overrides**, **Find/Replace Font...** and **Find More Fonts...** are in the same menu.
- **Type > Auto Style** styles the text with the model provider from Preferences > AI.

## Styles

The Styles tab switches between paragraph, character and object styles. Click a style to apply it; a plus sign marks local overrides; the buttons make a style from the selection, redefine it, edit its options or delete it. `F11` and `Shift+F11` open it on paragraph and character styles, `Ctrl+F7` on object styles. Type > Load Styles... brings styles from another `.fdes`, `.fdoc` or IDML file; Type > New Style Group... files styles under a group; Type > Bulleted and Numbered Lists > Define Lists... names a list so numbering continues across stories.

## Glyphs, Tabs and the Story Editor

- **Glyphs** (`Alt+Shift+F11`): every character of the font, by set; click one to insert it.
- **Tabs** (`Shift+Ctrl+T`): click the ruler to add a stop, drag to move it, drag it off to remove it; set alignment, position, leader and the align-on character.
- **Story Editor** (Edit > Edit in Story Editor, `Ctrl+Y`): the story as plain text, one paragraph per line, with each paragraph's style on the left and a red Overset line where the text runs past the last frame.

## Find/Change

Edit > Find/Change... (`Ctrl+F`) opens a window that stays beside the page. Tabs: **Text** (words, with the @ menu for tabs, returns, dashes and wildcards), **GREP** (regular expressions, `\r` for a return, `$1` in Change To), **Glyph** (one character in one font) and **Object** (frames by kind, fill, stroke, opacity, layer or object style). Find Format and Change Format restyle what is found. Find All lists matches; Find Next (`Alt+Ctrl+F`), Change, Change All and Change/Find step or replace, and Change All is one undo. The Query menu holds ready-made clean-ups and the queries you save.

## Spelling

- Edit > Spelling > Check Spelling... (`Ctrl+I`) steps through unknown words with suggestions: Change, Change All, Skip, Ignore All, or Add.
- Dynamic Spelling underlines misspelled words in red as you work.
- Dictionary... lists the document's own words and hyphenation exceptions.
- Language Dictionaries... gets a dictionary for another language from the LibreOffice project, or installs a Hunspell `.aff` and `.dic` pair. US English is built in. Hyphenation is English only.
- Edit > Autocorrect... and Enable Autocorrect fix common typing as you go.

## Review

The Track Changes panel turns tracking on and lists every insertion and deletion with its author and time; accept or reject each, or all. The Notes panel adds notes at the cursor. The Conditional Text panel makes conditions, applies them to text and shows or hides each, so one document can hold several versions of its copy. File > Share for Review... and Import PDF Comments... bring other people's comments in.

## Tables

Click into text and use the Table panel (`Shift+F9`) or Table > Insert Table... (`Alt+Shift+Ctrl+T`), or Table > Convert Text to Table.... With the cursor in a table, the panel and the Table menu set header and footer rows, sizes, fills, insets, borders, alternating fills, and table and cell styles, and insert, delete, merge and sort. In a cell, `Tab` and `Shift+Tab` move between cells, `Tab` in the last cell adds a row, and `Escape` leaves the table. A CSV file or an Excel workbook placed with File > Place becomes a table.

## Long documents

- **Links**: Type > Hyperlinks & Cross-References links text or objects to web or email addresses, pages or anchors, and inserts cross-references; Update Cross-Reference refreshes them. Bookmarks become the PDF's outline.
- **Text variables**: Type > Text Variables > Define... and Insert Variable (custom text, chapter number, running header, dates, file name).
- **Notes**: Type > Insert Footnote and Insert Endnote.
- **Contents and index**: Layout > Table of Contents... and Update Table of Contents; Window > Type & Tables > Index (`Ctrl+U`) marks topics and generates the index.
- **Data merge**: Window > Utilities > Data Merge loads a CSV or tab-separated file, inserts `<<Field>>` placeholders and makes a new document with pages repeated for each record; a frame labelled `<<@Photo>>` gets the picture whose path is in the Photo field.
