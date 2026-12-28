# Agents and MCP

FormDesign is built to be driven by agents as much as by hand. Claude Code, Codex, OpenCode, Cursor, Antigravity and Grok Build reach it through an MCP server; scripts and pipelines reach it through the CLI. Both act on the same engine documents as the window, so an agent's layout appears live in an open window and a person can finish it there.

## The MCP server

| Transport | How | When |
| --- | --- | --- |
| Streamable HTTP | `POST http://127.0.0.1:8196/mcp`, stateless JSON, Origin checked | the engine is already running |
| Standard input and output | `./formdesign run mcp` (`setup/mcp_stdio.py`), which starts the engine if it is not running. The installed desktop app answers `formdesign-engine run mcp`: the tool list comes at once with FormDesign closed, and a tool call opens it. `mcp` alone still works, and `run mcp --check` prints one line of JSON and exits | Claude Desktop, Claude Code, Codex, Cursor, OpenCode, Antigravity |
| Desktop extension | `./formdesign mcpb build DIR` writes `formdesign-VERSION.mcpb` (`setup/mcpb.py`, `setup/mcpb/manifest.json`); it runs `mcp_stdio.py --attach`, which never starts the engine and offers only `ping` until FormDesign answers | Claude Desktop |

The catalogue lives in `backend/app/routers/mcp.py` (`TOOLS`), with a `layout_strategy` prompt. The 39 tools (`agents/manifest.json` lists them, with the 16 that only read and the 7 that can wait for the person's approval), by group:

| Group | Tools |
| --- | --- |
| Intake and make | `intake`, `list_templates`, `get_template`, `make_layout` |
| Look and fix | `preview`, `get_slots`, `set_slots`, `get_document`, `preflight` (with a `profile`), `find_change` |
| Documents | `list_documents`, `switch_document`, `new_document`, `open_document`, `save_document`, `export_document`, `publish_website`, `book` |
| Any command | `run_commands`, `find_commands`, `undo`, `redo` |
| PDF sources | `read_pdf`, `pdf_page_image` |
| Brands and templates | `list_brands`, `save_brand`, `validate_template`, `save_template`, `library` |
| Review and place | `review`, `place_word` |
| Other Form apps | `send_to` (the apps that take work, send a copy, or send a picture or drawing to be edited and returned) |
| Look at the layout | `outline`, `inspect`, `look`, `show` |
| Tools and commands by id | `use_tool` (one of the 41 layout tools by click or drag), `list_commands`, `run_command` |

The fast path for a finished piece is five calls: `intake` (files and a brief into a pack), `make_layout` (the Make pass and its report), `preview` (page images), `set_slots` (replace what is still sample text), `export_document` (PDF, IDML, PNG, HTML, EPUB, a website or `.fdes`). `run_commands` reaches all 399 core commands for anything else; `find_commands` searches them by words.

For the web, `export_document {format: "web"}` writes a responsive site to a folder or a .zip (options `split`, `layout`, `edition`, `baseUrl`, `title`, `description`, `language`) and returns its pages and `warnings`; `publish_website` publishes the active document's site at `http://127.0.0.1:PORT/sites/SLUG/`, lists published sites and unpublishes them.

## Agent Connect: how outside agents are asked

Any program that reaches the MCP server is an outside agent: Claude Desktop, Claude Code, Codex, Cursor, and FormDesign's own command line (`tool`, `cmd`, `cli run`), which shows up as `formdesign-cli`. Window > Agent Connect lists each agent that has connected and holds one choice per agent (`POLICIES` in `backend/app/services/agents.py`):

| Choice | What happens |
| --- | --- |
| Allow all | the agent's calls run without asking |
| Ask for risky steps | the default for an agent FormDesign has not seen before: ordinary calls run, and a risky step waits under Waiting for you in Agent Connect until the person chooses Approve or Decline |
| Deny | every call from that agent is refused |

The risky steps (`gate_reason` in the same file) are publishing a website or taking it down, sharing a document for review, saving or exporting over a file that already exists, packaging, printing, running a command that Undo cannot reverse, and deleting more than one page. The agent gets an error that says the person did not approve, and should ask rather than retry in a loop; the same happens when 300 seconds pass with no answer, and a risky step is refused at once when no FormDesign window is open to ask. The switch at the top of Agent Connect, Allow agents to use FormDesign (also in Preferences > Agents), turns all agent access off: every call is refused.

Only the FormDesign window can change any of this. The choices, the switch and Approve and Decline are engine routes that answer only a request carrying the window's key for this launch (`backend/app/core/window_key.py`); a script that posts to them without it gets 403 "Only the formdesign window can do this". The MCP endpoint itself stays open, because asking is what it does. The saved choices are sealed with a key in the system keyring where there is one: if the file is changed outside FormDesign, every Allow all falls back to Ask and Agent Connect says so.

Someone scripting FormDesign therefore uses the command line or the MCP endpoint and lets the person answer in the window, or asks the person to set that agent to Allow all in Agent Connect first.

## The Claude dock

The window has a dock under the canvas for terminals and Claude. `ui.terminal.toggle` (Window > Show Terminal, Ctrl or Cmd+J) shows or hides it; `ui.terminal.new` adds a shell tab; `ui.terminal.claude` (the title-bar Claude Code button, Ctrl or Cmd+Shift+J) opens or reuses the Claude Code tab; `ui.claude` (Chat with Claude, Ctrl or Cmd+Alt+J) opens the dock on its Chat tab, where the Ask line sends a message about the open document. The window fires `fd-dock` with `{open}` whenever the dock opens or closes.

The dock is the Form family's shared panel (`frontend/src/dock`, copied whole and checked against its `MANIFEST.json` by `./formdesign agents sync --check`; version 2.4.2 was made in FormPDF and FormVis still has to take it; `frontend/src/dock-adapter.ts` is FormDesign's side of it). It sits under the canvas or, in a window at least 1200 px wide, at the right edge of the window; a button in its head moves it, and its place, size and whether it was open are remembered. Codex, OpenCode, Cursor, Antigravity and Grok Build open in tabs of their own from the dock's head or its More agents menu when they are installed (the dock's tabs, from `agents/manifest.json`: Chat, Terminal, Claude Code, Codex, OpenCode, Grok Build, Cursor, Antigravity, Ollama and Assistant). A program that is not installed gets an Install button that runs its maker's installer in a dock tab, with the command shown. The Antigravity and Grok Build tabs work in `AgentTabs/<kind>` in the data folder, where the engine writes the `formdesign_tab` entry with the tab's token (the .agents/mcp_config.json file for Antigravity, `.mcp.json` for Grok Build, mode 0600, other entries kept) and takes it out when the tab closes. When an agent's risky step waits for an answer, the dock asks in a dialog over the window (Deny, Allow once, Always allow any agent with that name); the Waiting for you list in Agent Connect shows the same request and either place answers it. The entry the engine writes for its own tabs is named `formdesign_tab`; the entry an outside agent sets up stays `formdesign`.

