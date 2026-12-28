import asyncio
import base64
import io
import json
import logging
import os
import secrets
import time
import zipfile
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path

from app import __version__
from app.core import config
from app.core.files import write_atomic
from app.engine.core import CoreError, core

log = logging.getLogger("formdesign.documents")

LAYOUT_EXTS = {".fdes", ".fdoc", ".idml"}
INNER = "document.fdoc"
META = "formdesign.json"
META_MEMBERS = (META, "formdes.json")
RECOVERY_SECONDS = 30
EXPORTS = {
    "pdf": ("file.exportPdf", ".pdf", "application/pdf"),
    "idml": ("file.exportIdml", ".idml", "application/vnd.adobe.indesign-idml-package"),
    "epub": ("file.exportEpub", ".epub", "application/epub+zip"),
    "epub-fixed": ("file.exportFixedEpub", ".epub", "application/epub+zip"),
    "html": ("file.exportHtml", ".html", "text/html"),
    "txt": ("file.exportText", ".txt", "text/plain"),
    "rtf": ("file.exportText", ".rtf", "application/rtf"),
    "xml": ("file.exportXml", ".xml", "application/xml"),
    "svg": ("file.exportSvg", ".svg", "image/svg+xml"),
    "booklet": ("file.printBooklet", ".pdf", "application/pdf"),
}


@dataclass
class DocMeta:
    uid: int
    path: str | None = None
    template: dict | None = None
    brand: dict | None = None
    brief: str = ""
    pack_id: str | None = None
    slots: dict = field(default_factory=dict)
    motion: dict = field(default_factory=dict)
    workflow: dict = field(default_factory=dict)
    created: float = field(default_factory=time.time)
    modified: float = field(default_factory=time.time)


