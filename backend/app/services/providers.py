"""The language model providers FormDesign's AI features call: the family's presets, the person's own OpenAI-compatible
entries, where each key is kept, the model lists and which endpoint a model answers on.

The setting is stored in ai.json under `providers` (active id and the list) beside `assistant` ({"enabled": ...}). Keys
never go in that file: they go to the system keychain, and where there is none (Android, some Linux desktops) to
provider-keys.sealed in the data folder, mode 0600, sealed with AES-GCM. Its 256-bit key lives in another folder: the
user config folder on a desktop, and on Android wrapped by an Android Keystore key. A store that cannot be opened is
reported, never read as empty, and nothing replaces a key that is missing."""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.core import config

KEYCHAIN_SERVICE = "FormDesign model providers"
PLAIN_ID = re.compile(r"^[A-Za-z0-9-]{1,48}$")
OPENCODE_LEGACY = "https://opencode.ai/zen/v1"
OPENCODE_MODELS = "https://opencode.ai/inference/v1/models"
OPENCODE_MESSAGES = "https://opencode.ai/inference/anthropic/v1/messages"
SECRETS_FILE = "provider-keys.sealed"
KEY_FILE = "provider-keys.key"
WRAPPED_FILE = "provider-keys.wrapped"
INDEX_FILE = "keys.json"
SEAL_TAG = b"fdg1"
NONCE = 12


@dataclass(frozen=True)
class Preset:
    id: str
    name: str
    base_url: str
    local: bool


PRESETS = (
    Preset("opencode-zen", "OpenCode", "https://opencode.ai/inference/openai/v1", False),
    Preset("opencode-go", "OpenCode Go", "https://opencode.ai/zen/go/v1", False),
    Preset("anthropic", "Anthropic", "https://api.anthropic.com/v1", False),
    Preset("openai", "OpenAI", "https://api.openai.com/v1", False),
    Preset("xai", "xAI", "https://api.x.ai/v1", False),
    Preset("google", "Google", "https://generativelanguage.googleapis.com/v1beta/openai", False),
    Preset("openrouter", "OpenRouter", "https://openrouter.ai/api/v1", False),
    Preset("ollama", "Ollama", "http://127.0.0.1:11434/v1", True),
    Preset("lmstudio", "LM Studio", "http://127.0.0.1:1234/v1", True),
)


class ProviderError(RuntimeError):
    pass


_known: dict[tuple[str, str], str] = {}
_asked: set[tuple[str, str]] = set()


def on_android() -> bool:
    return os.environ.get("FORMDESIGN_PLATFORM") == "android" or hasattr(sys, "getandroidapilevel")


def preset(pid: str) -> Preset | None:
    return next((p for p in PRESETS if p.id == pid), None)


def key_ref(pid: str) -> str:
    return f"provider:{pid}"


def _entry(p: Preset) -> dict:
    return {"id": p.id, "kind": "preset", "name": p.name, "base_url": p.base_url, "model": "", "key_ref": key_ref(p.id)}


def defaults() -> dict:
    return {"active": PRESETS[0].id, "list": [_entry(p) for p in PRESETS]}


def is_local(p: dict) -> bool:
    known = preset(str(p.get("id")))
    return p.get("kind") == "custom" or bool(known and known.local)


def editable(p: dict) -> bool:
    return is_local(p) or (p.get("id") == "opencode-zen" and p.get("base_url") == OPENCODE_LEGACY)


def _allowed(base: str, local: bool) -> bool:
    return base.startswith("https://") or (local and base.startswith("http://"))


def _loopback(base: str) -> bool:
    return bool(re.match(r"^http://(127\.0\.0\.1|localhost|\[::1\])(:|/|$)", base))


