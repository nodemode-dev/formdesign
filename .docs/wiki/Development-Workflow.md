# Development Workflow

How changes are made to FormDesign. The branch model, commit format and version sites are in `.docs/BRANCHING.md`; this page covers the working rules.

## Before you edit

1. Read the `HASHOUT_LOG.md` of the folder you are changing: `backend/HASHOUT_LOG.md`, `frontend/HASHOUT_LOG.md`, `native/HASHOUT_LOG.md` or `android/HASHOUT_LOG.md`. Source files carry almost no comments; what they would have said is in these logs, indexed by file and symbol.
2. Agents load `.claude/skills/formdesign-skillset/SKILL.md`, which maps the three layers, lists the change recipes (a new panel, a new core method, a new MCP tool, a new template) and states the build laws.
3. Find the subsystem's page in this wiki and read its contract section.

## The build laws

| Law | What it means in practice |
| --- | --- |
| Surgical edits | Change existing files with small, single-region edits. No rewriting a working file, no `sed` sweeps or codemods, no applying patch files; an inbound patch is re-made by hand against the file as it is now. |
| Zero flash | No theme flash, layout jump, blank frame or rebuilt container in the window. Patch in place, reserve space, keep stale content until its replacement is ready. |
| Tokens only | Colours, z-index levels, spacing and radii come from `frontend/src/styles/tokens.css`. |
| No icon libraries | Inline `currentColor` SVG only. |
| No emoji, no em dash | Anywhere in the tree, including Markdown and commit messages. CI scans for both. |
| Local only | Vite binds to localhost on a pinned port; the engine binds to 127.0.0.1. |
| Licences | Vet a dependency's licence before adding it: permissive is fine everywhere, GPL never in what ships, AGPL never. Record non-trivial choices in `NOTICE.md`. |
| No comments in code | What a comment would say goes in the folder's HASHOUT log, anchored by file and symbol. |
| Versions with dots | `X.Y.Z` in version files, `vX.Y.Z` in prose and tags. |
| Commits under your own name | nodemode-ai's own work is authored as nodemode-ai; the owner's `fpush` signs it, opens the pull request and merges it with a merge commit, never squashed. A contributor, and any chat or agent working for one, commits under the contributor's own name and GitHub email; nobody re-authors, re-signs, squashes or rebases another person's commits. |

## Making a change

| Kind of change | Where it goes | Also do |
| --- | --- | --- |
| A panel, dialog or view | a module in `frontend/src/features/`, registered in `frontend/src/features/index.ts` | its stylesheet in `frontend/src/styles/`, imported by the module |
| A core method | `native/formdesign-core/src/core.rs` | add it to `JSON_METHODS` or `BINARY_METHODS` in `backend/app/routers/core_api.py` |
| An engine route | a router in `backend/app/routers/`, mounted in `backend/app/main.py` | |
| An MCP tool | `TOOLS` in `backend/app/routers/mcp.py` | `./formdesign agents sync` |
| A built-in template | a category folder under `backend/app/templates/library/` | the checker, both sweeps, `./formdesign agents sync` |
| A dependency | `frontend/package.json`, `backend/requirements.txt` (and the macOS twin), `native/Cargo.toml` | licence check, `NOTICE.md` |
| The drawing editor for artwork | formvector in formai-binaries, never `frontend/vendor/` | move the pin ([[Formvector]]) |

Then update the folder's `HASHOUT_LOG.md` for anything a reader would need explained, and this wiki's page when a contract changed.

## Verifying

## What CI runs

`.github/workflows/ci.yml` runs on pull requests and on pushes to main and `compile_v*`:

| Job | What it checks |
| --- | --- |
| frontend | `setup/formvector.py` ([[Formvector]]), `npm ci`, `npm audit --audit-level=low`, `npm run build` |
| backend | install, compile every module, `formdesign_engine.py --selfcheck`, the template library lint, `setup/agents.py sync --check`, then boot the engine and probe it |
| layout | install the engine, fonts and core, and lay out a newsletter and a flyer from the command line |
| test | `cargo test` for the layout core, the engine tests, and `setup/notices.py --check` |
| window | build the window and run the window smoke tests in `frontend/tests/window` with Playwright's Chromium |
| scripts | shell syntax, `./formdesign mcpb check` (the Claude Desktop extension manifest), no em dash in tracked Markdown and no emoji in tracked text |

`.github/workflows/wiki.yml` publishes `.docs/wiki` to the GitHub wiki after a push to main that changes it. The branch model is in `.docs/BRANCHING.md`.

## Verifying

Run what [[Verification]] lists for the layers you touched. For a quick local pass:

```bash
cd frontend && npx tsc --noEmit
cd backend && venv/bin/python -m compileall -q app && venv/bin/python ../setup/agents.py sync --check
./formdesign make --brief "a flyer for a bake sale on Saturday at 10am" --out /tmp/flyer.png
```

## Planning documents

The plan (DEV_PLAN.md), the running build record (BUILD_NOTES.md), the test specification (TEST_PLAN.md), the parity scoreboard (PARITY.md), the root HASHOUT log and dev-wise.md live in the planning sidecar that travels with each versioned build, not in this tree.
