import asyncio
import hashlib
import json
import re
import secrets
import subprocess
import sys
import time
import unicodedata
from collections import deque
from pathlib import Path

from app.core import config, seal
from app.engine.core import core

SETTINGS = config.DATA_DIR / "agents.json"
POLICIES = ("allow", "ask", "deny")
APPROVAL_WAIT = 90.0
MAX_WAITING = 4
ASK_ARGS_MAX = 20_000
NAME_MAX = 60
HIDDEN = frozenset({"Cc", "Cf", "Zl", "Zp", "Co", "Cs", "Cn"})
SECRET_WORDS = frozenset({"token", "secret", "password", "passwd", "credential", "credentials", "auth", "bearer", "cookie", "apikey"})
KEY_PREFIXES = frozenset({"api", "access", "secret", "private", "signing"})
SECRET_PARTS = tuple(sorted((SECRET_WORDS - {"auth"}) | {f"{p}key" for p in KEY_PREFIXES}))
FOLDERS_MAX = 50
ALWAYS_TOOLS: set[str] = set()
KNOWN = {"claude-code": "Claude Code", "claude": "Claude Code", "codex": "Codex", "codex-mcp-client": "Codex", "cursor": "Cursor", "cursor-vscode": "Cursor"}
GATED_COMMANDS = {"file.package": "packages the document to disk", "file.print": "prints", "file.printBooklet": "prints a booklet"}
GATED_TOOLS = ("publish_website", "review", "save_document", "export_document", "book", "run_command", "run_commands")
INAPP_HEADER = "x-formdesign-inapp"
INAPP_CLIENT = "Claude Code in FormDesign"
OWN_TABS = {"claude": INAPP_CLIENT, "codex": "Codex in FormDesign", "cursor": "Cursor in FormDesign", "antigravity": "Antigravity in FormDesign", "grok": "Grok in FormDesign",
            "opencode": "OpenCode in FormDesign"}
OWN_NAMES = frozenset(OWN_TABS.values())
ANSWERS = ("deny", "once", "always")
ONCE_ONLY = ("deny", "once")
ALWAYS_SCOPE = "all"

sessions: dict[str, dict] = {}
clients: dict[str, dict] = {}
activity: deque = deque(maxlen=200)
approvals: dict[str, dict] = {}
_seq = 0

# One undo step per agent turn. A turn is an agent's run of tool calls: it ends when the person's own Claude Code
# sends a new prompt (the repo's UserPromptSubmit hook posts /api/agents/turn) or after TURN_IDLE seconds without a
# call from that agent, the fallback for clients without a hook. The core keeps a turn's changes in one undo entry
# only while that entry is on top, so a person's edit in between always stays its own step.
TURN_IDLE = 120.0
_turns: dict[str, list] = {}


def turn_key(who: str) -> str:
    """The turn key for a call from `who` (an MCP session id, or the client's name without one)."""
    now = time.monotonic()
    t = _turns.setdefault(who, [0, 0.0])
    if now - t[1] > TURN_IDLE:
        t[0] += 1
    t[1] = now
    return f"{who}#{t[0]}"


def end_turns(who: str | None = None) -> int:
    """Ends `who`'s open turn, or every open turn, so the next change starts a new undo step. Returns how many were open."""
    picked = [t for k, t in _turns.items() if who is None or k == who]
    n = sum(1 for t in picked if t[1])
    for t in picked:
        t[1] = 0.0
    return n


def _read() -> dict:
    try:
        d = json.loads(SETTINGS.read_text())
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _write(d: dict) -> None:
    SETTINGS.parent.mkdir(parents=True, exist_ok=True)
    SETTINGS.write_text(json.dumps(d, indent=1))


PATHS = ("claudeBin", "codexBin", "cursorBin", "antigravityBin", "grokBin")
LATER = ("codexBin", "cursorBin", "antigravityBin", "grokBin", "folders")


def _loosened(vals: dict) -> bool:
    return (any(v == "allow" for k, v in vals["policies"].items() if k not in OWN_NAMES) or any(str(vals[k] or "").strip() for k in PATHS)
            or bool(vals.get("folders")))


def _sealed(vals: dict) -> dict:
    return {k: v for k, v in vals.items() if k not in LATER or v}


def _folders(raw) -> list[str]:
    return [x for x in raw if isinstance(x, str) and x.strip()][:FOLDERS_MAX] if isinstance(raw, list) else []