class Documents:
    def __init__(self) -> None:
        self.meta: dict[int, DocMeta] = {}
        self.recent_file = config.DATA_DIR / "recent.json"
        self._autosave: asyncio.Task | None = None

    def rebind(self, opened: list[dict]) -> None:
        """A restarted core numbers documents from 1 again, so what was known under an old number goes to the new one."""
        old = dict(self.meta)
        self.meta.clear()
        for d in opened:
            uid, was, path = d.get("uid"), d.get("from"), d.get("path")
            if uid is None:
                continue
            if path and Path(path).suffix.lower() not in (config.FDES_EXT, ".fdoc"):
                path = None
            self.meta[uid] = replace(old[was], uid=uid) if was in old else DocMeta(uid, path=path)

    async def active_uid(self) -> int | None:
        st = await core.state()
        i = st.get("active")
        if i is None:
            return None
        return st["docs"][i]["uid"]

    async def meta_for_active(self) -> DocMeta | None:
        uid = await self.active_uid()
        if uid is None:
            return None
        return self.meta.setdefault(uid, DocMeta(uid))

    async def overview(self) -> dict:
        st = await core.state()
        docs = []
        for d in st.get("docs", []):
            m = self.meta.get(d["uid"])
            title = Path(m.path).name if m and m.path else d.get("title")
            docs.append({**d, "title": title, "path": (m.path if m and m.path else d.get("path")),
                         "template": m.template.get("id") if m and m.template else None,
                         "brand": m.brand.get("name") if m and m.brand else None})
        return {"active": st.get("active"), "docs": docs, "rev": st.get("rev")}

    async def new(self, params: dict, *, source: str = "engine") -> dict:
        await core.call("exec", {"command": "file.new", "params": params}, source=source)
        uid = await self.active_uid()
        if uid is not None:
            self.meta[uid] = DocMeta(uid)
        return await self.overview()

    async def new_meta(self) -> None:
        uid = await self.active_uid()
        if uid is not None:
            self.meta[uid] = DocMeta(uid)

    async def adopt(self, *, template: dict | None = None, brand: dict | None = None, brief: str = "", pack_id: str | None = None,
                    slots: dict | None = None) -> DocMeta | None:
        uid = await self.active_uid()
        if uid is None:
            return None
        m = DocMeta(uid, template=template, brand=brand, brief=brief, pack_id=pack_id, slots=slots or {})
        self.meta[uid] = m
        return m

    async def open_path(self, path: str, *, source: str = "engine") -> dict:
        p = Path(path).expanduser()
        if not p.is_file():
            raise CoreError(f"no file at {p}")
        real = p.resolve()
        st = await core.state()
        for i, d in enumerate(st.get("docs", [])):
            m = self.meta.get(d.get("uid"))
            if m and m.path and Path(m.path).expanduser().resolve() == real:
                await core.call("docs.activate", {"index": i}, source=source)
                return await self.overview()
        from app.services import agent_paths
        return await self.open_bytes(p.name, agent_paths.read_bytes(p), path=str(p), source=source)

    async def open_bytes(self, name: str, data: bytes, *, path: str | None = None, source: str = "engine") -> dict:
        ext = Path(name).suffix.lower()
        meta_json: dict = {}
        if ext == ".fdes" or (data[:2] == b"PK" and _is_fdes(data)):
            try:
                with zipfile.ZipFile(io.BytesIO(data)) as z:
                    if INNER not in z.namelist():
                        raise CoreError(f"{name} was saved by a FormDesign older than 0.17.0, whose layout engine is gone; open its IDML export instead")
                    inner = z.read(INNER)
                    member = _meta_member(z.namelist())
                    if member:
                        meta_json = json.loads(z.read(member))
                    pack = json.loads(z.read("content/pack.json")) if "content/pack.json" in z.namelist() else None
            except (zipfile.BadZipFile, ValueError) as exc:
                raise CoreError(f"{name} is not a readable FormDesign file") from exc
            if not isinstance(meta_json, dict):
                raise CoreError(f"{name} is not a readable FormDesign file")
            await core.call("exec", {"command": "file.openBytes", "params": {"name": Path(name).stem + ".fdoc", "base64": base64.b64encode(inner).decode()}}, source=source)
            _keep_pack(pack, meta_json.get("pack"))
        elif ext == ".idml":
            await core.call("exec", {"command": "file.openIdml", "params": {"base64": base64.b64encode(data).decode(), "name": name}}, source=source)
        elif ext == ".fdoc" or data[:2] == b"PK":
            await core.call("exec", {"command": "file.openBytes", "params": {"name": name, "base64": base64.b64encode(data).decode()}}, source=source)
        elif ext in (".pdf", ".pub", ".qxd", ".qxp", ".pmd", ".p65", ".pm6", ".pm5", ".pm4", ".pm3", ".pt5", ".pt6", ".dxf", ".dwg", ".indd", ".indt", ".indb", ".inx"):
            from app.services import layoutimport
            src = path
            if not src:
                folder = layoutimport.new_work("open")
                src = str(folder / Path(name).name)
                Path(src).write_bytes(data)
            return (await layoutimport.open_layout(src))["overview"]
        else:
            raise CoreError(f"{name} is not a layout document (.fdes, .fdoc, .idml, .pdf, .pub, .qxd, .qxp, .pmd or .p65); place it or make a layout from it instead")
        uid = await self.active_uid()
        if uid is not None:
            m = DocMeta(uid, path=path if ext == ".fdes" else None)
            for k in ("template", "brand", "brief", "slots", "created", "motion", "workflow"):
                if k in meta_json:
                    setattr(m, k, meta_json[k])
            m.pack_id = meta_json.get("pack")
            self.meta[uid] = m
            if path:
                self.remember(path)
        return await self.overview()

    async def index_of(self, uid: int) -> int:
        st = await core.state()
        for i, d in enumerate(st.get("docs", [])):
            if d.get("uid") == uid:
                return i
        raise CoreError("that document is no longer open")

    async def _core_write(self, m: DocMeta, command: str, path: str, source: str) -> None:
        """A write the core does from its active document, held so no other document can become active in between."""
        params = {"path": path}
        if core.guard is not None:
            await core.guard("exec", {"command": command, "params": params}, source)
        async with core.exclusive() as held:
            st = (await held.call("state")).result
            i = st.get("active")
            if i is None or st["docs"][i]["uid"] != m.uid or self.meta.get(m.uid) is not m:
                raise CoreError("another document became active while saving; save again")
            await held.call("exec", {"command": command, "params": params})

    async def serialize_fdes(self, pack: dict | None = None, uid: int | None = None) -> bytes:
        """The document as a .fdes: the active one, or the open document `uid`, without switching to it. The core
        remembers what it serialized, so docs.saved with the uid marks exactly that state saved."""
        want = uid
        r = await core.call("serialize", {} if want is None else {"index": await self.index_of(want)})
        uid = r.result.get("uid")
        if want is not None and uid != want:
            raise CoreError("the open documents changed while saving; save again")
        m =self.meta.setdefault(uid, DocMeta(uid)) if uid is not None else await self.meta_for_active()
        if m is None:
            raise CoreError("no document open")
        m.modified = time.time()
        meta = {"format": "formdesign", "version": 1, "app": __version__, "title": r.result.get("title"),
                "template": m.template, "brand": m.brand, "brief": m.brief, "pack": m.pack_id, "slots": m.slots,
                "created": m.created, "modified": m.modified, "motion": m.motion, "workflow": m.workflow}
        thumb = None
        if await self.active_uid() == uid:
            try:
                thumb = (await core.call("page.png", {"page": 0, "maxSide": 512})).bin
            except CoreError:
                pass
            if await self.active_uid() != uid:
                thumb = None
        if thumb is None and m.path:
            thumb = _old_thumb(Path(m.path))
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr(zipfile.ZipInfo("mimetype"), config.FDES_MIME, compress_type=zipfile.ZIP_STORED)
            z.writestr(META, json.dumps(meta, indent=2), compress_type=zipfile.ZIP_DEFLATED)
            z.writestr(INNER, r.bin or b"", compress_type=zipfile.ZIP_STORED)
            if pack is not None:
                z.writestr("content/pack.json", json.dumps(pack), compress_type=zipfile.ZIP_DEFLATED)
            if thumb:
                z.writestr("thumbs/page-1.png", thumb, compress_type=zipfile.ZIP_STORED)
        return buf.getvalue()

    async def save_target(self, path: str | None = None) -> Path | None:
        m = await self.meta_for_active()
        if m is None:
            return None
        target = path or m.path
        if not target:
            st = await core.state()
            title = st["docs"][st["active"]]["title"] if st.get("active") is not None else "Untitled"
            target = str(config.PROJECTS_DIR / f"{Path(title).stem}{config.FDES_EXT}")
        p = Path(target).expanduser()
        return p if p.suffix.lower() in (".fdoc", ".idml", config.FDES_EXT) else p.with_suffix(config.FDES_EXT)

    async def save(self, path: str | None = None, *, source: str = "engine", comment: str = "", overwrite: bool = True) -> dict:
        m = await self.meta_for_active()
        p = await self.save_target(path)
        if m is None or p is None:
            raise CoreError("no document open")
        if not overwrite and p.exists() and not (m.path and Path(m.path).expanduser().resolve() == p.resolve()):
            raise FileExists(f"{p.name} already exists in {p.parent}")
        ext = p.suffix.lower()
        try:
            p.parent.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise CoreError(f"cannot save to {p}: the folder {p.parent} cannot be made ({exc.strerror or exc})") from exc
        if ext in (".fdoc", ".idml"):
            await self._core_write(m, "file.saveAs" if ext == ".fdoc" else "file.exportIdml", str(p), source)
            if ext == ".fdoc":
                m.path = str(p)
        else:
            from app.intake.store import packs
            pack = packs.get(m.pack_id) if m.pack_id else None
            data = await self.serialize_fdes(pack, uid=m.uid)
            if self.meta.get(m.uid) is not m:
                raise CoreError("the layout core restarted while saving; save again")
            try:
                write_atomic(p, data)
            except OSError as exc:
                raise CoreError(f"cannot save to {p}: {exc.strerror or exc}") from exc
            m.path = str(p)
            await core.call("docs.saved", {"path": str(p), "uid": m.uid}, source=source)
            try:
                from app.services import versions
                versions.keep(str(p), data, comment, "save")
            except OSError as exc:
                log.warning("version not kept: %s", exc)
        self.remember(str(p))
        return {"path": str(p), "bytes": p.stat().st_size}

    async def export(self, fmt: str, path: str | None = None, options: dict | None = None, *, source: str = "engine") -> tuple[dict, bytes | None, str]:
        options = dict(options or {})
        if fmt in ("png", "jpg", "jpeg"):
            page = _page_index(options.get("page", 1))
            params = {"page": page, "scale": float(options.get("scale", 2.0)), "bleed": bool(options.get("bleed", False)), "format": "jpeg" if fmt != "png" else "png"}
            r = await core.call("page.png", params, source=source)
            mime = r.result.get("mime", "image/png")
            if path:
                Path(path).expanduser().write_bytes(r.bin or b"")
                return {"path": path, "bytes": len(r.bin or b"")}, None, mime
            return r.result, r.bin, mime
        if fmt == "fdes":
            data = await self.serialize_fdes()
            if path:
                Path(path).expanduser().write_bytes(data)
                return {"path": path, "bytes": len(data)}, None, config.FDES_MIME
            return {"bytes": len(data)}, data, config.FDES_MIME
        if fmt in ("web", "website", "site"):
            from app.services import website
            return await website.export(path, options)
        if fmt not in EXPORTS:
            raise CoreError(f"unknown export format {fmt}: one of {', '.join(sorted([*EXPORTS, 'png', 'jpg', 'fdes', 'web']))}")
        command, ext, mime = EXPORTS[fmt]
        if fmt in ("html", "epub", "epub-fixed"):
            # The core's HTML and EPUB leave media and animation out; services/mediaexport.py adds them when the document has any.
            from app.services import mediaexport
            native = await core.exec(command, {k: v for k, v in options.items() if k != "path"}, source=source)
            woven = await mediaexport.post(fmt, native if isinstance(native, dict) else {}, str(Path(path).expanduser()) if path else None, options)
            if woven is not None:
                return woven
        if fmt in ("txt", "rtf"):
            options.setdefault("format", fmt)
        part = None
        if path:
            options["path"] = str(Path(path).expanduser())
            if fmt == "pdf":
                final = Path(options["path"]).resolve()
                part = final.with_name(f".{final.stem}.{secrets.token_hex(4)}.part.pdf")
                options["path"] = str(part)
        try:
            result = await core.exec(command, options, source=source)
            if fmt == "pdf" and isinstance(result, dict):
                # Transitions, form fields, media and the PDF/X identity are pypdf work on the finished file (services/pdfpost.py).
                from app.services import pdfpost
                result = await pdfpost.apply(result, options, options.get("path"), source)
            if part is not None and part.is_file():
                os.replace(part, final)
                if isinstance(result, dict) and result.get("path") == str(part):
                    result = {**result, "path": str(Path(path).expanduser())}
        except Exception as exc:
            if part is None:
                raise
            raise CoreError(f"nothing was written to {final.name}: {exc}") from exc
        finally:
            if part is not None:
                part.unlink(missing_ok=True)
        if path:
            return result, None, mime
        data = base64.b64decode(result.get("base64", "")) if isinstance(result, dict) and result.get("base64") else None
        if data is None and isinstance(result, dict) and isinstance(result.get("text"), str):
            data = result["text"].encode()
        return {k: v for k, v in (result or {}).items() if k != "base64"}, data, mime

    def remember(self, path: str) -> None:
        items = self.recent()
        items = [i for i in items if i.get("path") != path]
        p = Path(path)
        items.insert(0, {"name": p.name, "path": path, "modified": int(time.time() * 1000)})
        try:
            self.recent_file.parent.mkdir(parents=True, exist_ok=True)
            write_atomic(self.recent_file, json.dumps(items[:20], indent=1).encode())
        except OSError as exc:
            log.warning("recent list not written: %s", exc)

    def recent(self) -> list[dict]:
        try:
            return [i for i in json.loads(self.recent_file.read_text()) if isinstance(i, dict)]
        except (OSError, ValueError):
            return []

    def start_autosave(self) -> None:
        if self._autosave is None:
            self._autosave = asyncio.create_task(self._autosave_loop())

    async def _autosave_loop(self) -> None:
        """Every 30 seconds the unsaved state of every document goes to the recovery folder (a crash loses at most that),
        and every few minutes (Preferences, General, Autosave) documents that have a .fdes file are saved to it."""
        from app.services import autosave
        recovery = recovery_dir()
        set_aside_recovery()
        last_file_save = time.monotonic()
        while True:
            await asyncio.sleep(RECOVERY_SECONDS)
            try:
                recovery.mkdir(parents=True, exist_ok=True)
                await core.call("exec", {"command": "file.recovery.save", "params": {"dir": str(recovery)}}, source="autosave")
            except CoreError as exc:
                log.warning("recovery save failed: %s", exc)
            every = autosave.minutes() * 60
            if every and time.monotonic() - last_file_save >= every:
                last_file_save = time.monotonic()
                try:
                    saved = await self.autosave_files()
                except CoreError as exc:
                    log.warning("autosave failed: %s", exc)
                    saved = []
                if saved:
                    _tell_window({"type": "saved", "paths": saved, "auto": True})

    async def autosave_files(self) -> list[str]:
        """Writes every open document that has a .fdes file and unsaved changes to that file, keeping each copy in its
        version history. A file that cannot be written is logged and left for the next round."""
        from app.intake.store import packs
        from app.services import versions
        st = await core.state()
        saved: list[str] = []
        for d in st.get("docs", []):
            m = self.meta.get(d.get("uid"))
            if not d.get("dirty") or m is None or not m.path or Path(m.path).suffix.lower() != config.FDES_EXT:
                continue
            p = Path(m.path)
            if not p.parent.is_dir():
                log.warning("autosave skipped %s: its folder is not there (a drive that is not connected?)", p)
                continue
            try:
                data = await self.serialize_fdes(packs.get(m.pack_id) if m.pack_id else None, uid=m.uid)
            except CoreError as exc:
                log.warning("autosave of %s skipped: %s", p, exc)
                continue
            if self.meta.get(m.uid) is not m:
                continue
            try:
                write_atomic(p, data)
            except OSError as exc:
                log.warning("autosave of %s failed: %s", p, exc.strerror or exc)
                continue
            await core.call("docs.saved", {"uid": m.uid}, source="autosave")
            try:
                versions.keep(str(p), data, "", "auto")
            except OSError as exc:
                log.warning("version not kept: %s", exc)
            saved.append(str(p))
        return saved


