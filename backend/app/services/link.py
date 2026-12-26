import asyncio
import base64
import io
import json
import logging
import os
import secrets
import subprocess
import sys
import time
from pathlib import Path

from app import __version__
from app.core import config, startup
from app.core.files import write_atomic
from app.engine.core import CoreError, core
from app.engine.documents import documents
from app.services import drawingdoc

if not config.FROZEN and str(config.BACKEND_DIR / "vendor") not in sys.path:
    sys.path.insert(0, str(config.BACKEND_DIR / "vendor"))
try:
    import formlink
except ImportError:
    formlink = None

log = logging.getLogger("formdesign.link")

ME = "formdesign"
ACCEPTS = [("vector", ["svg"]), ("picture", ["png", "tiff", "psd"]), ("layout", ["pdf", "idml"]), ("document", ["docx", "md"])]
DOES = ["place", "layout"]
SENDS = {"vector": ("svg",), "picture": ("png", "tiff", "psd"), "layout": ("idml", "pdf")}
EDITORS = {"picture": "formvis", "drawing": "formpath"}
EDITOR_NAMES = {"formvis": "FormVis", "formpath": "FormPath"}
MIMES = {"image/png": "png", "image/tiff": "tiff", "image/vnd.adobe.photoshop": "psd"}
PLACEABLE = {"svg", "png", "tiff", "psd", "pdf", "docx", "md"}
REPLACES = {"svg", "png", "tiff", "psd", "pdf"}
WHOLE = {"vector", "picture", "layout"}
PRINT_SCALE = 300 / 72
MAX_SIDE = 12000
POLL_INBOX = 2.0
POLL_APPS = 6.0
OPEN_WAIT = 45.0
LEDGER_KEEP = 200
LEDGER_AGE = 90 * 86400
SESSION = secrets.token_hex(8)


class LinkError(ValueError):
    pass


_task: asyncio.Task | None = None
_shown: str = ""
_returns: dict[int, dict] = {}


def ready() -> bool:
    return formlink is not None and not config.ANDROID


def _need() -> None:
    if not ready():
        raise LinkError("Sending to the other Form apps is not installed in this copy of FormDesign. Run ./formdesign install-link.")