def choice() -> dict:
    from app.services import claude_code
    d = _read()
    policies = d.get("policies") if isinstance(d.get("policies"), dict) else {}
    raw = claude_code.raw_prefs()
    vals = {"enabled": bool(d.get("enabled", True)), "policies": dict(policies), **{k: raw.get(k, "") for k in PATHS}, "folders": _folders(d.get("folders"))}
    state = seal.check(_sealed(vals), d.get("seal"))
    broken = state in ("unsealed", "mismatch") and _loosened(vals)
    if broken:
        vals = {"enabled": vals["enabled"], "policies": {k: ("ask" if v == "allow" and k not in OWN_NAMES else v) for k, v in vals["policies"].items()}, **{k: "" for k in PATHS},
                "folders": []}
    return {**vals, "seal": "broken" if broken else state, "sealBroken": broken}


def commit(mutate=None, bins: dict | None = None) -> dict:
    eff = choice()
    d = _read()
    d["enabled"], d["policies"], d["folders"] = eff["enabled"], dict(eff["policies"]), list(eff["folders"])
    if mutate is not None:
        mutate(d)
    paths = {k: str((eff if bins is None else bins).get(k) or "") for k in PATHS}
    from app.services import claude_code
    raw = claude_code.raw_prefs()
    if any(raw.get(k, "") != paths[k] for k in PATHS) and claude_code.PREFS.exists():
        claude_code.write_bins(paths)
    d.pop("seal", None)
    if not d.get("folders"):
        d.pop("folders", None)
    mark = seal.sign(_sealed({"enabled": bool(d.get("enabled", True)), "policies": d.get("policies") or {}, **paths, "folders": _folders(d.get("folders"))}))
    if mark:
        d["seal"] = mark
    _write(d)
    return paths


def enabled() -> bool:
    return choice()["enabled"]


def set_enabled(on: bool) -> None:
    commit(lambda d: d.__setitem__("enabled", on))
    push("settings")


def policy(client: str) -> str:
    p = choice()["policies"].get(client, "allow" if client in OWN_NAMES else "ask")
    return p if p in POLICIES else "ask"


def set_policy(client: str, p: str) -> None:
    if p not in POLICIES:
        raise ValueError(f"policy is one of {', '.join(POLICIES)}")
    commit(lambda d: d.setdefault("policies", {}).__setitem__(client, p))
    push("clients")


def folders() -> list[str]:
    return list(choice()["folders"])


def set_folders(raw) -> list[str]:
    if not isinstance(raw, list) or len(raw) > FOLDERS_MAX or not all(isinstance(x, str) and x.strip() and Path(x).expanduser().is_absolute() for x in raw):
        raise ValueError(f"folders is a list of at most {FOLDERS_MAX} absolute folder paths")
    clean = list(dict.fromkeys(str(Path(x).expanduser()) for x in raw))
    commit(lambda d: d.__setitem__("folders", clean))
    push("settings")
    return clean


def push(what: str, **extra) -> None:
    ev = {"type": "agents", "what": what, **extra}
    for q in list(core.listeners):
        try:
            q.put_nowait(ev)
        except asyncio.QueueFull:
            pass


def view(**req) -> None:
    ev = {"type": "view", **{k: v for k, v in req.items() if v is not None}}
    for q in list(core.listeners):
        try:
            q.put_nowait(ev)
        except asyncio.QueueFull:
            pass


def display(info: dict | None, fallback: str) -> str:
    name = str((info or {}).get("name") or "").strip()
    if not name:
        return fallback
    return KNOWN.get(name.lower(), name)


def identify(headers, params: dict, method: str) -> tuple[str, str | None]:
    """The client making this request, and a new session id when it is initializing."""
    params = params if isinstance(params, dict) else {}
    meta = params.get("_meta") if isinstance(params.get("_meta"), dict) else {}
    info = meta.get("io.modelcontextprotocol/clientInfo")
    info = info if isinstance(info, dict) else None
    transport = headers.get("x-formdesign-transport") or "http"
    sid = headers.get("mcp-session-id")
    new_sid = None
    if method == "initialize":
        info = (params.get("clientInfo") if isinstance(params.get("clientInfo"), dict) else None) or info
        new_sid = secrets.token_hex(12)
        sessions[new_sid] = {"info": info or {}, "transport": transport}
    elif sid and sid in sessions:
        info = info or sessions[sid]["info"]
        transport = sessions[sid]["transport"]
    ua = (headers.get("user-agent") or "").split("/")[0].strip()
    own = own_tab(headers)
    name = OWN_TABS.get(own, INAPP_CLIENT) if own else display(info, ua or "Unknown client")
    if not own and (name.strip().lower() in ({n.lower() for n in OWN_NAMES} | {"assistant"}) or name.strip().lower().startswith("plugin:")):
        name = f"{name} (unverified)"
    c = clients.setdefault(name, {"name": name, "version": None, "transport": transport, "firstSeen": time.time(), "lastSeen": 0.0, "calls": 0})
    c["lastSeen"] = time.time()
    c["transport"] = transport
    if info and info.get("version"):
        c["version"] = str(info["version"])
    return name, new_sid


