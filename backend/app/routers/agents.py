import asyncio

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from app.core import config, window_key
from app.core.local_guard import from_window
from app.engine.core import core
from app.routers.terminal import _guard
from app.services import agents as A

router = APIRouter()
_window_actions: list[dict] = []


def window_only(request: Request) -> None:
    window_key.require(request)
    if not from_window(request.headers.get("origin"), request.headers.get("host", ""), config.window_origins()):
        raise HTTPException(403, "only FormDesign's own window changes agent access")


class Policy(BaseModel):
    client: str
    policy: str


class Decision(BaseModel):
    approve: bool
    always: bool = False


class Install(BaseModel):
    client: str
    dry: bool = False


class Enabled(BaseModel):
    enabled: bool


class Folders(BaseModel):
    folders: list


class WindowActions(BaseModel):
    actions: list[dict]


@router.get("/agents")
async def agents(request: Request):
    window_key.require(request)
    return A.snapshot()


@router.post("/agents/enabled")
async def agents_enabled(body: Enabled, request: Request):
    window_only(request)
    A.set_enabled(body.enabled)
    return {"enabled": body.enabled}


@router.post("/agents/policy")
async def agents_policy(body: Policy, request: Request):
    window_only(request)
    try:
        A.set_policy(body.client, body.policy)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"ok": True}


@router.post("/agents/approvals/{aid}")
async def agents_decide(aid: str, body: Decision, request: Request):
    window_only(request)
    if body.always and not body.approve:
        raise HTTPException(400, "always goes with approve: true; to refuse an agent every time, set its policy to deny")
    if not A.decide(aid, body.approve, body.always):
        raise HTTPException(404, "that request is no longer waiting")
    return {"ok": True, "always": body.always}


@router.post("/agents/folders")
async def agents_folders(body: Folders, request: Request):
    window_only(request)
    try:
        return {"folders": A.set_folders(body.folders)}
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("/agents/programs")
async def agents_programs(request: Request, fresh: bool = False):
    window_key.require(request)
    from app.services import agent_programs
    return await asyncio.to_thread(agent_programs.status, fresh)


class InstallTab(BaseModel):
    kind: str
    cols: int = 100
    rows: int = 30


@router.post("/agents/programs/install")
async def agents_program_install(body: InstallTab, request: Request):
    window_only(request)
    from app.services.pty import terminals
    try:
        s = await terminals.install(body.kind, body.cols, body.rows)
    except KeyError:
        raise HTTPException(404, f"FormDesign knows no agent program named {body.kind[:40]!r}")
    except LookupError as e:
        raise HTTPException(409, str(e))
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"id": s.id, "preset": s.preset, "title": s.title, "reused": False}


@router.post("/agents/turn")
async def agents_turn_end(request: Request):
    """Ends the agents' open turns: their next changes start a new undo step. Claude Code's UserPromptSubmit hook in
    this repository calls it, so one prompt's work is one Undo. It can only split undo steps, never merge or drop them."""
    _guard(request)
    return {"ended": A.end_turns()}


@router.post("/agents/install")
async def agents_install(body: Install, request: Request):
    window_only(request)
    try:
        text = await asyncio.to_thread(A.install, body.client, body.dry)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"ok": True, "text": text}


@router.post("/actions/window")
async def actions_window(body: WindowActions, request: Request):
    _guard(request)
    keep = []
    for a in body.actions[:2000]:
        if isinstance(a.get("id"), str):
            keep.append({"id": a["id"], "label": str(a.get("label") or a["id"])[:120], "keys": [str(k) for k in (a.get("keys") or [])][:4], "menu": str(a.get("menu") or "")[:160]})
    _window_actions[:] = keep
    return {"ok": True, "count": len(keep)}


@router.get("/actions")
async def actions(request: Request, q: str = ""):
    """Everything a person or an agent can do, from one list: engine commands, tools and the window's own actions."""
    _guard(request)
    from app.routers.mcp import TOOLS
    cmds = (await core.call("commands", {})).result
    cmds = cmds.get("commands", cmds) if isinstance(cmds, dict) else cmds
    tools = (await core.call("tools", {})).result
    tools = tools.get("tools", tools) if isinstance(tools, dict) else tools
    flat = [t for g in tools for t in (g if isinstance(g, list) else [g])] if isinstance(tools, list) else []
    out = [{"kind": "command", "id": c["id"], "label": c.get("label"), "menu": " > ".join(c.get("menu") or []), "keys": [c["shortcut"]] if c.get("shortcut") else [],
            "params": c.get("params"), "reach": ["menu", "search", "cli: formdesign cmd", "mcp: run_commands"]} for c in cmds]
    out += [{"kind": "tool", "id": t.get("id"), "label": t.get("label"), "menu": "Tools", "keys": [t["shortcut"]] if t.get("shortcut") else [],
             "reach": ["rail", "search", "mcp: show tool"]} for t in flat if isinstance(t, dict)]
    out += [{"kind": "window", **w, "reach": ["menu", "search"]} for w in _window_actions if not any(o["id"] == w["id"] for o in out)]
    out += [{"kind": "mcp", "id": t["name"], "label": t["name"], "menu": "", "keys": [], "reach": ["mcp", "cli: formdesign tool"]} for t in TOOLS]
    ql = q.lower().strip()
    if ql:
        out = [o for o in out if ql in str(o["id"]).lower() or ql in str(o.get("label") or "").lower() or ql in str(o.get("menu") or "").lower()]
    counts = {k: sum(1 for o in out if o["kind"] == k) for k in ("command", "tool", "window", "mcp")}
    return {"counts": counts, "actions": out}
