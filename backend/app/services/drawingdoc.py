import base64
import binascii
import io
import json
import re
import zipfile

FORMAT = "com.nodemode.formpath"
MAX_UNPACKED = 400_000_000
IMAGE = re.compile(r"data:(image/[a-z0-9.+-]+);base64,([A-Za-z0-9+/=\s]*)", re.IGNORECASE)
MIME = re.compile(r"image/[a-z0-9.+-]+")
ENDINGS = {"image/jpeg": "jpg", "image/svg+xml": "svg"}


class DrawingError(ValueError):
    pass


def _renamed(value, names: dict[str, str]):
    if isinstance(value, str):
        return names.get(value, value)
    if isinstance(value, list):
        return [_renamed(v, names) for v in value]
    if isinstance(value, dict):
        return {names.get(k, k): _renamed(v, names) for k, v in value.items()}
    return value


def pack(doc: dict) -> bytes:
    """The drawing editor's document as an .fpth, its pictures as files."""
    names, files = {}, []
    for key in doc.get("images") or {}:
        found = IMAGE.fullmatch(key)
        if not found:
            continue
        mime = found[1].lower()
        name = f"img-{len(files) + 1}.{ENDINGS.get(mime, mime.split('/')[1])}"
        try:
            files.append((name, base64.b64decode(found[2])))
        except binascii.Error:
            continue
        names[key] = name
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps({"format": FORMAT, "version": 1, "app": "formdesign", "document": _renamed(doc, names)}, ensure_ascii=False))
        for name, data in files:
            z.writestr(f"images/{name}", data)
    return out.getvalue()


def unpack(data: bytes) -> dict:
    """The document in an .fpth with its pictures inside it, as the drawing editor keeps one."""
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            if sum(i.file_size for i in z.infolist()) > MAX_UNPACKED:
                raise DrawingError("The drawing is too large to take in.")
            manifest = json.loads(z.read("manifest.json"))
            doc = manifest.get("document") if isinstance(manifest, dict) and manifest.get("format") == FORMAT and manifest.get("version") == 1 else None
            if not isinstance(doc, dict):
                raise DrawingError("The drawing was made by a newer version. Update FormDesign, then choose Replace again.")
            held, names = set(z.namelist()), {}
            for key, info in (doc.get("images") or {}).items():
                mime = str((info or {}).get("mime") or "")
                if f"images/{key}" in held and MIME.fullmatch(mime):
                    names[key] = f"data:{mime};base64,{base64.b64encode(z.read(f'images/{key}')).decode()}"
    except (zipfile.BadZipFile, KeyError, ValueError, AttributeError, OSError, RuntimeError) as exc:
        if isinstance(exc, DrawingError):
            raise
        raise DrawingError("The drawing that came back cannot be read.") from exc
    return _renamed(doc, names) if names else doc


def size(doc: dict) -> tuple[float, float] | None:
    """The first artboard's width and height in points."""
    boards = doc.get("artboards")
    one = boards[0] if isinstance(boards, list) and boards and isinstance(boards[0], dict) else {}
    rect = one.get("rect")
    w, h = (rect[2], rect[3]) if isinstance(rect, list) and len(rect) == 4 else (one.get("w"), one.get("h"))
    return (float(w), float(h)) if all(isinstance(v, (int, float)) and v > 0 for v in (w, h)) else None