def inapp(headers) -> bool:
    from app.services import claude_code
    return claude_code.is_inapp(headers.get(INAPP_HEADER))


def own_tab(headers) -> str | None:
    from app.services import claude_code
    return claude_code.inapp_kind(headers.get(INAPP_HEADER))


def gate_reason(name: str, args: dict) -> str | None:
    if not isinstance(args, dict) or name not in GATED_TOOLS:
        return None
    if name == "publish_website" and args.get("action", "publish") != "list":
        return "publishes a website" if args.get("action", "publish") == "publish" else "takes a published website down"
    if name == "review" and args.get("action") in ("share", "stop"):
        return "shares the document for review" if args.get("action") == "share" else "takes the review site down"
    if name in ("save_document", "export_document") and args.get("path"):
        try:
            if Path(str(args["path"])).expanduser().exists():
                return f"overwrites {args['path']}"
        except (OSError, ValueError):
            return None
    if name == "book" and args.get("action") in ("paginate", "sync"):
        return "rewrites the chapter files of the book on disk"
    if name == "book" and args.get("action") == "export" and args.get("path"):
        try:
            if Path(str(args["path"])).expanduser().exists():
                return f"overwrites {args['path']}"
        except (OSError, ValueError):
            return None
    if name == "run_command":
        from app.services import commands as C
        cid = str(args.get("id") or "")
        if C.risky(cid) or (C.meta().get(cid) or {}).get("risky"):
            return f"runs {cid}, which Undo cannot reverse"
    if name == "run_commands":
        from app.services import commands as C
        for c in args.get("commands") or []:
            cid = c.get("command") if isinstance(c, dict) else None
            if cid in GATED_COMMANDS:
                return GATED_COMMANDS[cid]
            if isinstance(cid, str) and cid != "layout.pages.delete" and (C.risky(cid) or (C.meta().get(cid) or {}).get("risky")):
                return f"runs {cid}, which Undo cannot reverse"
            if cid == "layout.pages.delete":
                pages = c["params"].get("pages") if isinstance(c.get("params"), dict) else None
                if not isinstance(pages, list) and pages is not None:
                    return "deletes pages"
                if pages and len(pages) > 1:
                    return f"deletes {len(pages)} pages"
    return None


def short(args: dict, limit: int = 160) -> str:
    s = json.dumps(args, ensure_ascii=False, separators=(",", ":"))
    return s if len(s) <= limit else s[: limit - 1] + "…"


def shown(value, hidden: frozenset = HIDDEN) -> str:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, default=str)
    return "".join(f"\\u{{{ord(ch):04x}}}" if unicodedata.category(ch) in hidden else ch for ch in text)


def ask_name(client: str, own: bool) -> str:
    if own:
        return client
    return f"Outside agent: {shown(unicodedata.normalize('NFKC', str(client or 'agent')))[:NAME_MAX]}"


def _words(key: str) -> list[str]:
    spaced = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", key)
    return [w for w in re.split(r"[\s_\-.]+", spaced.lower()) if w]


def secret_name(key, log: bool = False) -> bool:
    if not isinstance(key, str):
        return False
    words = _words(key)
    if any(w in SECRET_WORDS for w in words):
        return True
    if any(a in KEY_PREFIXES and b == "key" for a, b in zip(words, words[1:])):
        return True
    joined = "".join(words)
    if any(s in joined for s in SECRET_PARTS):
        return True
    return log and "key" in words


def fingerprint(value) -> str:
    text = json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)
    return f"(hidden, fingerprint {hashlib.sha256(text.encode('utf-8', 'surrogatepass')).hexdigest()[:8]})"


def masked(value, key: str = "", log: bool = False):
    if secret_name(key, log) and value not in (None, "", [], {}):
        return fingerprint(value)
    if isinstance(value, dict):
        return {k: masked(v, str(k), log) for k, v in value.items()}
    if isinstance(value, list):
        return [masked(v, key, log) for v in value]
    return value


def has_secret(value, key: str = "") -> bool:
    if secret_name(key) and value not in (None, "", [], {}):
        return True
    if isinstance(value, dict):
        return any(has_secret(v, str(k)) for k, v in value.items())
    if isinstance(value, list):
        return any(has_secret(v, key) for v in value)
    return False


