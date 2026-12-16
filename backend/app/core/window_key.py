import base64
import hashlib
import hmac
import json
import logging
import os
import re
import secrets
import stat
import sys
import time
from collections.abc import Callable
from pathlib import Path

from fastapi import HTTPException, Request

HEADER = "x-formdesign-window-key"
STDOUT_ENV = "FORMDESIGN_WINDOW_KEY_STDOUT"
CLAIM_ENV = "FORMDESIGN_WINDOW_CLAIM_CODE"
CLAIM_PRINT_ENV = "FORMDESIGN_WINDOW_CLAIM_PRINT"
LINE = "formdesign-window-key: "
CLAIM_LINE = "formdesign window: open "
REFUSED = "Only the formdesign window can do this"
AGENT_REFUSED = ("FormDesign's MCP server needs its agent key. Connect through FormDesign's stdio bridge (./formdesign mcp), "
                 "or run ./formdesign agents install to set up Claude Code, Codex, Cursor, Antigravity and OpenCode.")
CLAIM_CLOSED = ("This engine hands its window key only to the window it opened. Open FormDesign (the app, or the address "
                "./formdesign printed in its terminal).")
TICKET_LIFE = 30.0
SIGN_PARAM = "fdsig"
SIGN_LIFE = 300
SIGN_SLACK = 60
SIGNED_READS = (
    re.compile(r"/api/core/page\.png"),
    re.compile(r"/api/core/font"),
    re.compile(r"/api/home/thumb"),
    re.compile(r"/api/motion/snapshot/[^/]+"),
    re.compile(r"/api/cloudfonts/preview/[^/]+"),
    re.compile(r"/api/claude/image/[^/]+"),
    re.compile(r"/api/documents/versions/[^/]+/thumb"),
    re.compile(r"/api/templates/[^/]+/thumb\.png"),
    re.compile(r"/api/intake/[^/]+/image/[^/]+"),
)
READS = ("GET", "HEAD")
OPEN = ("/api/window/key", "/api/health", "/api/version", "/api/agents/turn")
OPEN_PATTERNS = (re.compile(r"/api/review/public/[^/]+/comments(/[0-9]+/replies)?"),)
AGENT_PATHS = ("/mcp",)
AGENT_READS = ("/api/commands", "/api/actions", "/api/capabilities", "/api/templates")
GUARDED = "/api/"
SESSION_FILE = "window-session.json"


def _digest(value: str) -> bytes:
    return hashlib.sha256(value.encode("utf-8")).digest()


KEY = secrets.token_urlsafe(32)
SIGN_KEY = secrets.token_bytes(32)
_CLAIM_GIVEN = os.environ.pop(CLAIM_ENV, "").strip()
CLAIM_CODE = _CLAIM_GIVEN or secrets.token_urlsafe(18)
STATE = {"claimed": False, "secondClaim": False}
_DIGESTS: dict[str, bytes] = {"key": _digest(KEY)}
_SESSION: dict[str, Path | None] = {"path": None}
TICKETS: dict[str, float] = {}


def stdout_mode() -> bool:
    return os.environ.get(STDOUT_ENV) == "1"


def _same(given, digest: bytes) -> bool:
    return isinstance(given, str) and bool(given) and hmac.compare_digest(_digest(given), digest)


def valid(value) -> bool:
    return _same(value, _DIGESTS["key"])


def _save() -> None:
    target = _SESSION["path"]
    if target is None or not STATE["claimed"]:
        return
    record = {"key": _DIGESTS["key"].hex(), "mac": _record_mac(_DIGESTS["key"])}
    temp = target.with_name(f".{SESSION_FILE}.{secrets.token_hex(6)}")
    try:
        fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(record, handle)
        os.replace(temp, target)
    except OSError:
        temp.unlink(missing_ok=True)


def _record_mac(key_digest: bytes) -> str:
    return hmac.new(CLAIM_CODE.encode("utf-8"), b"formdesign-window-session\n" + key_digest, hashlib.sha256).hexdigest()


def _private_file(target: Path) -> bool:
    st = os.lstat(target)
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        return False
    if os.name == "nt":
        return True
    return st.st_uid == os.getuid() and stat.S_IMODE(st.st_mode) & 0o077 == 0


def restore(data: Path) -> bool:
    if not _CLAIM_GIVEN or stdout_mode():
        return False
    target = Path(data) / SESSION_FILE
    _SESSION["path"] = target
    try:
        if not _private_file(target):
            target.unlink(missing_ok=True)
            return False
        record = json.loads(target.read_text(encoding="utf-8"))
        key_digest = bytes.fromhex(record["key"])
        if len(key_digest) != 32 or not hmac.compare_digest(str(record["mac"]).encode("ascii"), _record_mac(key_digest).encode("ascii")):
            target.unlink(missing_ok=True)
            return False
        _DIGESTS["key"] = key_digest
    except (OSError, ValueError, KeyError, TypeError, AttributeError, UnicodeEncodeError):
        return False
    STATE["claimed"] = True
    return True


def require(request: Request) -> None:
    if not valid(request.headers.get(HEADER)):
        raise HTTPException(403, REFUSED)


def is_open(path: str) -> bool:
    return path in OPEN or any(p.fullmatch(path) for p in OPEN_PATTERNS)


def _under(path: str, prefixes) -> bool:
    return any(path == p or path.startswith(p + "/") for p in prefixes)


def is_agent_path(path: str) -> bool:
    return _under(path, AGENT_PATHS)