def _call(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except formlink.LinkError as exc:
        raise LinkError(_sentence(str(exc))) from exc
    except OSError as exc:
        raise LinkError(f"The folder the Form apps share cannot be used: {exc.strerror or exc}.") from exc


def _sentence(text: str) -> str:
    text = text.strip()
    return f"{text[:1].upper()}{text[1:]}{'' if text.endswith('.') else '.'}"


async def _away(fn, *args, **kwargs):
    return await asyncio.to_thread(_call, fn, *args, **kwargs)


def _ledger_file() -> Path:
    return config.DATA_DIR / "sent.json"


def _ledger() -> dict[str, dict]:
    try:
        found = json.loads(_ledger_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {k: v for k, v in found.items() if isinstance(v, dict)} if isinstance(found, dict) else {}


def _remember(entry: dict) -> str:
    token = secrets.token_urlsafe(16)
    now = time.time()
    kept = sorted(((k, v) for k, v in _ledger().items() if now - float(v.get("at") or 0) < LEDGER_AGE), key=lambda kv: kv[1].get("at") or 0)[-(LEDGER_KEEP - 1):]
    write_atomic(_ledger_file(), json.dumps({**dict(kept), token: {**entry, "session": SESSION, "at": now}}, indent=1).encode())
    return token


def start() -> None:
    global _task
    if not ready():
        return
    try:
        _call(formlink.announce, ME, "FormDesign", __version__, f"http://127.0.0.1:{config.PORT}", ACCEPTS, DOES)
    except LinkError as exc:
        log.warning("not visible to the other Form apps: %s", exc)
        return
    _task = asyncio.create_task(_watch())


async def stop() -> None:
    global _task
    if _task:
        _task.cancel()
        await asyncio.gather(_task, return_exceptions=True)
        _task = None
        await asyncio.to_thread(formlink.withdraw)


async def _watch() -> None:
    global _shown
    last = 0.0
    seen: list[dict] = []
    while True:
        try:
            parcels = await waiting()
            if core.listeners and time.monotonic() - last >= POLL_APPS:
                seen, last = await apps(), time.monotonic()
            now = json.dumps([parcels, seen], sort_keys=True)
            if now != _shown:
                _shown = now
                core.announce({"type": "link", "parcels": parcels, "apps": seen})
        except (LinkError, CoreError) as exc:
            log.warning("inbox not read: %s", exc)
        except Exception:
            log.exception("inbox not read")
        await asyncio.sleep(POLL_INBOX)


def _name(app: str) -> str:
    if not app:
        return ""
    try:
        return next((a.name for a in formlink.apps(probe=False) if a.app == app and a.ready), EDITOR_NAMES.get(app, app))
    except (formlink.LinkError, OSError):
        return EDITOR_NAMES.get(app, app)


def _best(parcel) -> int:
    known = {f for _, formats in ACCEPTS for f in formats}
    return next((i for i, f in enumerate(parcel.files) if f.format in known), 0)


async def waiting() -> list[dict]:
    if not ready():
        return []
    parcels = await _away(formlink.inbox, ME)
    names = {a: await asyncio.to_thread(_name, a) for a in {p.sender for p in parcels}}
    out = []
    for p in parcels:
        fmt = p.files[_best(p)].format
        answer = _ledger().get(p.back.document) if p.returned else None
        out.append({"id": p.id, "from": p.sender, "name": names[p.sender], "kind": p.kind, "title": p.title or p.files[0].name, "format": fmt, "returned": bool(p.returned),
                    "document": (answer or {}).get("title") or "", "canOpen": any(k == p.kind and fmt in f for k, f in ACCEPTS), "canPlace": fmt in PLACEABLE,
                    "canReplace": bool(answer) and fmt in REPLACES, "wantsBack": bool(p.back) and not p.returned and p.kind in WHOLE})
    return out


async def apps() -> list[dict]:
    if not ready():
        return []
    found = [a for a in await _away(formlink.apps) if a.app != ME]
    rows = []
    for a in found:
        takes = [{"kind": k, "formats": [f for f in formats if a.takes(k, f)]} for k, formats in SENDS.items()]
        takes = [t for t in takes if t["formats"]]
        if takes or (a.app in EDITOR_NAMES and a.installed and not a.ready):
            rows.append({"app": a.app, "name": a.name if a.ready else EDITOR_NAMES.get(a.app, a.name), "running": a.running, "installed": a.installed, "ready": a.ready, "takes": takes})
    return sorted(rows, key=lambda r: (not r["running"], r["name"].lower()))


async def _app(app: str):
    return next((a for a in await _away(formlink.apps) if a.app == app), None)


def _program(path: Path, app: str) -> Path | None:
    if sys.platform == "darwin":
        return path if path.suffix == ".app" else next(iter(sorted(path.glob("*.app"))), None) if path.is_dir() else None
    if path.is_file():
        return path if os.access(path, os.X_OK) else None
    exe = ".exe" if startup.WINDOWS else ""
    title = EDITOR_NAMES.get(app, app)
    for place in (path, path / "bin", path / "usr" / "bin"):
        for name in (f"{app}{exe}", f"{title}{exe}", "AppRun"):
            if (place / name).is_file() and os.access(place / name, os.X_OK):
                return place / name
    return next((p for p in sorted(path.glob("*.AppImage")) if os.access(p, os.X_OK)), None)


def _launch(program: Path) -> bool:
    if sys.platform != "darwin":
        return startup.open_app(program)
    try:
        return subprocess.run(["/usr/bin/open", str(program)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20, check=False).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


async def open_app(app: str) -> dict:
    _need()
    found = await _app(app)
    name = await asyncio.to_thread(_name, app)
    if found and found.running:
        return {"app": app, "name": name, "running": True}
    if not found or not found.installed or not found.path:
        raise LinkError(f"{name} is not installed through FormPortal on this computer. Open it yourself, then send again.")
    program = _program(Path(found.path), app)
    if program is None or not await asyncio.to_thread(_launch, program):
        raise LinkError(f"{name} could not be opened. Open it yourself, then send again.")
    until = time.monotonic() + OPEN_WAIT
    while time.monotonic() < until:
        await asyncio.sleep(1)
        found = await _app(app)
        if found and found.running:
            return {"app": app, "name": found.name, "running": True}
    raise LinkError(f"{name} was opened but has not answered yet. Send again when its window is ready; an older version cannot receive work from FormDesign.")


async def _active() -> tuple[int, dict]:
    view = await documents.overview()
    if view["active"] is None:
        raise LinkError("Open a document first.")
    d = view["docs"][view["active"]]
    return d["uid"], d


async def _selection() -> list[int]:
    sel = (await core.state()).get("selection") or {}
    return [int(i) for i in sel.get("items") or []]


async def _placed(item: int) -> dict | None:
    for a in await core.exec("links.list") or []:
        if any(u.get("id") == item for u in a.get("uses") or []):
            return a
    return None


async def _bytes(asset: dict) -> bytes:
    try:
        return (await core.call("web.asset", {"asset": asset["asset"]})).bin or b""
    except CoreError:
        path = asset.get("path")
        if not path:
            raise
        try:
            return await asyncio.to_thread(Path(path).read_bytes)
        except OSError as exc:
            raise LinkError(f"{asset['name']} cannot be read from {path}. Relink it first.") from exc


def _as_png(data: bytes) -> bytes:
    from PIL import Image
    with Image.open(io.BytesIO(data)) as im:
        dpi = im.info.get("dpi")
        if im.mode not in ("RGB", "RGBA", "L", "LA", "I;16"):
            im = im.convert("RGBA" if "transparency" in im.info or im.mode in ("PA", "RGBa") else "RGB")
        out = io.BytesIO()
        im.save(out, "PNG", **({"dpi": dpi} if dpi else {}), **({"icc_profile": im.info["icc_profile"]} if im.info.get("icc_profile") else {}))
    return out.getvalue()


def _role(asset: dict | None) -> str:
    mime = (asset or {}).get("mime") or ""
    if not asset or mime == "image/svg+xml":
        return "drawing"
    if mime == "application/pdf":
        return "page"
    return "picture" if mime.startswith("image/") else ""


def _takes(target, kind: str, fmt: str) -> bool:
    return target is None or target.takes(kind, fmt)


async def _export_svg(**params) -> bytes:
    r = await core.exec("file.exportSvg", params)
    return base64.b64decode(r["base64"])


async def _export_png(**params) -> bytes:
    return (await core.call("page.png", {"format": "png", **params})).bin or b""


async def _original(asset: dict, target, kind: str, fmt: str) -> tuple[str, str, bytes] | None:
    role = _role(asset)
    if role == "drawing" and kind in ("", "vector") and _takes(target, "vector", "svg"):
        return "vector", "svg", await _bytes(asset)
    if role == "page" and kind in ("", "layout") and fmt in ("", "pdf") and _takes(target, "layout", "pdf"):
        return "layout", "pdf", await _bytes(asset)
    if role == "picture" and kind in ("", "picture"):
        own = MIMES.get(asset["mime"])
        if own and fmt in ("", own) and _takes(target, "picture", own):
            return "picture", own, await _bytes(asset)
        if fmt in ("", "png") and _takes(target, "picture", "png"):
            data = await _bytes(asset)
            try:
                return "picture", "png", await asyncio.to_thread(_as_png, data)
            except (OSError, ValueError) as exc:
                raise LinkError(f"{asset['name']} cannot be made into a PNG.") from exc
    return None


async def _artwork(item: int, target) -> tuple[str, str, bytes, bytes | None] | None:
    if not (await _object(item) or {}).get("artwork") or not _takes(target, "vector", "svg"):
        return None
    source = await core.exec("artwork.source", {"id": item})
    if not source.get("svg"):
        return None
    whole = await asyncio.to_thread(lambda: drawingdoc.pack(json.loads(source["doc"]))) if source.get("doc") and _takes(target, "vector", "fpth") else None
    return "vector", "svg", source["svg"].encode(), whole


async def _make(what: str, ids: list[int], page: int, target, kind: str, fmt: str) -> tuple[str, str, bytes, bytes | None]:
    if what == "selection":
        if not ids:
            raise LinkError("Select what to send first.")
        art = await _artwork(ids[0], target) if len(ids) == 1 and kind in ("", "vector") and fmt in ("", "svg") else None
        if art:
            return art
        asset = await _placed(ids[0]) if len(ids) == 1 else None
        if asset:
            made = await _original(asset, target, kind, fmt)
            if made:
                return *made, None
        order = [("vector", "svg"), ("picture", "png")]
    elif what == "page":
        order = [("vector", "svg"), ("picture", "png"), ("layout", "pdf")]
    elif what == "document":
        order = [("layout", "idml"), ("layout", "pdf")]
    else:
        raise LinkError("Send the selection, the page or the document.")
    choice = next(((k, f) for k, f in order if kind in ("", k) and fmt in ("", f) and _takes(target, k, f)), None)
    if choice is None:
        raise LinkError(f"{target.name if target else 'That app'} cannot take the {what} in that form.")
    k, f = choice
    if f == "svg":
        return k, f, await _export_svg(**({"ids": ids} if what == "selection" else {"page": page + 1})), None
    if f == "png":
        return k, f, await _export_png(**({"ids": ids} if what == "selection" else {"page": page}), scale=PRINT_SCALE), None
    _, data, _ = await documents.export(f, None, {"pages": f"+{page + 1}"} if what == "page" else {})
    return k, f, data or b"", None


async def _post(to: str, kind: str, fmt: str, data: bytes, title: str, back: dict | None, whole: bytes | None = None) -> dict:
    files = [(formlink.safe_name(title, fmt), data), *([(formlink.safe_name(title, "fpth"), whole)] if whole else [])]
    ident = await _away(formlink.send, to, kind, files, title[:200], back)
    target = await _app(to)
    return {"id": ident, "to": to, "name": target.name if target else to, "kind": kind, "format": fmt, "title": title, "running": bool(target and target.running)}


async def _target(to: str):
    target = await _app(to)
    if target is None or not target.ready:
        name = await asyncio.to_thread(_name, to)
        raise LinkError(f"{name} is not running, or its version cannot receive work from FormDesign yet. Open {name} first.")
    return target


async def send(to: str, what: str = "", kind: str = "", fmt: str = "", page: int | None = None, ids: list[int] | None = None) -> dict:
    _need()
    target = await _target(to)
    _, doc = await _active()
    chosen = ids if ids else await _selection()
    if not what:
        what = "selection" if chosen else "document" if any(target.takes("layout", f) for f in SENDS["layout"]) else "page"
    kind, fmt, data, whole = await _make(what, chosen, page or 0, target, kind, fmt)
    return await _post(to, kind, fmt, data, _title(doc), None, whole)


def _title(doc: dict) -> str:
    return Path(doc.get("title") or "Untitled").stem or "Untitled"


async def _object(item: int) -> dict | None:
    stack = [i for s in (await core.inspect()).get("spreads") or [] for i in s.get("items") or []]
    while stack:
        one = stack.pop()
        if one.get("id") == item:
            return one
        stack += one.get("children") or []
    return None


def _drawn(one: dict | None) -> bool:
    if one is None:
        return False
    if one.get("artwork"):
        return True
    if one.get("kind") == "group":
        return bool(one.get("children")) and all(_drawn(c) for c in one["children"])
    return str(one.get("kind") or "").startswith("<")


async def editor_for(item: int) -> dict:
    asset = await _placed(item)
    role = _role(asset) if asset else "drawing" if _drawn(await _object(item)) else ""
    if role == "page":
        raise LinkError("A placed PDF page cannot be edited in another app. Place the drawing as SVG to edit it.")
    if not role:
        raise LinkError("Select a placed picture, a placed drawing or an object drawn on the page. Text stays in FormDesign.")
    app = EDITORS["picture" if role == "picture" else "drawing"]
    return {"app": app, "name": await asyncio.to_thread(_name, app), "role": role, "asset": asset}


async def edit_in(item: int | None = None) -> dict:
    _need()
    if item is None:
        picked = await _selection()
        if len(picked) != 1:
            raise LinkError("Select one placed picture or drawing.")
        item = picked[0]
    uid, doc = await _active()
    where = await editor_for(item)
    target = await _target(where["app"])
    asset = where["asset"]
    made, whole = await _original(asset, target, "", "") if asset else None, None
    if made is None:
        if asset or not target.takes("vector", "svg"):
            raise LinkError(f"{target.name} cannot take this object.")
        *made, whole = await _artwork(item, target) or ("vector", "svg", await _export_svg(ids=[item]), None)
    kind, fmt, data = made
    title = Path(asset["name"]).stem if asset else _title(doc)
    token = _remember({"uid": uid, "path": doc.get("path"), "title": doc.get("title") or "Untitled", "item": item})
    return await _post(where["app"], kind, fmt, data, title, {"app": ME, "document": token, "object": str(item)}, whole)


async def _claim(ident: str):
    _need()
    return await _away(formlink.take, ME, ident)


async def _with(ident: str, act) -> dict:
    parcel = await _claim(ident)
    try:
        at = _best(parcel)
        done = await act(parcel, parcel.files[at], await _away(parcel.read, at))
    except BaseException:
        await asyncio.to_thread(formlink.release, ME, ident)
        raise
    await asyncio.to_thread(formlink.drop, ME, ident)
    return done


async def _new_from(name: str, title: str, data: bytes) -> dict:
    b64 = base64.b64encode(data).decode()
    size = await core.exec("file.measure", {"name": name, "base64": b64})
    w, h = max(1.0, size["width"]), max(1.0, size["height"])
    await documents.new({"width": w, "height": h, "pages": 1, "facingPages": False, "margins": 0, "bleed": 0, "title": title}, source="window")
    frame = await core.exec("frame.create", {"spread": 0, "rect": [0, 0, w, h], "content": "graphic"}, source="window")
    await core.exec("file.place", {"name": name, "base64": b64, "frame": frame["id"]}, source="window")
    return size


async def _new_text(name: str, title: str, data: bytes) -> None:
    await documents.new({"preset": "Letter", "pages": 1, "facingPages": False, "margins": 54, "title": title}, source="window")
    page = (await core.inspect())["spreads"][0]["pages"][0]["bounds"]
    frame = await core.exec("frame.create", {"spread": 0, "rect": [page[0] + 54, page[1] + 54, page[2] - 54, page[3] - 54], "content": "text"}, source="window")
    await core.exec("file.place", {"name": name, "base64": base64.b64encode(data).decode(), "frame": frame["id"]}, source="window")


async def open_parcel(ident: str) -> dict:
    async def act(parcel, one, data: bytes) -> dict:
        title = parcel.title or Path(one.name).stem
        name = formlink.safe_name(title, one.format)
        size = None
        if one.format == "idml":
            await documents.open_bytes(name, data, source="window")
        elif one.format == "pdf":
            from app.services import layoutimport
            path = layoutimport.new_work("link") / name
            await asyncio.to_thread(path.write_bytes, data)
            await layoutimport.open_layout(str(path))
        elif one.format in ("docx", "md"):
            await _new_text(name, title, data)
        elif one.format in REPLACES:
            size = await _new_from(name, title, data)
        else:
            raise LinkError(f"FormDesign cannot open {one.format} files.")
        uid, _ = await _active()
        if parcel.back and not parcel.returned and parcel.kind in WHOLE:
            _returns[uid] = {"back": parcel.back.as_dict(), "to": parcel.sender, "name": await asyncio.to_thread(_name, parcel.sender), "kind": parcel.kind, "format": one.format,
                             "title": title, "pixels": max((size or {}).get("pixels") or [0])}
        return {"opened": title, "sendBack": uid in _returns}
    return await _with(ident, act)


class Choose(Exception):
    pass


def _pdf_pages(data: bytes) -> int:
    from pypdf import PdfReader
    try:
        return len(PdfReader(io.BytesIO(data)).pages)
    except Exception as exc:
        raise LinkError("This PDF cannot be read.") from exc


async def place_parcel(ident: str, page: int | None = None) -> dict:
    await _active()

    async def act(parcel, one, data: bytes) -> dict:
        nonlocal page
        if one.format not in PLACEABLE:
            raise LinkError(f"A {one.format} file opens as a document of its own. Choose Open.")
        if page is None and one.format == "pdf":
            count = _pdf_pages(data)
            if count > 1:
                raise Choose(count)
        page = page or 0
        name = formlink.safe_name(parcel.title or Path(one.name).stem, one.format)
        if one.format not in ("docx", "md"):
            await core.exec("file.measure", {"name": name, "base64": base64.b64encode(data).decode(), "page": page})
        await core.exec("file.place", {"name": name, "base64": base64.b64encode(data).decode(), "page": page}, source="window")
        return {"loaded": name}
    return await _with(ident, act)


async def _find(entry: dict) -> None:
    view = await documents.overview()
    rows = list(enumerate(view["docs"]))
    hit = next((i for i, d in rows if entry.get("session") == SESSION and d["uid"] == entry.get("uid")), None)
    if hit is None and entry.get("path"):
        hit = next((i for i, d in rows if d.get("path") == entry["path"]), None)
        if hit is None and Path(entry["path"]).is_file():
            await documents.open_path(entry["path"], source="window")
            return
    if hit is None:
        raise LinkError(f"{entry.get('title') or 'The document'} is not open and was never saved, so its frame cannot be found. Choose Place to put this in another document.")
    if hit != view["active"]:
        await core.call("docs.activate", {"index": hit}, source="window")


async def _redrawn(parcel, svg: bytes) -> dict:
    out = {"svg": svg.decode("utf-8", "replace")}
    at = next((i for i, f in enumerate(parcel.files) if f.format == "fpth"), None)
    if at is not None:
        raw = await _away(parcel.read, at)
        try:
            doc = await asyncio.to_thread(drawingdoc.unpack, raw)
        except drawingdoc.DrawingError as exc:
            raise LinkError(str(exc)) from exc
        size = drawingdoc.size(doc)
        out |= {"doc": json.dumps(doc, ensure_ascii=False), **({"width": size[0], "height": size[1]} if size else {})}
    return out


async def replace_parcel(ident: str) -> dict:
    async def act(parcel, one, data: bytes) -> dict:
        entry = _ledger().get(parcel.back.document) if parcel.returned else None
        if entry is None:
            raise LinkError("FormDesign no longer knows which object this belongs to. Choose Open or Place.")
        if one.format not in REPLACES:
            raise LinkError(f"A {one.format} file cannot fill a frame. Choose Open.")
        await _find(entry)
        item = int(entry["item"])
        try:
            if one.format == "svg" and (await _object(item) or {}).get("artwork"):
                done = await core.exec("artwork.edit", {"id": item, **await _redrawn(parcel, data)}, source="window")
            else:
                done = await core.exec("frame.replaceContent", {"id": item, "name": one.name, "base64": base64.b64encode(data).decode()}, source="window")
        except CoreError as exc:
            if str(exc).startswith("no object with id"):
                raise LinkError(f"The object is no longer in {entry.get('title') or 'the document'}. Choose Place to put this somewhere else.") from exc
            raise
        return {"replaced": done["id"], "document": entry.get("title")}
    return await _with(ident, act)


async def decline(ident: str) -> dict:
    _need()
    return {"declined": await _away(formlink.drop, ME, ident)}


async def can_return() -> dict | None:
    st = await core.state()
    if st.get("active") is None:
        return None
    found = _returns.get(st["docs"][st["active"]]["uid"])
    return {"app": found["to"], "name": found["name"], "title": found["title"]} if found else None


async def send_back() -> dict:
    _need()
    uid, _ = await _active()
    found = _returns.get(uid)
    if not found:
        raise LinkError("This document did not come from another Form app with a place to return to.")
    kind, fmt = found["kind"], found["format"]
    if kind == "vector":
        data = await _export_svg(page=1, clear=True)
        fmt = "svg"
    elif kind == "picture":
        data = await _export_png(page=0, clear=True, **({"maxSide": min(found["pixels"], MAX_SIDE)} if found["pixels"] else {"scale": PRINT_SCALE}))
        fmt = "png"
    else:
        _, data, _ = await documents.export(fmt, None, {})
    return await _post(found["to"], kind, fmt, data or b"", found["title"], found["back"])


async def state() -> dict:
    return {"ready": ready(), "apps": await apps(), "parcels": await waiting(), "sendBack": await can_return() if ready() else None}
