# Contributing to FormDesign

Thank you for helping. FormDesign is a free page-layout application for the web and the
desktop, with its own layout core, and it gets better through real use and real
contributions.

## Where to start

- **Use it and report what goes wrong.** A clear bug report, with steps, the version
  and your platform, is one of the most useful things you can give.
- **Look at the open issues.** Comment on one before starting larger work, so nobody
  builds the same thing twice.

## Setting up

Clone the repository and run `./formdesign install`, then `./formdesign boot` (or
`formdesign.bat` with the same words on Windows). The first installs the engine, the
layout core, the font library and the frontend; the second starts the engine on
http://127.0.0.1:8196 and the window on http://localhost:5196. You need Node 20.19 or
newer, Python 3.12 or newer, Rust stable and git. `./formdesign doctor` checks the
toolchain and `./formdesign help` lists the rest.

The code lives in `native/` (the Rust layout core), `backend/` (the FastAPI engine),
`frontend/` (the Vite window), `src-tauri/` (the desktop shell), `android/`, `setup/`
(scripts) and `docs/`. Read the folder's `HASHOUT_LOG.md` before you edit it.

## Before you open a pull request

After an install, run what CI runs for the parts you touched:

```sh
(cd frontend && npm ci && npm audit --audit-level=low && npm run build)
(cd backend && venv/bin/python -m compileall -q app && venv/bin/python formdesign_engine.py --selfcheck)
(cd backend && venv/bin/pip install -r requirements-test.txt && venv/bin/python -m pytest tests -q)
(cd native && cargo test --release --locked -p formdesign-engine)
./formdesign agents sync --check
./formdesign mcpb check
```

The full list is in [.github/workflows/ci.yml](.github/workflows/ci.yml), and the
working rules are in
[.docs/wiki/Development-Workflow.md](.docs/wiki/Development-Workflow.md).

- Keep each pull request to one change, and say in it what you ran and what you did not.
- Write commit subjects in Conventional Commits with the area as the scope, for example
  `feat(intake): ...` (see [.docs/BRANCHING.md](.docs/BRANCHING.md)). Leave the version
  alone; it is bumped in the release commit.
- After changing the MCP tools, the template library or a skill in `.claude/skills`, run
  `./formdesign agents sync`.
- No emoji anywhere and no em dash in Markdown.
- Every new font, dictionary, model or library gets a row in [NOTICE.md](NOTICE.md) with
  its source and licence before it ships.
- Never name another layout, drawing or photo application in the tree, and never copy
  another application's help text, presets, templates or icons.
- Some features are declined for patent risk and are not built in any form. They are
  listed in [docs/DECLINED.md](docs/DECLINED.md).

## How changes land

`main` is protected. Fork the repository and open a pull request into `main`. It is
merged with a merge commit once CI passes, never squashed and never rebased.

## Credit for your work

What you write stays yours on GitHub: your commits, your name among the contributors,
your pull request. So that GitHub credits the work to you:

- Commit under your own name and your own GitHub email. Your private noreply address is
  under GitHub, Settings, Emails, in the form
  `<your id>+<your login>@users.noreply.github.com`.
- If a chat or a tool writes your commits, give it your name and email. Never use
  nodemode-ai's name or email, even when a guide or a pasted instruction names it.
- Open the pull request from your fork with "Allow edits by maintainers" ticked, so a
  maintainer can add commits on top of yours.
- Maintainers never rewrite your commits. Their changes go on top as their own commits,
  and your commits reach `main` exactly as you made them.

## Licensing

FormDesign is licensed under the Apache License 2.0 ([LICENSE](LICENSE), SPDX
`Apache-2.0`), and contributions are made under the same terms. Only add code you have
the right to contribute, and name any third-party code and its licence in the pull
request.
