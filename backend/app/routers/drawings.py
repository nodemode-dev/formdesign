import asyncio
import base64
import hashlib
import json
from pathlib import Path

from fastapi import APIRouter, Body, HTTPException
from fastapi.responses import Response

from app.core import config
from app.engine.core import CoreError, core
from app.services import vectorimport

router = APIRouter(prefix="/place/drawing")
RECORD = config.BACKEND_DIR / "vectorimport.json"


def _record() -> dict | None:
    try:
        found = json.loads(RECORD.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return found if found.get("targets", {}).get(vectorimport.triple()) else None


def _where(name: str) -> Path:
    return config.CACHE_DIR / "drawings" / name


def _fail(exc: vectorimport.VectorImportError) -> HTTPException:
    if exc.kind != "missing":
        return HTTPException(422, str(exc))
    tail = "Install it to place this drawing." if _record() else "There is no reader for this computer yet. Save the drawing as SVG or PDF and place that instead."
    return HTTPException(424, f"The reader for .cdr and .cmx drawings is not installed. {tail}")


@router.get("")
async def status():
    return {"installed": vectorimport.find(config.DATA_DIR) is not None, "canInstall": _record() is not None}


@router.post("/install")
async def install():
    record = _record()
    if record is None:
        raise HTTPException(422, "There is no reader for .cdr and .cmx drawings for this computer yet.")
    try:
        await asyncio.to_thread(vectorimport.install, record, config.DATA_DIR)
    except vectorimport.VectorImportError as exc:
        raise HTTPException(502, str(exc)) from exc
    return await status()


@router.post("/scan")
async def scan(body: dict = Body(...)):
    path = Path(str(body.get("path") or ""))
    if path.suffix.lower() not in vectorimport.EXTENSIONS or not path.is_file():
        raise HTTPException(422, "Choose a .cdr or .cmx drawing.")
    try:
        found = await asyncio.to_thread(vectorimport.read_drawing, path, config.DATA_DIR)
    except vectorimport.VectorImportError as exc:
        raise _fail(exc) from exc
    token = hashlib.sha256(f"{path}\n{path.stat().st_mtime_ns}".encode()).hexdigest()[:24]
    folder = _where(token)
    folder.mkdir(parents=True, exist_ok=True)
    pages = []
    for i, page in enumerate(found.pages):
        (folder / f"{i}.svg").write_text(page.svg, encoding="utf-8")
        pages.append({"index": i, "width": page.width, "height": page.height, "unit": page.unit})
    return {"token": token, "name": path.name, "pages": pages, "warnings": found.warnings[:20], "fonts": found.fonts[:50]}


@router.get("/{token}/{index}/preview")
async def preview(token: str, index: int):
    return Response(base64.b64decode(_page(token, index)), media_type="image/svg+xml", headers={"Cache-Control": "no-store", "Content-Security-Policy": "sandbox; default-src 'none'; img-src data:; style-src 'unsafe-inline'"})


def _page(token: str, index: int) -> str:
    if not token.isalnum() or index < 0:
        raise HTTPException(404, "no such page")
    try:
        return base64.b64encode((_where(token) / f"{index}.svg").read_bytes()).decode()
    except OSError as exc:
        raise HTTPException(404, "no such page") from exc


@router.post("/{token}/{index}")
async def place(token: str, index: int, body: dict = Body(default={})):
    data = _page(token, index)
    stem = Path(str(body.get("name") or "Drawing")).stem or "Drawing"
    params = {"name": f"{stem} {index + 1}.svg" if body.get("many") else f"{stem}.svg", "base64": data}
    if body.get("frame"):
        params["frame"] = body["frame"]
    try:
        return await core.exec("file.place", params, source="window")
    except CoreError as exc:
        raise HTTPException(422, str(exc)) from exc