def claim_printable() -> bool:
    if stdout_mode():
        return False
    if os.environ.get(CLAIM_PRINT_ENV) == "1":
        return True
    try:
        return sys.stderr.isatty()
    except (AttributeError, ValueError):
        return False


def claim_line(base: str) -> str:
    return f"{CLAIM_LINE}{base}/#claim={CLAIM_CODE}"


def announce(base: str) -> bool:
    if not claim_printable():
        return False
    print(claim_line(base), file=sys.stderr, flush=True)
    return True


def code_matches(code) -> bool:
    return isinstance(code, str) and bool(code) and hmac.compare_digest(_digest(code), _digest(CLAIM_CODE))


def claim(code=None) -> str | None:
    if not code_matches(code):
        return None
    if STATE["claimed"]:
        STATE["secondClaim"] = True
        return None
    STATE["claimed"] = True
    _save()
    return KEY


def ticket() -> str:
    now = time.monotonic()
    for old in [t for t, at in TICKETS.items() if now - at > TICKET_LIFE]:
        TICKETS.pop(old, None)
    value = secrets.token_urlsafe(24)
    TICKETS[value] = now
    return value


def spend(value) -> bool:
    if not isinstance(value, str) or not value:
        return False
    at = TICKETS.pop(value, None)
    return at is not None and time.monotonic() - at <= TICKET_LIFE


def sign_grant() -> dict:
    return {"key": base64.urlsafe_b64encode(SIGN_KEY).decode("ascii").rstrip("="), "life": SIGN_LIFE, "param": SIGN_PARAM}


def canonical_query(query: str) -> str:
    from urllib.parse import parse_qsl

    pairs = sorted([k, v] for k, v in parse_qsl(query, keep_blank_values=True) if k != SIGN_PARAM)
    return json.dumps(pairs, ensure_ascii=False, separators=(",", ":"))


def signature(path: str, expires: int, query: str = "") -> str:
    message = f"{path}\n{int(expires)}\n{canonical_query(query)}".encode("utf-8", "surrogatepass")
    return hmac.new(SIGN_KEY, message, hashlib.sha256).hexdigest()[:32]


def signed(path: str, expires: int | None = None, query: str = "") -> str:
    expires = int(time.time()) + SIGN_LIFE if expires is None else int(expires)
    return f"{expires}.{signature(path, expires, query)}"


def signed_valid(path: str, value, query: str = "") -> bool:
    if not isinstance(value, str) or not value.isascii() or "." not in value or not any(rule.fullmatch(path) for rule in SIGNED_READS):
        return False
    raw, _, sig = value.partition(".")
    if not raw.isdigit() or len(raw) > 12:
        return False
    expires, now = int(raw), time.time()
    if expires < now or expires > now + SIGN_LIFE + SIGN_SLACK:
        return False
    return hmac.compare_digest(sig.encode("ascii"), signature(path, expires, query).encode("ascii"))


class HideSignatures(logging.Filter):
    PATTERN = re.compile(rf"([?&]{SIGN_PARAM}=)[^&\s]*")

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.args, tuple):
            record.args = tuple(self.PATTERN.sub(r"\1-", a) if isinstance(a, str) else a for a in record.args)
        return True


logging.getLogger("uvicorn.access").addFilter(HideSignatures())


def _headers(scope) -> dict[str, str]:
    return {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope.get("headers", [])}


def _query(scope, name: str) -> str | None:
    from urllib.parse import parse_qs

    values = parse_qs(scope.get("query_string", b"").decode("latin-1"), keep_blank_values=True).get(name)
    return values[-1] if values else None


def bearer(headers: dict[str, str]) -> str | None:
    scheme, _, value = headers.get("authorization", "").partition(" ")
    return value.strip() if scheme.lower() == "bearer" and value.strip() else None


def _clean(path: str) -> str:
    parts = [p for p in path.split("/") if p not in ("", ".")]
    if ".." in parts:
        return ""
    return "/" + "/".join(parts) if parts else "/"


class WindowKeyGuard:
    def __init__(self, app, tab_token: Callable[[dict[str, str]], bool] | None = None) -> None:
        self.app = app
        self.tab_token = tab_token

    def caller(self, scope, path: str) -> str | None:
        from app.core import agent_key

        headers = _headers(scope)
        method = scope.get("method")
        if valid(headers.get(HEADER)):
            return "window"
        if is_agent_path(path):
            if agent_key.valid(bearer(headers)):
                return "agent"
            if self.tab_token is not None and self.tab_token(headers):
                return "tab"
            return None
        if method in READS and signed_valid(path, _query(scope, SIGN_PARAM), scope.get("query_string", b"").decode("latin-1")):
            return "window"
        if method in READS and _under(path, AGENT_READS) and agent_key.valid(bearer(headers)):
            return "agent"
        return None

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        raw = str(scope.get("path", ""))
        path = _clean(raw)
        method = scope.get("method")
        guarded = path == "" or path.startswith(GUARDED) or is_agent_path(path) or raw.startswith(GUARDED) or is_agent_path(raw)
        if method == "OPTIONS" or not guarded or (path == raw and is_open(path)):
            await self.app(scope, receive, send)
            return
        if path == raw:
            who = self.caller(scope, path)
        else:
            who = "window" if valid(_headers(scope).get(HEADER)) else None
        if who is not None:
            await self.app({**scope, "formdesign_caller": who}, receive, send)
            return
        body = json.dumps({"detail": AGENT_REFUSED if is_agent_path(path) else REFUSED}).encode("utf-8")
        await send({"type": "http.response.start", "status": 403, "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())]})
        await send({"type": "http.response.body", "body": body})
