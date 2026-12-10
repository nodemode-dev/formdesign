import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

ENGINE = os.environ.get("FORMDESIGN_ENGINE_URL", "http://127.0.0.1:8196").rstrip("/")


def _auth() -> dict:
    from app.core import agent_key, config
    token = agent_key.read(config.DATA_DIR)
    return {"authorization": f"Bearer {token}"} if token else {}


def _post(path: str, body: dict) -> dict:
    req = urllib.request.Request(ENGINE + path, data=json.dumps(body).encode(), method="POST",
                                 headers={"content-type": "application/json", "accept": "application/json, text/event-stream", "user-agent": "formdesign-cli/1", **_auth()})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")
        try:
            detail = json.loads(detail).get("detail", detail)
        except ValueError:
            pass
        raise SystemExit(f"formdesign: {detail}")
    except urllib.error.URLError:
        raise SystemExit(f"formdesign: no engine at {ENGINE}. Start one with ./formdesign or ./formdesign backend.")


def _value(raw: str):
    try:
        return json.loads(raw)
    except ValueError:
        return raw


def params_of(pairs: list[str], extra: str | None) -> dict:
    out = json.loads(extra) if extra else {}
    for p in pairs:
        if "=" not in p:
            raise SystemExit(f"formdesign: `{p}` is not key=value")
        k, v = p.split("=", 1)
        out[k] = _value(v)
    return out


def _tool_text(name: str, arguments: dict) -> dict:
    res = _rpc("tools/call", {"name": name, "arguments": arguments})
    text = " ".join(c.get("text", "") for c in res.get("content", []) if c.get("type") == "text")
    if res.get("isError"):
        raise SystemExit(f"formdesign: {text}")
    try:
        return json.loads(text)
    except ValueError:
        return {"result": text}


def cmd_run(a) -> int:
    r = _tool_text("run_command", {"id": a.id, "params": params_of(a.pairs, a.params)})
    res = r.get("result", r)
    print(json.dumps(res, indent=1, ensure_ascii=False) if a.json or not isinstance(res, str) else res)
    return 0


def cmd_commands(a) -> int:
    items = _tool_text("list_commands", {"limit": 500}).get("commands", [])
    q = (a.q or "").lower()
    rows = [c for c in items if not q or q in c["id"].lower() or q in str(c.get("label", "")).lower() or q in " ".join(c.get("menu") or []).lower()]
    if a.json:
        print(json.dumps(rows, indent=1, ensure_ascii=False))
        return 0
    for c in rows:
        menu = " > ".join(c.get("menu") or [])
        print(f"{c['id']:<34} {c.get('label', ''):<36} {menu}  {c.get('params') or ''}".rstrip())
    print(f"{len(rows)} of {len(items)} commands", file=sys.stderr)
    return 0


def cmd_actions(a) -> int:
    q = urllib.parse.quote(a.q or "")
    try:
        with urllib.request.urlopen(urllib.request.Request(f"{ENGINE}/api/actions?q={q}", headers=_auth()), timeout=60) as r:
            data = json.loads(r.read())
    except urllib.error.URLError:
        raise SystemExit(f"formdesign: no engine at {ENGINE}. Start one with ./formdesign or ./formdesign backend.")
    if a.json:
        print(json.dumps(data, indent=1, ensure_ascii=False))
        return 0
    for o in data["actions"]:
        print(f"{o['kind']:<8} {o['id']:<34} {str(o.get('label') or ''):<34} {o.get('menu') or ''}".rstrip())
    print(" · ".join(f"{v} {k}" for k, v in data["counts"].items()), file=sys.stderr)
    return 0


def _rpc(method: str, params: dict) -> dict:
    r = _post("/mcp", {"jsonrpc": "2.0", "id": 1, "method": method, "params": params})
    if "error" in r:
        raise SystemExit(f"formdesign: {r['error'].get('message')}")
    return r.get("result", {})


def cmd_tools(a) -> int:
    tools = _rpc("tools/list", {}).get("tools", [])
    if a.json:
        print(json.dumps(tools, indent=1, ensure_ascii=False))
        return 0
    for t in tools:
        print(f"{t['name']:<20} {(t.get('description') or '').split('. ')[0]}")
    return 0