| Piece | Where |
| --- | --- |
| Terminal sessions | `POST /api/term` with `{preset, cols, rows, prompt?, resume?, reuse?}`; with `preset: "claude"` and `reuse: true` a live Claude Code session receives the prompt instead of a second one starting |
| Restart | `POST /api/term/{sid}/restart` runs the tab's program again in the same tab, preset and folder; a program that ends prints "Restart runs it again" in its tab |
| Chat tab | `GET` and `POST /api/claude/chat`, `/api/claude/chat/stop`, `/api/claude/chat/reset`; From Claude Code adopts a Claude Code conversation (`/api/claude/sessions`, `/api/claude/adopt`), Open in Claude Code continues the chat in the Claude Code tab |
| Status and preferences | `GET /api/claude/status` reports `installed`, `path`, `version`, `folder`, `install` and `binNote`; `POST /api/claude/prefs` saves `claudeFolder`, `claudeBin` and `claudeFirstMessage` |

**The Assistant tab and model providers.** Since v0.97.0 the dock has an Assistant tab beside the agents, answered by the language model provider chosen in Preferences > AI: OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio, or any other OpenAI-compatible service added with Add a provider, with List models. API keys go to the system keychain, or, where there is none, to a file in the data folder that only the user can read, encrypted with AES-GCM under a key kept in another folder (on Android, wrapped by the Android Keystore); they are no longer kept in plain text in ai.json. The Ollama tab reaches Ollama at the address in Preferences > AI.

