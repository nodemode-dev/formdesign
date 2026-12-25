import hashlib
import urllib.parse
from pathlib import Path

from fastapi import APIRouter, Body, File, HTTPException, UploadFile
from fastapi.responses import Response

from app.core import config
from app.engine.core import CoreError, core
from app.engine import documents as docs_engine
from app.engine.documents import EXPORTS, documents
from app.services import autosave

router = APIRouter()


def _fail(exc: Exception) -> HTTPException:
    return HTTPException(422, str(exc))


@router.get("/autosave")
async def autosave_get():
    return {"minutes": autosave.minutes(), "choices": list(autosave.CHOICES)}


@router.get("/documents/recovery")
async def recovery_list():
    return {"documents": docs_engine.left_recovery()}


@router.post("/documents/recovery/open")
async def recovery_open():
    try:
        return {"opened": await docs_engine.open_left_recovery()}
    except CoreError as exc:
        raise _fail(exc) from exc


@router.post("/documents/recovery/discard")
async def recovery_discard():
    docs_engine.discard_left_recovery()
    return {"documents": []}


@router.post("/documents/recovery/clear")
async def recovery_clear():
    docs_engine.clear_recovery()
    return {"ok": True}


@router.post("/autosave")
async def autosave_set(body: dict = Body(...)):
    try:
        return {"minutes": autosave.set_minutes(body.get("minutes")), "choices": list(autosave.CHOICES)}
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


def attachment(name: str) -> str:
    plain = "".join(c if c.isprintable() and c not in '"\\' else "_" for c in name.encode("ascii", "replace").decode())
    return f"attachment; filename=\"{plain}\"; filename*=UTF-8''{urllib.parse.quote(name)}"


@router.get("/documents")
async def list_documents():
    try:
        return await documents.overview()
    except CoreError as exc:
        raise _fail(exc) from exc


@router.get("/documents/recent")
async def recent():
    return documents.recent()


@router.post("/files")
async def upload_files(files: list[UploadFile] = File(...)):
    out = []
    total = 0
    for f in files:
        data = await f.read()
        total += len(data)
        if total > config.MAX_UPLOAD_BYTES:
            raise HTTPException(413, "the upload is larger than 512 MB")
        digest = hashlib.sha1(data).hexdigest()[:16]
        name = "".join(c if (c.isalnum() or c in "._- ") else "_" for c in Path(f.filename or "file").name).strip() or "file"
        target = config.INTAKE_DIR / "uploads" / digest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            target.write_bytes(data)
        out.append({"name": name, "path": str(target), "bytes": len(data)})
    return {"files": out}


@router.post("/documents/new")
async def new(params: dict = Body(default={})):
    try:
        return await documents.new(params, source="window")
    except CoreError as exc:
        raise _fail(exc) from exc


@router.post("/documents/open")
async def open_path(body: dict = Body(...)):
    try:
        return await documents.open_path(str(body.get("path", "")), source="window")
    except CoreError as exc:
        raise _fail(exc) from exc


@router.post("/documents/probe")
async def probe(body: dict = Body(...)):
    from app.services import layoutimport
    return layoutimport.probe(str(body.get("path", "")))


@router.post("/documents/import")
async def import_layout(body: dict = Body(...)):
    from app.services import layoutimport
    try:
        return await layoutimport.open_layout(str(body.get("path", "")), body.get("options") or {})
    except CoreError as exc:
        raise _fail(exc) from exc


@router.post("/documents/upload")
async def upload(file: UploadFile = File(...)):
    data = await file.read()
    if len(data) > config.MAX_UPLOAD_BYTES:
        raise HTTPException(413, "the file is larger than 512 MB")
    try:
        return await documents.open_bytes(file.filename or "Untitled.fdoc", data, source="window")
    except CoreError as exc:
        raise _fail(exc) from exc


@router.post("/documents/save")
async def save(body: dict = Body(default={})):
    try:
        return await documents.save(body.get("path"), source="window", overwrite=body.get("overwrite") is True)
    except docs_engine.FileExists as exc:
        raise HTTPException(409, str(exc)) from exc
    except CoreError as exc:
        raise _fail(exc) from exc


@router.post("/documents/export")
async def export(body: dict = Body(...)):
    fmt = str(body.get("format", "pdf")).lower()
    try:
        info, data, mime = await documents.export(fmt, body.get("path"), body.get("options") or {}, source="window")
    except CoreError as exc:
        raise _fail(exc) from exc
    if data is None:
        return info
    ext = EXPORTS.get(fmt, (None, f".{fmt}"))[1] if fmt in EXPORTS else (".jpg" if fmt in ("jpg", "jpeg") else " site.zip" if fmt in ("web", "website", "site") else f".{fmt}")
    if mime == "application/zip" and fmt == "html":
        ext = ".zip"
    state = await documents.overview()
    title =Path(state["docs"][state["active"]]["title"]).stem if state.get("active") is not None else "FormDesign"
    return Response(data, media_type=mime, headers={"Content-Disposition": attachment(f"{title}{ext}"), "Cache-Control": "no-store"})


@router.post("/documents/activate")
async def activate(body: dict = Body(...)):
    try:
        await core.call("docs.activate", {"index": int(body.get("index", 0))}, source="window")
        return await documents.overview()
    except (CoreError, ValueError, TypeError) as exc:
        raise _fail(exc) from exc


@router.post("/documents/close")
async def close(body: dict = Body(default={})):
    try:
        params = {"index": int(body["index"])} if "index" in body else {}
        await core.call("docs.close", params, source="window")
        return await documents.overview()
    except (CoreError, ValueError, TypeError) as exc:
        raise _fail(exc) from exc