def describe_args(args: dict) -> str:
    parts = [f"{shown(k)}={shown(masked(v, str(k)))}" for k, v in args.items()]
    return ", ".join(parts) if parts else "no arguments"


def question(name: str, args: dict, reason: str | None, paths: list | None = None) -> str:
    if paths:
        head = f"use {name.replace('_', ' ')} on files outside the agent folders, or replace them ({', '.join(shown(str(p), HIDDEN | {'Mn'}) for p in paths)})"
    elif reason:
        head = f"run {name}: it {shown(reason)}"
    else:
        head = f"use {name.replace('_', ' ')}"
    return f"{head} (tool {name}: {describe_args(args)})"


def too_long(text: str, label: str) -> bool:
    return len(text) + len(label) > ASK_ARGS_MAX


def full() -> bool:
    return len(approvals) >= MAX_WAITING


async def ask(client: str, name: str, args: dict, reason: str, gone=None, answers=ANSWERS, label: str | None = None, what: str | None = None) -> bool:
    aid = secrets.token_hex(6)
    fut = asyncio.get_running_loop().create_future()
    now = time.time()
    shown_args = describe_args(args)
    more = {"agent": label or client, "asked": what or question(name, args, reason), "detail": shown_args, "answers": list(answers), "alwaysScope": ALWAYS_SCOPE,
            "expiresAt": now + APPROVAL_WAIT, "wait": APPROVAL_WAIT}
    approvals[aid] = {"id": aid, "client": client, "tool": name, "args": shown_args, "reason": reason, "at": now, **more, "future": fut}
    push("approval", id=aid, client=client, tool=name, reason=reason, at=now, **more)
    outcome = "cancelled"
    try:
        if gone is None:
            ok = await asyncio.wait_for(asyncio.shield(fut), APPROVAL_WAIT)
        else:
            end = time.monotonic() + APPROVAL_WAIT
            while not fut.done():
                if time.monotonic() >= end:
                    raise asyncio.TimeoutError
                if await gone():
                    return False
                await asyncio.wait([fut], timeout=min(0.5, max(0.01, end - time.monotonic())))
            ok = fut.result()
        outcome = "approved" if ok else "declined"
        return ok
    except asyncio.TimeoutError:
        outcome = "expired"
        return False
    finally:
        approvals.pop(aid, None)
        push("approvals", id=aid, withdrawn=True, outcome=outcome)


def decide(aid: str, approve: bool, always: bool = False) -> bool:
    a = approvals.get(aid)
    if not a or a["future"].done():
        return False
    if always and approve and "always" in a["answers"]:
        ALWAYS_TOOLS.add(a["tool"])
    a["future"].set_result(approve)
    return True


def record(client: str, name: str, args: dict, ok: bool, ms: float, text: str, rev0: int) -> None:
    global _seq
    _seq += 1
    clients.get(client, {})["calls"] = clients.get(client, {}).get("calls", 0) + 1
    activity.appendleft({"id": _seq, "at": time.time(), "client": client, "tool": name, "args": short(masked(args, log=True)), "ok": ok, "ms": round(ms),
                         "note": text[:200], "changed": core.rev != rev0})
    push("activity", id=_seq)


def snapshot() -> dict:
    c = choice()
    pol = c["policies"]
    names = sorted(set(clients) | set(pol))
    return {
        "enabled": c["enabled"],
        "seal": c["seal"],
        "sealBroken": c["sealBroken"],
        "folders": c["folders"],
        "alwaysTools": sorted(ALWAYS_TOOLS),
        "endpoint": f"http://{config.HOST}:{config.PORT}/mcp",
        "stdio": "./formdesign mcp",
        "clients": [{**clients.get(n, {"name": n, "version": None, "transport": None, "lastSeen": None, "calls": 0}), "policy": policy(n)} for n in names],
        "approvals": [{k: v for k, v in a.items() if k != "future"} for a in approvals.values()],
        "activity": list(activity)[:60],
    }


def install(client: str, dry: bool) -> str:
    if client not in ("claude", "codex", "cursor", "antigravity"):
        raise ValueError("client is claude, codex, cursor or antigravity")
    script = config.REPO_ROOT / "setup" / "agents.py"
    if config.FROZEN or not script.exists():
        raise ValueError("agent setup runs from a FormDesign source folder: ./formdesign agents install " + client)
    args = [sys.executable, str(script), "install", client] + (["--dry-run"] if dry else [])
    r = subprocess.run(args, cwd=str(config.REPO_ROOT), capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise ValueError((r.stderr or r.stdout).strip() or f"agents install {client} failed")
    return r.stdout.strip()