def _page_index(value: object) -> int:
    try:
        n = int(value)
    except (TypeError, ValueError):
        raise CoreError(f"`page` is a page number counting from 1, not {value!r}") from None
    if n < 1:
        raise CoreError("`page` is 1-based: the first page is 1")
    return n - 1


def _keep_pack(pack: object, pack_id: object) -> None:
    """The content a .fdes carries goes back into the intake store, so the next save still holds it."""
    from app.intake.store import packs
    if not isinstance(pack, dict) or not isinstance(pack_id, str) or pack.get("id") != pack_id or packs.get(pack_id):
        return
    try:
        packs.put(pack)
    except OSError as exc:
        log.warning("content pack not kept: %s", exc)


class FileExists(CoreError):
    pass


def _meta_member(names: list[str]) -> str | None:
    return next((n for n in META_MEMBERS if n in names), None)


def recovery_dir() -> Path:
    return config.CACHE_DIR / "recovery"


def _left_dir() -> Path:
    return config.CACHE_DIR / "recovery-left"


def _entries(d: Path) -> list[Path]:
    try:
        return sorted(p for p in d.iterdir() if p.suffix == ".fdoc" and p.stem.isdigit() and p.with_suffix(".json").is_file())
    except OSError:
        return []


_set_aside = False


def set_aside_recovery() -> None:
    """The recovery copies left by the last session (a crash, a forced quit) are moved out of the live recovery folder
    once, as the engine starts, so this session's copies (numbered from 1 again) can neither overwrite nor clear them
    before they are recovered."""
    global _set_aside
    if _set_aside:
        return
    _set_aside = True
    found = _entries(recovery_dir())
    if not found:
        return
    dest = _left_dir() / time.strftime("%Y%m%d-%H%M%S")
    try:
        dest.mkdir(parents=True, exist_ok=True)
        for p in found:
            p.replace(dest / p.name)
            p.with_suffix(".json").replace(dest / f"{p.stem}.json")
    except OSError as exc:
        log.warning("recovery copies not set aside: %s", exc)


