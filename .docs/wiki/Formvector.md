# formvector

formvector is the vector library the form apps share. FormDesign uses one thing from it: `openVectorEditor` (`ui/kit/embed.ts`), the whole drawing editor that New Artwork and Edit Artwork open. Its source lives in formai-binaries (`formvector/`), and each release publishes `formvector-<version>.tar` and `SHA256SUMS` on the tag `formvector-<version>`. FormDesign keeps no copy in git. It pins one archive by hash and builds it with the window.

| File | What it does |
| --- | --- |
| `frontend/formvector.json` | The pin: `version`, `asset`, `sha256`, and the record's other fields copied from formai-binaries |
| `setup/formvector.py` | Fetches the pinned archive, checks its sha256, unpacks it into `frontend/vendor/formvector/` |
| `setup/formvector_update.py` | Finds a newer release, verifies it and moves the pin |
| `frontend/vendor/formvector/` | The unpacked library, gitignored, with a `.formvector-sha256` stamp |
| `frontend/vite.config.ts`, `frontend/tsconfig.json` | Resolve `@formai/vector/<path>` into the vendor folder |
| `frontend/package.json` | `predev`, `prebuild`, `pretypecheck` and `predemo` run the script |
| `frontend/src/features/artwork/library.ts` | The only import of it, by `import.meta.glob`, so it is a chunk of its own that loads when an artwork is first opened |

## What it needs

The drawing editor arrived after formvector 0.6.0. With 0.6.0 pinned the window builds and everything but the editor works: New Artwork says that this build has no drawing editor, and agents, placed `.svg` files and every export are not affected, because the shapes are made by the layout core. The pin has to name a release that holds `ui/kit/embed.ts` before FormDesign is released with artwork.

The browser demo pages are built without the library (`noDrawing` in `vite.demo.config.ts`): they replay an engine that cannot make new artwork.

## Moving the pin

Run the `formvector update` workflow from the Actions tab, or by hand:

1. The release must be published in formai-binaries: the tag with its archive, record and `SHA256SUMS`.
2. `python3 setup/formvector_update.py --apply` downloads all three, goes on only when they agree, and moves the pin and the version in `NOTICE.md` and `THIRD-PARTY-NOTICES.txt`.
3. `npm run build` in `frontend/`, then draw, save, reopen and edit an artwork in the window, and look at it.
4. Commit it as `build(formvector): pin formvector <version>`.

A sha256 mismatch means the pin and the archive disagree: nothing is installed. Use the archive the release published; never edit the hash to whatever was downloaded.

## Before a release is tagged

`FORMVECTOR_ARCHIVE=/path/to/formvector-<version>.tar python3 setup/formvector.py` reads a local archive instead. The pin must hold that archive's sha256, so put it in `frontend/formvector.json` first and do not commit it: CI fetches from the release.
