from fastapi import APIRouter, Body, HTTPException

from app.engine.core import CoreError
from app.services import link

router = APIRouter(prefix="/link")


async def _run(work):
    try:
        return await work
    except (link.LinkError, CoreError) as exc:
        raise HTTPException(422, str(exc)) from exc


def _whole(value) -> int | None:
    return value if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else None


@router.get("")
async def state():
    return await _run(link.state())


@router.post("/send")
async def send(body: dict = Body(...)):
    return await _run(link.send(str(body.get("to") or ""), str(body.get("what") or ""), str(body.get("kind") or ""), str(body.get("format") or ""), _whole(body.get("page"))))


@router.post("/open-app")
async def open_app(body: dict = Body(...)):
    return await _run(link.open_app(str(body.get("app") or "")))


@router.get("/editor")
async def editor(item: int):
    if not link.ready():
        return {"editor": None}
    try:
        found = await link.editor_for(item)
    except (link.LinkError, CoreError):
        return {"editor": None}
    return {"editor": {k: found[k] for k in ("app", "name", "role")}}


@router.post("/edit")
async def edit(body: dict = Body(default={})):
    return await _run(link.edit_in(_whole(body.get("item"))))


@router.get("/back")
async def back():
    return {"sendBack": await _run(link.can_return()) if link.ready() else None}


@router.post("/back")
async def send_back():
    return await _run(link.send_back())


@router.post("/parcels/{ident}/open")
async def open_parcel(ident: str):
    return await _run(link.open_parcel(ident))


@router.post("/parcels/{ident}/place")
async def place_parcel(ident: str, body: dict = Body(default={})):
    try:
        return await _run(link.place_parcel(ident, _whole(body.get("page"))))
    except link.Choose as exc:
        return {"choose": exc.args[0]}


@router.post("/parcels/{ident}/replace")
async def replace_parcel(ident: str):
    return await _run(link.replace_parcel(ident))


@router.post("/parcels/{ident}/decline")
async def decline(ident: str):
    return await _run(link.decline(ident))