def normalised(raw: object) -> dict:
    """The stored setting with every preset present once, unknown ids dropped and preset addresses restored (a local
    preset keeps the address the person gave; OpenCode keeps the older /zen/v1 address if that is what was stored)."""
    data = raw if isinstance(raw, dict) else {}
    seen: list[str] = []
    out: list[dict] = []
    for p in data.get("list") or []:
        if not isinstance(p, dict):
            continue
        pid = str(p.get("id") or "")
        known = preset(pid)
        if not PLAIN_ID.match(pid) or pid in seen or (p.get("kind") != "custom" and not known):
            continue
        seen.append(pid)
        row = {"id": pid, "kind": "custom", "name": str(p.get("name") or "").strip()[:80], "base_url": str(p.get("base_url") or "").strip().rstrip("/"),
               "model": str(p.get("model") or "").strip()[:200], "key_ref": key_ref(pid)}
        if known:
            row["kind"], row["name"] = "preset", known.name
            legacy = pid == "opencode-zen" and row["base_url"] == OPENCODE_LEGACY
            if (not known.local and not legacy) or not row["base_url"]:
                row["base_url"] = known.base_url
        out.append(row)
    out.extend(_entry(p) for p in PRESETS if p.id not in seen)
    active = str(data.get("active") or "")
    return {"active": active if any(p["id"] == active for p in out) else PRESETS[0].id, "list": out}


def check(data: dict) -> None:
    for p in data["list"]:
        if p["base_url"] and not _allowed(p["base_url"], is_local(p)):
            raise ProviderError(f"{p['name']}'s address must start with https:// (or http:// for a provider on your own network)")
        if p["kind"] == "custom" and not p["name"]:
            raise ProviderError("a custom provider needs a name")


def find(data: dict, pid: str | None = None) -> dict | None:
    want = pid or data.get("active")
    return next((p for p in data["list"] if p["id"] == want), None)


def new_custom_id(data: dict) -> str:
    n = 1
    while any(p["id"] == f"custom-{n}" for p in data["list"]):
        n += 1
    return f"custom-{n}"


