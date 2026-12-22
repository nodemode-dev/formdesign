import hmac
import json
import os
import secrets
import time
from pathlib import Path

from app.core import config
from app.services import agent_lookup, agents

KEEP_ENV = agent_lookup.KEEP_ENV
OVERRIDES = {"claude": ("FORMDESIGN_CLAUDE_BIN",), "codex": ("FORMDESIGN_CODEX_BIN",), "cursor": ("FORMDESIGN_CURSOR_BIN",), "antigravity": ("FORMDESIGN_ANTIGRAVITY_BIN",), "grok": ("FORMDESIGN_GROK_BIN",),
             "opencode": ("FORMDESIGN_OPENCODE_BIN",), "ollama": ("FORMDESIGN_OLLAMA_BIN",)}
agent_lookup.register("opencode", "OpenCode", ("opencode",), install="curl -fsSL https://opencode.ai/install | bash",
                      install_windows="npm install -g opencode-ai", home=(".opencode/bin",), windows=("home:.opencode/bin",))
agent_lookup.register("ollama", "Ollama", ("ollama",), install="curl -fsSL https://ollama.com/install.sh | sh",
                      install_windows="irm https://ollama.com/install.ps1 | iex", windows=("local:Programs/Ollama",), mac_files=("Ollama.app/Contents/Resources/ollama",))
agent_lookup.PROGRAMS["grok"]["title"] = "Grok Build"
OTHERWISE = "give its path in Preferences"
SHELL_WAIT = 10.0
CHECK_WAIT = 15.0
PREFS = config.DATA_DIR / "claude.json"
TOUR_FILE = "dock-tour.json"
OLD_MCP_FILE = config.DATA_DIR / "claude-mcp.json"
TOKEN_DIR = config.DATA_DIR / "AgentTokens"
TOKENS: dict[str, Path | None] = {}
KINDS: dict[str, str] = {}
FILES: dict[str, list[Path]] = {}
BESIDE = ".formdesign-tab"
PASTE = ("\x1b[200~", "\x1b[201~")
TOKEN_VAR = "FORMDESIGN_INAPP_TOKEN"
PATHS = ("claudeBin", "codexBin", "cursorBin", "antigravityBin", "grokBin")
FIELDS = PATHS + ("claudeFolder", "claudeFirstMessage")
INSTALL = ("Claude Code is not installed: install it with npm install -g @anthropic-ai/claude-code (or from https://claude.com/claude-code), "
           "run claude once in a terminal to sign in, then open it here again")
NOTE = ("You are Claude Code running inside FormDesign, the page layout and publishing app open on this computer. "
        "Work on the open document with the formdesign MCP server's tools: start with get_document or outline, find commands with find_commands, "
        "change the layout with run_commands, and look with preview or look before and after a change. "
        "Every change lands in the document the person sees in the window and is one undo step. "
        "Use the formdesign-harness skill when it is available.")
_cache: dict = {"at": 0.0, "value": None}


class ClaudeError(ValueError):
    pass


def raw_prefs() -> dict:
    try:
        d = json.loads(PREFS.read_text())
    except (OSError, ValueError):
        return {}
    return {k: str(d.get(k) or "").strip() for k in FIELDS} if isinstance(d, dict) else {}


def tour_seen() -> bool:
    try:
        return json.loads((config.DATA_DIR / TOUR_FILE).read_text(encoding="utf-8")).get("seen") is True
    except (OSError, ValueError, AttributeError):
        return False


def keep_tour(seen: bool) -> None:
    (config.DATA_DIR / TOUR_FILE).write_text(json.dumps({"seen": seen}), encoding="utf-8")


def write_bins(values: dict) -> None:
    try:
        d = json.loads(PREFS.read_text())
    except (OSError, ValueError):
        d = {}
    d = d if isinstance(d, dict) else {}
    for k in PATHS:
        if values.get(k) or d.get(k):
            d[k] = values.get(k, "")
    PREFS.write_text(json.dumps(d, indent=1))
    _cache["value"] = None


