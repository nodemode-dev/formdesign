"""The language model providers FormDesign's AI features call: the family's presets, the person's own OpenAI-compatible
entries, where each key is kept, the model lists and which endpoint a model answers on.

The setting is stored in ai.json under `providers` (active id and the list) beside `assistant` ({"enabled": ...}). Keys
never go in that file: they go to the system keychain, and where there is none (Android, some Linux desktops) to
provider-keys.sealed in the data folder, mode 0600, sealed with an Android Keystore key on Android and with keys derived
from a per-install salt elsewhere."""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from app.core import config

KEYCHAIN_SERVICE = "FormDesign model providers"
PLAIN_ID = re.compile(r"^[A-Za-z0-9-]{1,48}$")
OPENCODE_LEGACY = "https://opencode.ai/zen/v1"
OPENCODE_MODELS = "https://opencode.ai/inference/v1/models"
OPENCODE_MESSAGES = "https://opencode.ai/inference/anthropic/v1/messages"
SECRETS_FILE = "provider-keys.sealed"
SALT_FILE = "provider-keys.salt"
SEAL_TAG = b"fds1"
ANDROID_TAG = b"fdsa"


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


_derived: dict[bytes, tuple[bytes, bytes]] = {}


def _install_keys() -> tuple[bytes, bytes]:
    salt_path = config.DATA_DIR / SALT_FILE
    if not salt_path.is_file():
        _private_write(salt_path, os.urandom(32))
    salt = salt_path.read_bytes()
    if salt not in _derived:
        material = hashlib.pbkdf2_hmac("sha256", salt, b"FormDesign model provider keys", 200_000, 64)
        _derived[salt] = (material[:32], material[32:])
    return _derived[salt]


def _stream(key: bytes, nonce: bytes, size: int) -> bytes:
    blocks = (hmac.new(key, nonce + i.to_bytes(8, "big"), hashlib.sha256).digest() for i in range((size + 31) // 32))
    return b"".join(blocks)[:size]


def _android_vault():
    if not on_android():
        return None
    try:
        from java import jclass

        return jclass("ai.nodemode.formdesign.Secrets")
    except Exception:
        return None


def _seal(plain: bytes) -> bytes:
    vault = _android_vault()
    if vault is not None:
        return ANDROID_TAG + bytes(vault.seal(plain))
    enc, mac = _install_keys()
    nonce = os.urandom(16)
    body = bytes(a ^ b for a, b in zip(plain, _stream(enc, nonce, len(plain))))
    return SEAL_TAG + nonce + hmac.new(mac, SEAL_TAG + nonce + body, hashlib.sha256).digest() + body


def _unseal(blob: bytes) -> bytes | None:
    if blob.startswith(ANDROID_TAG):
        vault = _android_vault()
        opened = vault.open(blob[len(ANDROID_TAG):]) if vault is not None else None
        return bytes(opened) if opened is not None else None
    if not blob.startswith(SEAL_TAG) or len(blob) < len(SEAL_TAG) + 48:
        return None
    enc, mac = _install_keys()
    nonce, tag, body = blob[4:20], blob[20:52], blob[52:]
    if not hmac.compare_digest(tag, hmac.new(mac, SEAL_TAG + nonce + body, hashlib.sha256).digest()):
        return None
    return bytes(a ^ b for a, b in zip(body, _stream(enc, nonce, len(body))))


def _sealed() -> dict[str, str]:
    try:
        plain = _unseal((config.DATA_DIR / SECRETS_FILE).read_bytes())
        data = json.loads(plain) if plain else {}
    except (OSError, ValueError):
        return {}
    return {k: v for k, v in data.items() if isinstance(k, str) and isinstance(v, str)} if isinstance(data, dict) else {}


def _seal_keys(keys: dict[str, str]) -> None:
    _private_write(config.DATA_DIR / SECRETS_FILE, _seal(json.dumps(keys).encode()))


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
            return "keychain"
        except Exception:
            pass
    _seal_keys({**_sealed(), pid: key})
    return "file"


def key_clear(pid: str) -> None:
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
        except Exception:
            key = None
        if key:
            return key, "keychain"
    key = _sealed().get(pid)
    return (key, "file") if key else (None, None)


def key(pid: str) -> str | None:
    return kept(pid)[0]


def key_view(pid: str) -> dict:
    found, where = kept(pid)
    return {"present": bool(found), "last4": found[-4:] if found and len(found) >= 8 else None, "kept": where}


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


def _get(p: dict, path: str, timeout: float) -> dict:
    req = urllib.request.Request(address(p, path), method="GET", headers={**headers(p, path), "user-agent": "FormDesign"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            text = r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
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
