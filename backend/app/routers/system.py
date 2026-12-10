import platform

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import PlainTextResponse

from app import __version__
from app.core import config, window_key
from app.engine.core import core

router = APIRouter()
NOTICES_CAP = 16 * 1024 * 1024


@router.post("/window/key")
async def claim_window_key(request: Request):
    if window_key.stdout_mode():
        raise HTTPException(404, "Not Found")
    try:
        body = await request.json()
    except ValueError:
        body = {}
    code = body.get("code") if isinstance(body, dict) else None
    if not window_key.STATE["claimed"] and not window_key.claim_printable():
        raise HTTPException(404, window_key.CLAIM_CLOSED)
    key = window_key.claim(code)
    if key is None:
        if window_key.STATE["claimed"] and window_key.code_matches(code):
            raise HTTPException(409, "Another window already holds this engine's window key; use that window, or restart formdesign")
        raise HTTPException(403, window_key.CLAIM_CLOSED)
    return {"key": key}


@router.post("/window/sign")
async def window_sign(request: Request):
    window_key.require(request)
    return window_key.sign_grant()


@router.post("/window/ticket")
async def window_ticket(request: Request):
    window_key.require(request)
    return {"ticket": window_key.ticket()}


@router.get("/version")
async def version():
    return {"app": "formdesign", "version": __version__, "core": core.version, "coreRunning": core.alive()}


@router.get("/notices", response_class=PlainTextResponse)
async def notices():
    try:
        with open(config.notices_path(), encoding="utf-8") as handle:
            text = handle.read(NOTICES_CAP + 1)
    except OSError:
        raise HTTPException(404, "The third-party notices are not in this build") from None
    if len(text) > NOTICES_CAP:
        raise HTTPException(500, "The third-party notices file is larger than expected")
    return PlainTextResponse(text, headers={"Cache-Control": "no-store"})


@router.get("/health")
async def health():
    return {"ok": core.alive(), "core": core.version, "restarts": core.restarts}


@router.get("/capabilities")
async def capabilities():
    return {
        "version": __version__,
        "platform": platform.system().lower(),
        "core": {"running": core.alive(), "version": core.version, "binary": str(core.binary) if core.binary else None},
        "dataDir": str(config.DATA_DIR),
        "paths": {"projects": str(config.PROJECTS_DIR), "exports": str(config.EXPORTS_DIR), "templates": str(config.TEMPLATES_USER_DIR),
                  "brands": str(config.BRANDS_DIR), "intake": str(config.INTAKE_DIR)},
        "fontDirs": [str(d) for d in config.font_dirs()],
        "mcp": f"http://127.0.0.1:{config.PORT}/mcp",
        "secondWindowClaim": window_key.STATE["secondClaim"],
    }