def prefs() -> dict:
    d = raw_prefs()
    if d or PREFS.exists():
        c = agents.choice()
        d.update({k: c[k] for k in PATHS})
    return d


def save_prefs(body: dict) -> dict:
    d = raw_prefs()
    c = agents.choice()
    d.update({k: c[k] for k in PATHS})
    for k in FIELDS:
        if k in body and body[k] is not None and not isinstance(body[k], str):
            raise ClaudeError(f"preference {k} must be text")
    for k in FIELDS:
        if k in body:
            d[k] = (body[k] or "").strip()[:2000]
    agents.commit(bins={k: d.get(k, "") for k in PATHS})
    PREFS.parent.mkdir(parents=True, exist_ok=True)
    PREFS.write_text(json.dumps(d, indent=1))
    _cache["value"] = None
    return d


def base_env() -> dict[str, str]:
    from app.services import pty
    env = pty.environment()
    env["FORMDESIGN_MCP_URL"] = engine_url() + "/mcp"
    return env


def child_env(path: str | None = None) -> dict[str, str]:
    return agent_lookup.child_env(path, base=base_env(), shell_timeout=SHELL_WAIT)


def setting(kind: str) -> str | None:
    key = (agent_lookup.PROGRAMS.get(kind) or {}).get("setting")
    return prefs().get(key, "") if key in PATHS else None


def located(kind: str, fresh: bool = False) -> agent_lookup.Found:
    found = agent_lookup.find(kind, setting=setting(kind), override_vars=OVERRIDES.get(kind, ()), shell_timeout=SHELL_WAIT, fresh=fresh)
    return agent_lookup.check(found, child_env(found.path), CHECK_WAIT, fresh)


def usable(kind: str) -> agent_lookup.Found:
    found = located(kind)
    return found if found.state == "runs" else located(kind, fresh=True)


def said(found: agent_lookup.Found) -> str:
    return agent_lookup.sentence(found, agent_lookup.install(found.program), OTHERWISE if found.program == "claude" else "")


def engine_url() -> str:
    return f"http://{config.HOST}:{config.PORT}"


def _runnable(path: str) -> bool:
    p = Path(path).expanduser()
    return p.is_file() and os.access(p, os.X_OK)


def cli() -> str | None:
    return located("claude").path or None


def info(fresh: bool = False) -> dict:
    if not fresh and _cache["value"] is not None and time.time() - _cache["at"] < 60:
        return _cache["value"]
    found = located("claude", fresh)
    _cache["value"], _cache["at"] = agent_lookup.answer(found, agent_lookup.install("claude"), OTHERWISE), time.time()
    return _cache["value"]


def issue() -> tuple[str, str]:
    token = secrets.token_urlsafe(32)
    path = TOKEN_DIR / f"mcp-{secrets.token_hex(8)}.json"
    body = json.dumps({"mcpServers": {"formdesign_tab": {"type": "http", "url": engine_url() + "/mcp", "headers": {agents.INAPP_HEADER: token}}}})
    try:
        TOKEN_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
        with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as f:
            f.write(body)
    except OSError as e:
        path.unlink(missing_ok=True)
        raise ClaudeError(f"Claude Code cannot be connected to FormDesign: {path} cannot be written ({e.strerror or e})") from None
    TOKENS[token] = path
    return token, str(path)


def issue_for(kind: str) -> str:
    token = secrets.token_urlsafe(32)
    TOKENS[token] = None
    KINDS[token] = kind
    return token


def revoke(token: str) -> None:
    path = TOKENS.pop(token, None)
    KINDS.pop(token, None)
    for gone in ([path] if path is not None else []) + FILES.pop(token, []):
        try:
            gone.unlink()
            if gone.parent.name == BESIDE:
                gone.parent.rmdir()
        except OSError:
            pass


def is_inapp(value) -> bool:
    if not isinstance(value, str) or not value:
        return False
    for token in list(TOKENS):
        if hmac.compare_digest(value.encode("utf-8"), token.encode("utf-8")):
            _forget_file(token)
            return True
    return False