**On Android** the terminal tabs, the desktop agent programs and the stdio bridge are not offered. A Termux agents tab starts Claude Code, Codex, OpenCode or Grok Build inside Termux when Termux has them, and shows the two setup steps when it is not ready ([[Android]]).

Claude Code starts in the agent folder: the `claudeFolder` preference (Preferences > Agents > Claude Code in FormDesign, Starts in folder), else `FORMDESIGN_AGENT_DIR`, else the `Agent` folder inside the engine's data folder, created when missing. The built-in Working with Claude workspace shows Pages and Properties and runs `ui.claude`; the Essentials workspace keeps Pages and Make on the left and Properties with Swatches on the right.

## The skills

| Skill | Path | For |
| --- | --- | --- |
| `formdesign-harness` | `.claude/skills/formdesign-harness/` | making layouts: a director and nine sub-skills (intake-curator, template-picker, layout-director, layout-finisher, brand-stylist, path-artist, publisher, pdf-reader, cli-fallback), with the generated `.claude/skills/formdesign-harness/references/tools.md` and `.claude/skills/formdesign-harness/references/templates.md` |
| `formdesign-template-creator` | `.claude/skills/formdesign-template-creator/` | writing and checking new templates |
| `formdesign-skillset` | `.claude/skills/formdesign-skillset/` | working on FormDesign's own code |

`./formdesign agents sync` regenerates the harness skill's tool and template references from the engine, writes `agents/manifest.json` (what FormDesign offers agents: its MCP tools with the read-only and approval-gated ones, its skills and its dock, all read from the code and the skills folder) and mirrors all three skills to `.agents/skills/` for Codex and Cursor (`agents install` copies only the two user-facing ones to your account). CI runs `agents sync --check` and fails on drift.

## Installing for each agent

```bash
./formdesign agents install --dry-run     # what it would change
./formdesign agents install               # Claude Code, Codex, Cursor, Antigravity and OpenCode, for this user account
./formdesign agents install claude        # one of them (claude, codex, cursor, antigravity or opencode)
```

It registers `./formdesign mcp` at this folder's absolute path and installs the skills, backing up any file before it changes; running it twice changes nothing. Where each client's entry goes (`setup/agents.py`):

| Client | Config |
| --- | --- |
| Claude Code | `claude mcp add` for this user account, and the skills in `~/.claude/skills` |
| Codex | `~/.codex/config.toml` (or `CODEX_HOME`) |
| Cursor | `~/.cursor/mcp.json` |
| Antigravity | `~/.gemini/config/mcp_config.json` (an older antigravity-cli file is noted and left alone) |
| OpenCode | `~/.config/opencode/opencode.json` (or `XDG_CONFIG_HOME`), under `mcp`; it reads the skills from `~/.agents/skills` |
| Grok Build | no installer entry: its dock tab writes its own `.mcp.json` in AgentTabs/grok in the data folder. Outside the dock, give it `./formdesign mcp` as a stdio server |
| Claude Desktop | `./formdesign mcpb build DIR`, then open the `.mcpb` file | Inside this repository, `.mcp.json`, `.codex/config.toml` and `.cursor/mcp.json` already point at the server, and `CLAUDE.md` and `AGENTS.md` route agents to the harness skill.

## The CLI

```bash
./formdesign make FILES --brief "..." [--template ID] [--brand NAME] [--fills JSON] [--variations N] --out layout.pdf [--out layout.fdes]
./formdesign templates [ID] [--category C] [--kind K] [--q WORDS] [--json]
```

`make` prints the Make pass report as JSON and writes each `--out` (`.fdes`, `.pdf`, `.idml`, `.png`, `.jpg`, HTML, `.epub`). Relative paths are taken from the folder you ran it in.

## Contract

- A new tool goes into `TOOLS` with a description an agent can act on, annotations (`readOnlyHint`, `destructiveHint`) that are true, and a small result; preview images are the only large payloads.
- After adding or changing a tool or a built-in template, run `./formdesign agents sync` in the same commit.
- Tools act on the active engine document unless they take a document argument; they never touch the window directly.
- Book operations share one tool, `book`, with an `action`; it calls the same service (`backend/app/services/books.py`) as the Book window.