def left_recovery() -> list[dict]:
    set_aside_recovery()
    out = []
    if _left_dir().is_dir():
        for d in sorted(_left_dir().iterdir()):
            for p in _entries(d) if d.is_dir() else []:
                try:
                    title = json.loads(p.with_suffix(".json").read_text()).get("title") or "Untitled"
                except (OSError, ValueError, AttributeError):
                    title = "Untitled"
                out.append({"title": title, "dir": str(d)})
    return out


async def open_left_recovery() -> int:
    import shutil
    opened = 0
    for d in sorted({e["dir"] for e in left_recovery()}):
        r = await core.call("exec", {"command": "file.recovery.open", "params": {"dir": d}}, source="window")
        opened += int((r.result or {}).get("opened", 0)) if isinstance(r.result, dict) else 0
        if not _entries(Path(d)):
            shutil.rmtree(d, ignore_errors=True)
    return opened


def discard_left_recovery() -> None:
    import shutil
    shutil.rmtree(_left_dir(), ignore_errors=True)


def clear_recovery() -> None:
    """After the person has answered for every unsaved document on quit, this session's copies are not needed."""
    for p in _entries(recovery_dir()):
        p.unlink(missing_ok=True)
        p.with_suffix(".json").unlink(missing_ok=True)


def _old_thumb(p: Path) -> bytes | None:
    """The page 1 picture already in a .fdes, kept when a document is autosaved in the background."""
    try:
        with zipfile.ZipFile(p) as z:
            return z.read("thumbs/page-1.png")
    except (OSError, KeyError, zipfile.BadZipFile):
        return None


def _tell_window(event: dict) -> None:
    for q in list(core.listeners):
        try:
            q.put_nowait(event)
        except asyncio.QueueFull:
            pass


def _is_fdes(data: bytes) -> bool:
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            return _meta_member(z.namelist()) is not None
    except zipfile.BadZipFile:
        return False


documents = Documents()
core.on_restart = documents.rebind


def meta_dict(m: DocMeta) -> dict:
    return asdict(m)
