# Agents and the Assistant

FormDesign can be driven by AI agents as much as by hand, and you stay in charge of the risky steps. Part of the [[User-Manual]]; the developer's view is on [[Agents-and-MCP]].

## The dock

Window > Show Terminal (`Ctrl+J`) shows or hides the dock under the canvas (or at the right edge in a wide window; a button in its head moves it). Its tabs:

| Tab | What it is |
| --- | --- |
| Claude Code | Claude Code, already connected to FormDesign. The Claude Code button in the title bar (`Shift+Ctrl+J`) opens it or goes back to it |
| Chat | a conversation about the open document (Chat with Claude, `Alt+Ctrl+J`): type in the Ask line and press `Enter`. From Claude Code brings a Claude Code conversation in; Open in Claude Code continues the chat there |
| Terminal | a shell; Window > New Terminal adds another |
| Codex, OpenCode, Grok Build, Cursor, Antigravity | each program in its own tab, connected to FormDesign, from the dock's head or its More agents menu. A program that is not installed has an Install button that runs its maker's installer in a dock tab |
| Ollama | runs a local model through Ollama |
| Assistant | answers with the model provider chosen in Preferences > AI |

When a program ends, its tab says so, and Restart starts it again in the same tab and folder. Claude Code starts in the agent folder: Preferences > Plugins > Claude Code in FormDesign sets it, or the `FORMDESIGN_AGENT_DIR` variable; otherwise it is the Agent folder in your data folder. The Working with Claude workspace (Window > Workspace) arranges the window for this.

## The Assistant and model providers

Preferences > AI chooses the provider for the Assistant and the AI commands (Generate Alt Text..., Generate Image..., AI Expand..., Auto Style): OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio, or Add a provider for any other OpenAI-compatible service. List models shows what the provider offers. Your API keys are kept in the system keychain, or, where there is none, in an encrypted file only you can read; on Android they are protected by the Android Keystore. A key is sent only to its provider's own address.

## Asking an agent for a layout

1. From the source folder, run `./formdesign agents install` once. It sets up Claude Code, Codex, Cursor, Antigravity and OpenCode. Preferences > Plugins shows the commands.
2. Ask in your own words, for example: "make a two-page magazine feature from article.md and these photos, elegant, cream paper".
3. The agent reads your files, makes the layout, looks at the pages, replaces sample text and exports. Its changes appear live in the open window, where you can keep editing.
4. Everything an agent changes in one turn is one step in Edit > Undo (shown as Undo Agent Turn). A turn ends when you send your next prompt, or after two minutes without a call from that agent.

Grok Build runs in its dock tab, already connected. For Claude Desktop, `./formdesign mcpb build DIR` makes an extension file to open.

## Agent Connect: what an agent may do

Window > Agent Connect lists every agent that has connected, including FormDesign's own command line (`formdesign-cli`). Each has a choice:

| Choice | What happens |
| --- | --- |
| Allow all | the agent's calls run without asking |
| Ask for risky steps | the default for a new agent: it can lay out, edit and look without asking, but a risky step waits under Waiting for you until you choose Approve or Decline |
| Deny | every call is refused |

Risky steps are publishing a website, sharing a document for review, saving or exporting over an existing file, packaging, printing, running a command Undo cannot reverse, and deleting more than one page. If you do not answer within five minutes, or no FormDesign window is open, the agent is told you did not approve. Only the FormDesign window can change these choices. Preferences > Plugins > Agent access turns all agent access off.

## On Android

The terminal tabs, the desktop agent programs and the bridge for outside agents are not on Android. The dock has a Termux agents tab that starts Claude Code, Codex, OpenCode or Grok Build inside Termux, an Ollama tab and the Assistant ([[Manual-Android]]).