def _private_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + f".part-{os.getpid()}")
    with os.fdopen(os.open(part, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "wb") as f:
        f.write(data)
    os.chmod(part, 0o600)
    os.replace(part, path)


def _secrets_path() -> Path:
    return config.DATA_DIR / SECRETS_FILE


def _key_dir() -> Path:
    raw = os.environ.get("FORMDESIGN_KEY_DIR", "").strip()
    if raw:
        return Path(raw).expanduser()
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "FormDesign"
    if os.name == "nt":
        return Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming") / "FormDesign"
    return Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "formdesign"


def _broken(why: str) -> ProviderError:
    return ProviderError(f"FormDesign could not open the saved provider keys in {_secrets_path()}: {why}. Nothing was changed; "
                         "to start over, move that file aside and enter the keys again")


def _android_vault():
    try:
        from java import jclass

        return jclass("ai.nodemode.formdesign.Secrets")
    except Exception as exc:
        raise ProviderError(f"FormDesign could not reach the Android Keystore ({exc}), so provider keys cannot be opened or saved") from None


_held: dict[str, bytes] = {}


def _data_key(create: bool) -> bytes | None:
    """The AES-GCM key of the sealed file. It is made only when asked to and none exists; one that exists but cannot be
    read or unwrapped raises, and is never replaced."""
    folder = _key_dir()
    if folder.resolve() == _secrets_path().parent.resolve():
        raise ProviderError(f"the provider key folder {folder} must not be the folder that holds the sealed keys")
    path = folder / (WRAPPED_FILE if on_android() else KEY_FILE)
    if str(path) in _held:
        return _held[str(path)]
    if path.is_file():
        try:
            raw = path.read_bytes()
        except OSError as exc:
            raise _broken(f"its key in {path} could not be read ({exc.strerror})") from None
        if on_android():
            try:
                raw = bytes(_android_vault().unwrap(raw))
            except ProviderError:
                raise
            except Exception as exc:
                raise _broken(f"the Android Keystore could not unwrap its key ({exc})") from None
        if len(raw) != 32:
            raise _broken(f"its key in {path} is damaged")
    elif not create:
        return None
    else:
        raw = AESGCM.generate_key(bit_length=256)
        _private_write(path, bytes(_android_vault().wrap(raw)) if on_android() else raw)
    _held[str(path)] = raw
    return raw


def open_store() -> None:
    """Opens the sealed file now, so a key that cannot be unwrapped stops the engine's start with a plain message."""
    _sealed()


def _sealed() -> dict[str, str]:
    path = _secrets_path()
    try:
        blob = path.read_bytes()
    except FileNotFoundError:
        return {}
    except OSError as exc:
        raise _broken(exc.strerror or "it could not be read") from None
    key = _data_key(create=False)
    if key is None:
        raise _broken(f"its key is missing from {_key_dir()}")
    if not blob.startswith(SEAL_TAG) or len(blob) < len(SEAL_TAG) + NONCE + 16:
        raise _broken("it is not a FormDesign key file")
    nonce, body = blob[len(SEAL_TAG):len(SEAL_TAG) + NONCE], blob[len(SEAL_TAG) + NONCE:]
    try:
        data = json.loads(AESGCM(key).decrypt(nonce, body, SEAL_TAG))
    except InvalidTag:
        raise _broken("it does not decrypt with its key") from None
    except ValueError:
        raise _broken("its contents are damaged") from None
    if not isinstance(data, dict):
        raise _broken("its contents are damaged")
    return {k: v for k, v in data.items() if isinstance(k, str) and isinstance(v, str)}


def _seal_keys(keys: dict[str, str]) -> None:
    key = _data_key(create=not _secrets_path().exists())
    if key is None:
        raise _broken(f"its key is missing from {_key_dir()}")
    nonce = os.urandom(NONCE)
    _private_write(_secrets_path(), SEAL_TAG + nonce + AESGCM(key).encrypt(nonce, json.dumps(keys).encode(), SEAL_TAG))


def _keyring():
    if on_android():
        return None
    try:
        import keyring
        from keyring.backends import fail

        return None if isinstance(keyring.get_keyring(), fail.Keyring) else keyring
    except Exception:
        return None


def key_set(pid: str, key: str) -> str:
    if not PLAIN_ID.match(pid):
        raise ProviderError(f"{pid!r} is not a provider id")
    key = key.strip()
    if not key or any(c.isspace() for c in key) or len(key) > 4096:
        raise ProviderError("that does not look like a key")
    ring = _keyring()
    if ring is not None:
        try:
            ring.set_password(KEYCHAIN_SERVICE, key_ref(pid), key)
            if ring.get_password(KEYCHAIN_SERVICE, key_ref(pid)) == key:
                sealed = _sealed()
                if sealed.pop(pid, None) is not None:
                    _seal_keys(sealed)
                _note(pid, key, "keychain")
                return "keychain"
        except Exception:
            pass
    _seal_keys({**_sealed(), pid: key})
    _note(pid, key, "file")
    return "file"


def _index() -> dict:
    try:
        found = json.loads((config.DATA_DIR / INDEX_FILE).read_text(encoding="utf-8"))
        return found if isinstance(found, dict) else {}
    except (OSError, ValueError):
        return {}


def _note(pid: str, key: str | None, where: str | None) -> None:
    slot = (str(config.DATA_DIR), pid)
    _asked.add(slot)
    _known.pop(slot, None)
    if key:
        _known[slot] = key
    entry = {"present": bool(key), "last4": key[-4:] if key and len(key) >= 8 else None, "kept": where}
    known = _index()
    if known.get(pid) != entry:
        _private_write(config.DATA_DIR / INDEX_FILE, json.dumps({**known, pid: entry}).encode())


def key_clear(pid: str) -> None:
    _note(pid, None, None)
    sealed = _sealed()
    if pid in sealed:
        sealed.pop(pid)
        _seal_keys(sealed)
    ring = _keyring()
    if ring is not None:
        try:
            ring.delete_password(KEYCHAIN_SERVICE, key_ref(pid))
        except Exception:
            return


def kept(pid: str) -> tuple[str | None, str | None]:
    ring = _keyring()
    if ring is not None:
        try:
            key = ring.get_password(KEYCHAIN_SERVICE, key_ref(pid))
        except Exception as exc:
            raise ProviderError(f"the system keychain did not give back the key for {pid} ({exc})") from None
        if key:
            return key, "keychain"
    key = _sealed().get(pid)
    return (key, "file") if key else (None, None)


def key(pid: str) -> str | None:
    value = _known.get((str(config.DATA_DIR), pid))
    if value:
        return value
    found, where = kept(pid)
    _note(pid, found, where)
    return found


def key_view(pid: str) -> dict:
    known = _index().get(pid)
    if not isinstance(known, dict) or (known.get("present") is not True and (str(config.DATA_DIR), pid) not in _asked):
        _note(pid, *kept(pid))
        known = _index().get(pid) or {}
    return {"present": known.get("present") is True, "last4": known.get("last4"), "kept": known.get("kept")}


def headers(p: dict, path: str = "") -> dict:
    """The request headers for a provider: its key as x-api-key for Anthropic, as a bearer token otherwise; the key goes
    only to an https address or to this computer."""
    base = p.get("base_url") or ""
    secret = key(p["id"])
    if secret and not base.startswith("https://") and not _loopback(base):
        raise ProviderError(f"FormDesign sends {p['name']}'s key only over https or to this computer; change the address to https://")
    out = {"content-type": "application/json", "accept": "application/json"}
    if p["id"] == "anthropic" or path.endswith("/messages"):
        out["anthropic-version"] = "2023-06-01"
    if secret:
        if p["id"] == "anthropic" or path.endswith("/messages"):
            out["x-api-key"] = secret
        if p["id"] != "anthropic":
            out["authorization"] = f"Bearer {secret}"
    return out


def address(p: dict, path: str) -> str:
    base = p.get("base_url") or ""
    if not base or not _allowed(base, is_local(p)):
        raise ProviderError(f"{p['name']} has no usable address; set it in Preferences, AI")
    if p["id"] == "opencode-zen" and base != OPENCODE_LEGACY:
        if path == "/models":
            return OPENCODE_MODELS
        if path == "/messages":
            return OPENCODE_MESSAGES
    return base + path


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _get(p: dict, path: str, timeout: float) -> dict:
    req = urllib.request.Request(address(p, path), method="GET", headers={**headers(p, path), "user-agent": "FormDesign"})
    try:
        with urllib.request.build_opener(_NoRedirect).open(req, timeout=timeout) as r:
            text = r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        if 300 <= exc.code < 400:
            host = urllib.parse.urlsplit(exc.headers.get("location") or "").hostname or "another address"
            raise ProviderError(f"{p['name']} points to {host}; the key was not sent there. Set the address in Preferences, AI") from None
        raise ProviderError(f"{p['name']} answered {exc.code}") from None
    except (urllib.error.URLError, OSError) as exc:
        raise ProviderError(f"{p['name']} could not be reached: {exc}") from None
    try:
        return json.loads(text)
    except ValueError as exc:
        raise ProviderError(f"{p['name']} answered with something that is not JSON ({exc})") from None


_models: dict[str, list[dict]] = {}


def _says_anthropic(entry: dict) -> bool:
    api = entry.get("api")
    if entry.get("recommended_api") == "messages" or (isinstance(api, dict) and "messages" in api):
        return True
    return any("anthropic" in str(entry.get(k) or "").lower() for k in ("owned_by", "provider", "type", "format"))


def models(p: dict) -> list[dict]:
    body = _get(p, "/models", 20)
    rows = body.get("data") or body.get("models") or []
    out = {}
    for m in rows if isinstance(rows, list) else []:
        if not isinstance(m, dict):
            continue
        mid = str(m.get("id") or m.get("name") or "").removeprefix("models/")
        if mid:
            out[mid] = {"id": mid, "messages": p["id"] == "anthropic" or _says_anthropic(m)}
    listed = sorted(out.values(), key=lambda m: m["id"])
    _models[p["base_url"]] = listed
    return listed


def wire(p: dict, model: str) -> str:
    """Which API a model answers on: Anthropic's Messages, OpenCode's per-model choice (gpt- models on Responses, models its
    list marks Anthropic-compatible on Messages), chat completions for everything else."""
    if p["id"] == "anthropic":
        return "messages"
    if p["id"] != "opencode-zen":
        return "chat-completions"
    if model.startswith("gpt-"):
        return "responses"
    listed = _models.get(p["base_url"])
    if listed is None:
        try:
            listed = models(p)
        except ProviderError:
            listed = []
    return "messages" if any(m["id"] == model and m["messages"] for m in listed) else "chat-completions"


def answers(p: dict) -> bool:
    try:
        _get(p, "/models", 2)
        return True
    except ProviderError:
        return False