def _forget_file(token: str) -> None:
    path = TOKENS.get(token)
    if path is None:
        return
    TOKENS[token] = None
    for gone in [path] + [f for f in FILES.get(token, []) if f.suffix == ".json"]:
        try:
            gone.unlink()
        except OSError:
            pass


def inapp_kind(value) -> str | None:
    if not isinstance(value, str) or not value:
        return None
    for t in list(TOKENS):
        if hmac.compare_digest(value.encode("utf-8"), t.encode("utf-8")):
            return KINDS.get(t, "claude")
    return None


def sweep() -> None:
    OLD_MCP_FILE.unlink(missing_ok=True)
    try:
        for f in [*TOKEN_DIR.glob("mcp-*.json"), *TOKEN_DIR.glob("note-*.txt")]:
            f.unlink(missing_ok=True)
    except OSError:
        pass


def workdir() -> Path:
    raw = prefs().get("claudeFolder", "") or os.environ.get("FORMDESIGN_AGENT_DIR", "").strip()
    folder = Path(raw).expanduser() if raw else config.DATA_DIR / "Agent"
    try:
        folder.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        raise ClaudeError(f"Claude Code cannot start in {folder}: {e.strerror or e}; choose another folder in Preferences > Agents") from None
    return folder


def wrap(cmd: list[str]) -> list[str]:
    return agent_lookup.start_argv(cmd)


def argv(path: str, mcp_file: str, prompt: str | None = None, resume: str | None = None, note: str | None = None) -> list[str]:
    cmd = [path, "--mcp-config", mcp_file, "--allowedTools", "mcp__formdesign_tab"] + (["--append-system-prompt-file", note] if note else ["--append-system-prompt", NOTE])
    if resume:
        cmd += ["--resume", resume]
    if prompt:
        cmd += ["--", prompt]
    return wrap(cmd)


def _private_file(path: Path, text: str) -> Path:
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as f:
        f.write(text)
    return path


def note_file(token: str, text: str = NOTE) -> str:
    TOKEN_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = _private_file(TOKEN_DIR / f"note-{secrets.token_hex(8)}.txt", text)
    FILES.setdefault(token, []).append(path)
    return str(path)


def spaced(word: str) -> bool:
    return any(c in word for c in " \t")


def beside(folder: Path, token: str, *paths: str) -> list[str]:
    home = folder / BESIDE
    home.mkdir(mode=0o700, exist_ok=True)
    out = []
    for path in paths:
        copy = _private_file(home / f"{secrets.token_hex(8)}{Path(path).suffix}", Path(path).read_text(encoding="utf-8"))
        FILES.setdefault(token, []).append(copy)
        out.append(os.path.join(BESIDE, copy.name))
    return out


def windows_words(path: str, mcp_file: str, token: str, folder: Path, text: str = NOTE) -> tuple[str, str, str]:
    note = note_file(token, text)
    path, mcp_file, note = agent_lookup.short_name(path), agent_lookup.short_name(mcp_file), agent_lookup.short_name(note)
    if spaced(mcp_file) or spaced(note):
        mcp_file, note = beside(folder, token, mcp_file, note)
    return path, mcp_file, note


def launch(path: str, mcp_file: str, token: str, folder: Path, prompt: str | None = None, resume: str | None = None) -> tuple[list[str], str | None]:
    try:
        return argv(path, mcp_file, prompt, resume), None
    except agent_lookup.CommandLineRefused:
        if not agent_lookup.windows():
            raise
    path, mcp_file, note = windows_words(path, mcp_file, token, folder)
    try:
        return argv(path, mcp_file, prompt, resume, note), None
    except agent_lookup.CommandLineRefused:
        if not prompt:
            raise
    return argv(path, mcp_file, None, resume, note), prompt


def status() -> dict:
    p = prefs()
    chosen = p.get("claudeBin", "")
    note = f"{chosen} is not a program FormDesign can run, so it uses the one found on this computer" if chosen and not _runnable(chosen) else ""
    try:
        folder = str(workdir())
    except ClaudeError as exc:
        folder = str(exc)
    return info(fresh=True) | {"folder": folder, "binNote": note, "install": INSTALL, **{k: p.get(k, "") for k in FIELDS}}