def cmd_tool(a) -> int:
    args = json.loads(a.args) if a.args else {}
    res = _rpc("tools/call", {"name": a.name, "arguments": args})
    if a.json:
        print(json.dumps(res, indent=1, ensure_ascii=False))
    else:
        for c in res.get("content", []):
            print(c.get("text") if c.get("type") == "text" else f"[{c.get('type')} {c.get('mimeType', '')}]")
    return 1 if res.get("isError") else 0


def _get(path: str) -> dict:
    try:
        with urllib.request.urlopen(urllib.request.Request(ENGINE + path, headers=_auth()), timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")
        try:
            detail = json.loads(detail).get("detail", detail)
        except ValueError:
            pass
        raise SystemExit(f"formdesign: {detail}")
    except urllib.error.URLError:
        raise SystemExit(f"formdesign: no engine at {ENGINE}. Start one with ./formdesign or ./formdesign backend.")


def cmd_cli(a) -> int:
    if a.action == "list":
        data = _get("/api/commands?q=" + urllib.parse.quote(a.target or ""))
        if a.json:
            print(json.dumps(data, indent=1, ensure_ascii=False))
            return 0
        for c in data["commands"]:
            flag = "!" if c.get("risky") else " "
            print(f"{flag} {c['id']:<36} {str(c.get('label') or ''):<34} {c.get('group') or ''}")
        print(f"{data['count']} commands (! = Undo cannot reverse it)", file=sys.stderr)
        return 0
    if not a.target:
        raise SystemExit("formdesign: name a command id")
    if a.action == "describe":
        c = _get("/api/commands/" + urllib.parse.quote(a.target))
        if a.json:
            print(json.dumps(c, indent=1, ensure_ascii=False))
            return 0
        for k in ("id", "kind", "label", "menu", "group", "description", "when", "params", "keys", "mutates", "risky"):
            if c.get(k) not in (None, "", [], {}):
                print(f"{k:<12} {c[k]}")
        return 0
    res = _tool_text("run_command", {"id": a.target, "params": params_of(a.pairs, a.params)})
    print(json.dumps(res, indent=1, ensure_ascii=False) if a.json else json.dumps(res.get("result"), ensure_ascii=False))
    return 0 if res.get("ran") else 1


def add_parsers(sub) -> dict:
    k = sub.add_parser("cli", help="the shared command catalogue: list [word], describe ID, run ID key=value... (commands Undo cannot reverse wait for the person's approval in Agent Connect, as for any agent)")
    k.add_argument("action", choices=["list", "describe", "run"])
    k.add_argument("target", nargs="?")
    k.add_argument("pairs", nargs="*")
    k.add_argument("--params")
    k.add_argument("--yes", action="store_true", help="accepted and ignored: approval comes from the person, never from the command line")
    k.add_argument("--json", action="store_true")
    c = sub.add_parser("cmd", help="run one engine command on the running engine's open document, e.g. formdesign cmd layout.pages.add count=2")
    c.add_argument("id")
    c.add_argument("pairs", nargs="*", help="key=value parameters; values are read as JSON when they parse")
    c.add_argument("--params", help="parameters as one JSON object")
    c.add_argument("--json", action="store_true")
    l = sub.add_parser("commands", help="list the engine's commands with their menus and parameters")
    l.add_argument("--q", help="filter by id, label or menu")
    l.add_argument("--json", action="store_true")
    x = sub.add_parser("actions", help="everything FormDesign can do in one list: engine commands, tools, window actions and MCP tools")
    x.add_argument("--q", help="filter by id, label or menu")
    x.add_argument("--json", action="store_true")
    t = sub.add_parser("tools", help="list the MCP tools agents get")
    t.add_argument("--json", action="store_true")
    o = sub.add_parser("tool", help="call one MCP tool on the running engine, e.g. formdesign tool preview '{\"page\": 1}'")
    o.add_argument("name")
    o.add_argument("args", nargs="?")
    o.add_argument("--json", action="store_true")
    return {"cmd": cmd_run, "commands": cmd_commands, "actions": cmd_actions, "tools": cmd_tools, "tool": cmd_tool, "cli": cmd_cli}
