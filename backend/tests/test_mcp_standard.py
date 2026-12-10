import asyncio
import json
import os
import stat
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

from conftest import ENGINE_PORT, MCP_PATH, REPO, WINDOW_ORIGINS

WINDOW = {"origin": WINDOW_ORIGINS[0]}
NO_WINDOW_KEY = "x-formdesign-window-key"
PLAIN = {NO_WINDOW_KEY: ""}
LOOPBACK_HOST = {"host": f"127.0.0.1:{ENGINE_PORT}"}


def agent_headers():
    from app.core import agent_key, config

    agent_key.ensure(config.DATA_DIR)
    return {"authorization": f"Bearer {agent_key.read(config.DATA_DIR)}", NO_WINDOW_KEY: ""}


def rpc(bare, method, params=None, headers=None, rid=1):
    return bare.post(MCP_PATH, json={"jsonrpc": "2.0", "id": rid, "method": method, "params": params or {}}, headers=headers if headers is not None else agent_headers())


def call(client, name, args, agent="standard-test-agent", headers=None):
    hdrs = agent_headers() if headers is None else headers
    init = {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": agent, "version": "1"}}
    sid = rpc(client, "initialize", init, hdrs).headers.get("mcp-session-id")
    r = rpc(client, "tools/call", {"name": name, "arguments": args}, {**hdrs, "mcp-session-id": sid}, rid=2)
    assert r.status_code == 200, r.text
    return r.json()["result"]


def text_of(result):
    return " ".join(c.get("text", "") for c in result.get("content", []) if isinstance(c, dict))


def wait_for(ws, what):
    for _ in range(400):
        msg = ws.receive_json()
        if msg.get("type") == "agents" and msg.get("what") == what:
            return msg
    raise AssertionError(f"no {what} event reached the window")


def asked(client, bare, name, args, answer, agent="standard-test-agent"):
    from app.core import window_key

    out = {}
    with client.websocket_connect(f"/api/ws?ticket={window_key.ticket()}", headers={**LOOPBACK_HOST, **WINDOW}) as ws:
        worker = threading.Thread(target=lambda: out.setdefault("result", call(client, name, args, agent)))
        worker.start()
        event = wait_for(ws, "approval")
        out["event"] = event
        if answer is not None:
            out["answer"] = client.post(f"/api/agents/approvals/{event['id']}", json=answer, headers=WINDOW)
        wait_for(ws, "approvals")
        worker.join(30)
    return out


def no_question(client, bare, name, args):
    from app.core import window_key

    with client.websocket_connect(f"/api/ws?ticket={window_key.ticket()}", headers={**LOOPBACK_HOST, **WINDOW}):
        return call(client, name, args)


@pytest.fixture(autouse=True)
def clean_consent(client):
    from app.routers import mcp
    from app.services import agents

    getattr(agents, "ALWAYS_TOOLS", set()).clear()
    getattr(mcp, "_declined", {}).clear()
    agents.set_policy("standard-test-agent", "ask")
    yield
    getattr(agents, "ALWAYS_TOOLS", set()).clear()
    getattr(mcp, "_declined", {}).clear()
    agents.set_policy("standard-test-agent", "ask")
    if hasattr(agents, "set_folders"):
        agents.set_folders([])


@pytest.fixture
def agent_dir():
    from app.services import agent_paths

    return agent_paths.agent_dir()


@pytest.fixture
def outside(tmp_path):
    folder = tmp_path / "outside"
    folder.mkdir()
    return folder


def a_pdf(path):
    import pypdfium2 as pdfium

    pdf = pdfium.PdfDocument.new()
    pdf.new_page(200, 200)
    pdf.save(str(path))
    return path


# The window key and the guard


@pytest.mark.parametrize("path", ["/api/agents", "/api/capabilities", "/api/templates", "/api/mcp/status", "/api/notices"])
def test_api_gets_need_a_key(bare, path):
    assert bare.get(path).status_code == 403
    assert bare.get(path, headers=WINDOW).status_code == 403


@pytest.mark.parametrize("path", ["/api/health", "/api/version"])
def test_health_and_version_stay_open(bare, path):
    assert bare.get(path).status_code == 200


def test_mcp_needs_the_agent_key_and_refuses_with_403(bare):
    r = rpc(bare, "tools/list", headers={})
    assert r.status_code == 403
    r = rpc(bare, "tools/list", headers={"authorization": "Bearer not-the-key"})
    assert r.status_code == 403
    assert rpc(bare, "tools/list").status_code == 200


@pytest.mark.parametrize("method,path,body", [
    ("GET", "/api/agents", None),
    ("POST", "/api/agents/enabled", {"enabled": True}),
    ("POST", "/api/agents/policy", {"client": "x", "policy": "allow"}),
    ("POST", "/api/agents/folders", {"folders": ["/"]}),
    ("POST", "/api/agents/approvals/0123456789ab", {"approve": True}),
    ("POST", "/api/window/ticket", {}),
    ("POST", "/api/window/sign", {}),
    ("POST", "/api/term", {"preset": "shell"}),
])
def test_the_agent_key_opens_nothing_the_window_owns(bare, method, path, body):
    r = bare.request(method, path, json=body, headers={**agent_headers(), **WINDOW})
    assert r.status_code == 403


@pytest.mark.parametrize("path", ["/api/commands", "/api/capabilities", "/api/templates"])
def test_the_agent_key_opens_the_catalogue_reads(client, path):
    assert client.get(path, headers=agent_headers()).status_code == 200


@pytest.mark.parametrize("path", ["/api//agents", "/api/./agents", "/api/commands/../agents", "/mcp/../api/agents"])
def test_odd_paths_are_not_a_way_around_the_guard(bare, path):
    assert bare.get(path, headers=agent_headers()).status_code in (403, 404)
    assert bare.get(path).status_code in (403, 404)


def test_the_agent_key_file_is_private_and_only_its_digest_is_kept(tmp_path):
    from app.core import agent_key

    saved = dict(agent_key._STATE)
    try:
        path = agent_key.issue(tmp_path)
        token = agent_key.read(tmp_path)
        if os.name != "nt":
            assert stat.S_IMODE(os.stat(path).st_mode) == 0o600
        assert agent_key.valid(token) and not agent_key.valid(token + "x")
        assert token not in json.dumps({k: str(v) for k, v in agent_key._STATE.items()})
        path.write_text("someone-else\n")
        agent_key.withdraw()
        assert path.read_text() == "someone-else\n"
    finally:
        agent_key._STATE.update(saved)


# Signed URL tickets


def test_a_signed_url_opens_one_element_read(bare, client):
    from app.core import window_key

    path = "/api/core/page.png"
    assert bare.get(path).status_code == 403
    assert client.get(f"{path}?{window_key.SIGN_PARAM}={window_key.signed(path)}", headers=PLAIN).status_code != 403


def test_a_signed_url_is_bound_to_its_path_and_time(bare):
    from app.core import window_key

    other = window_key.signed("/api/core/font")
    assert bare.get(f"/api/core/page.png?{window_key.SIGN_PARAM}={other}").status_code == 403
    old = window_key.signed("/api/core/page.png", int(time.time()) - 5)
    assert bare.get(f"/api/core/page.png?{window_key.SIGN_PARAM}={old}").status_code == 403
    far = window_key.signed("/api/core/page.png", int(time.time()) + 86_400)
    assert bare.get(f"/api/core/page.png?{window_key.SIGN_PARAM}={far}").status_code == 403
    assert bare.get(f"/api/core/page.png?{window_key.SIGN_PARAM}=1.abc").status_code == 403


def test_a_signed_url_is_bound_to_its_query(bare, client):
    from app.core import window_key

    sig = window_key.signed("/api/core/font", query="family=A&style=Regular")
    assert client.get(f"/api/core/font?style=Regular&family=A&{window_key.SIGN_PARAM}={sig}", headers=PLAIN).status_code != 403
    assert bare.get(f"/api/core/font?family=B&style=Regular&{window_key.SIGN_PARAM}={sig}").status_code == 403
    assert bare.get(f"/api/core/font?family=A&style=Regular&x=1&{window_key.SIGN_PARAM}={sig}").status_code == 403


def test_a_non_ascii_signature_is_refused_not_an_error(bare):
    from app.core import window_key

    assert bare.get(f"/api/core/page.png?{window_key.SIGN_PARAM}=1.%C3%A9").status_code == 403
    assert not window_key.signed_valid("/api/core/page.png", "9999999999.é")


def test_signatures_stay_out_of_the_access_log():
    import logging

    from app.core import window_key

    record = logging.LogRecord("uvicorn.access", logging.INFO, "", 0, "%s", (f"/api/core/font?a=1&{window_key.SIGN_PARAM}=123.abc",), None)
    window_key.HideSignatures().filter(record)
    assert "123.abc" not in record.args[0]


def test_a_signed_url_never_opens_a_json_read_or_a_write(bare):
    from app.core import window_key

    assert bare.get(f"/api/agents?{window_key.SIGN_PARAM}={window_key.signed('/api/agents')}").status_code == 403
    path = "/api/core/page.png"
    assert bare.post(f"{path}?{window_key.SIGN_PARAM}={window_key.signed(path)}").status_code == 403


def test_the_signing_key_is_only_given_to_the_window(bare, client):
    assert bare.post("/api/window/sign").status_code == 403
    grant = client.post("/api/window/sign").json()
    assert set(grant) == {"key", "life", "param"}


def test_the_window_side_signature_matches_the_engine():
    from app.core import window_key

    sig = window_key.signature("/api/templates/a b/thumb.png", 1_900_000_000)
    assert len(sig) == 32 and sig == window_key.signature("/api/templates/a b/thumb.png", 1_900_000_000)


# The claim


@pytest.fixture
def unclaimed(monkeypatch):
    from app.core import window_key

    monkeypatch.setitem(window_key.STATE, "claimed", False)
    monkeypatch.setitem(window_key.STATE, "secondClaim", False)
    monkeypatch.setenv(window_key.CLAIM_PRINT_ENV, "1")
    monkeypatch.setitem(window_key._SESSION, "path", None)
    return window_key


def test_no_first_come_claim(bare, unclaimed):
    assert bare.post("/api/window/key").status_code in (403, 404)
    assert bare.post("/api/window/key", json={}).status_code in (403, 404)
    assert unclaimed.STATE["claimed"] is False


def test_a_wrong_code_is_refused(bare, unclaimed):
    assert bare.post("/api/window/key", json={"code": "wrong"}).status_code == 403


def test_the_launcher_code_claims_once(bare, unclaimed):
    first = bare.post("/api/window/key", json={"code": unclaimed.CLAIM_CODE})
    assert first.status_code == 200 and unclaimed.valid(first.json()["key"])
    assert bare.post("/api/window/key", json={"code": unclaimed.CLAIM_CODE}).status_code == 409
    assert bare.post("/api/window/key", json={"code": "wrong"}).status_code == 403


def test_with_no_terminal_the_claim_does_not_exist(bare, unclaimed, monkeypatch):
    monkeypatch.delenv(unclaimed.CLAIM_PRINT_ENV)
    assert bare.post("/api/window/key", json={"code": unclaimed.CLAIM_CODE}).status_code == 404


def test_the_claim_code_is_not_left_in_the_environment():
    from app.core import window_key

    assert window_key.CLAIM_ENV not in os.environ


def test_announce_prints_only_when_it_may(unclaimed, monkeypatch, capsys):
    assert unclaimed.announce("http://127.0.0.1:1")
    assert f"#claim={unclaimed.CLAIM_CODE}" in capsys.readouterr().err
    monkeypatch.delenv(unclaimed.CLAIM_PRINT_ENV)
    assert not unclaimed.announce("http://127.0.0.1:1")
    assert capsys.readouterr().err == ""


def test_a_reload_keeps_the_claim_closed(tmp_path, unclaimed, monkeypatch):
    monkeypatch.setattr(unclaimed, "_CLAIM_GIVEN", unclaimed.CLAIM_CODE)
    monkeypatch.setitem(unclaimed._SESSION, "path", tmp_path / unclaimed.SESSION_FILE)
    monkeypatch.setitem(unclaimed._DIGESTS, "key", unclaimed._DIGESTS["key"])
    key = unclaimed.claim(unclaimed.CLAIM_CODE)
    record = (tmp_path / unclaimed.SESSION_FILE).read_text()
    assert key not in record
    if os.name != "nt":
        assert stat.S_IMODE(os.stat(tmp_path / unclaimed.SESSION_FILE).st_mode) == 0o600
    monkeypatch.setitem(unclaimed.STATE, "claimed", False)
    monkeypatch.setitem(unclaimed._DIGESTS, "key", b"\0" * 32)
    assert unclaimed.restore(tmp_path)
    assert unclaimed.STATE["claimed"] and unclaimed.valid(key)


# The tool contract


def planted(path, record, mode=0o600):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode)
    with os.fdopen(fd, "w") as handle:
        json.dump(record, handle)
    os.chmod(path, mode)


def test_a_planted_session_record_does_not_set_the_key(tmp_path, unclaimed, monkeypatch):
    import hashlib

    monkeypatch.setattr(unclaimed, "_CLAIM_GIVEN", unclaimed.CLAIM_CODE)
    monkeypatch.setitem(unclaimed._DIGESTS, "key", unclaimed._DIGESTS["key"])
    theirs = hashlib.sha256(b"planted-key").digest()
    record = tmp_path / unclaimed.SESSION_FILE
    planted(record, {"code": hashlib.sha256(unclaimed.CLAIM_CODE.encode()).hexdigest(), "key": theirs.hex(), "mac": "0" * 64})
    assert not unclaimed.restore(tmp_path)
    assert not unclaimed.valid("planted-key") and not unclaimed.STATE["claimed"]
    assert unclaimed.CLAIM_CODE not in record.read_text() if record.exists() else True


def test_a_session_record_others_can_write_or_a_link_is_not_read(tmp_path, unclaimed, monkeypatch):
    monkeypatch.setattr(unclaimed, "_CLAIM_GIVEN", unclaimed.CLAIM_CODE)
    monkeypatch.setitem(unclaimed._DIGESTS, "key", unclaimed._DIGESTS["key"])
    monkeypatch.setitem(unclaimed._SESSION, "path", tmp_path / unclaimed.SESSION_FILE)
    key = unclaimed.claim(unclaimed.CLAIM_CODE)
    record = tmp_path / unclaimed.SESSION_FILE
    assert "code" not in json.loads(record.read_text())
    monkeypatch.setitem(unclaimed.STATE, "claimed", False)
    if os.name != "nt":
        os.chmod(record, 0o666)
        assert not unclaimed.restore(tmp_path) and not unclaimed.STATE["claimed"]
        real = tmp_path / "elsewhere.json"
        planted(real, {"key": "00", "mac": "00"})
        record.unlink(missing_ok=True)
        record.symlink_to(real)
        assert not unclaimed.restore(tmp_path)
    assert key is not None


def test_no_restore_without_a_launcher_code(tmp_path, unclaimed, monkeypatch):
    monkeypatch.setattr(unclaimed, "_CLAIM_GIVEN", "")
    planted(tmp_path / unclaimed.SESSION_FILE, {"key": "00" * 32, "mac": "00"})
    assert not unclaimed.restore(tmp_path)


def test_every_tool_has_a_title_and_four_hints():
    from app.routers import mcp

    for tool in mcp.TOOLS:
        ann = tool["annotations"]
        assert tool["title"] and tool["title"] != tool["name"] and ann["title"] == tool["title"]
        for hint in ("readOnlyHint", "destructiveHint", "idempotentHint", "openWorldHint"):
            assert isinstance(ann[hint], bool), (tool["name"], hint)
        assert not (ann["readOnlyHint"] and ann["destructiveHint"]), tool["name"]
        assert tool["inputSchema"]["additionalProperties"] is False


def test_the_tool_helper_refuses_bad_definitions():
    from app.routers import mcp

    ok = dict(readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=False)
    with pytest.raises(TypeError):
        mcp._tool("x", "X", "d", {}, readOnlyHint=False, destructiveHint=False, idempotentHint=False)
    with pytest.raises(TypeError):
        mcp._tool("x", "X", "d", {}, **{**ok, "openWorldHint": None})
    with pytest.raises(ValueError):
        mcp._tool("x", "X", "d", {}, **{**ok, "readOnlyHint": True, "destructiveHint": True})
    with pytest.raises(ValueError):
        mcp._tool("x", "x", "d", {}, **ok)
    with pytest.raises(ValueError):
        mcp._tool("x", "X", "d", {}, ["missing"], **ok)


@pytest.mark.parametrize("name,destructive", [
    ("save_document", True), ("export_document", True), ("run_command", True), ("run_commands", True), ("publish_website", True),
    ("save_template", True), ("undo", False), ("redo", False), ("set_slots", True), ("place_word", True), ("show", False),
])
def test_destructive_classification(name, destructive):
    from app.routers import mcp

    assert next(t for t in mcp.TOOLS if t["name"] == name)["annotations"]["destructiveHint"] is destructive


def test_an_unknown_argument_names_what_the_tool_takes(client):
    result = call(client, "list_templates", {"colour": "red"})
    assert result.get("isError") and "does not take colour" in text_of(result) and "category" in text_of(result)


def test_a_wrong_type_is_a_tool_error(client):
    result = call(client, "preview", {"page": "one"})
    assert result.get("isError") and "page must be integer" in text_of(result)
    assert call(client, "preview", {"page": True}).get("isError")


# Consent


def test_a_change_with_no_window_is_refused(client):
    result = call(client, "undo", {})
    assert result.get("isError") and "No FormDesign window is open" in text_of(result)


def test_an_allow_policy_for_a_name_no_longer_skips_the_question(client):
    from app.services import agents

    agents.set_policy("standard-test-agent", "allow")
    assert "No FormDesign window is open" in text_of(call(client, "undo", {}))


def test_the_question_shows_every_argument_and_who_asks(client, bare):
    text = "line one‮evil " + "x" * 3000
    out = asked(client, bare, "find_change", {"op": "count", "find": text}, {"approve": False})
    event = out["event"]
    assert event["agent"] == "Outside agent: standard-test-agent"
    assert "x" * 3000 in event["asked"] and "‮" not in event["asked"] and "\\u{202e}" in event["asked"] and "\\u{2028}" in event["asked"]
    assert event["answers"] == ["deny", "once", "always"] and event["alwaysScope"] == "all"
    assert out["result"].get("isError")


def test_an_argument_too_long_to_show_is_refused(client):
    result = no_question(client, None, "find_change", {"op": "count", "find": "x" * 25_000})
    assert result.get("isError") and "too long to show" in text_of(result)


def test_always_is_per_tool_and_for_any_agent(client, bare):
    from app.services import agents

    out = asked(client, bare, "undo", {}, {"approve": True, "always": True})
    assert out["answer"].status_code == 200
    assert "undo" in agents.ALWAYS_TOOLS
    assert agents.policy("standard-test-agent") == "ask"
    result = no_question(client, bare, "undo", {})
    assert "did not allow" not in text_of(result) and "No FormDesign window" not in text_of(result)
    assert "No FormDesign window is open" in text_of(call(client, "redo", {}))


def test_commands_never_get_always(client, bare):
    from app.services import agents

    out = asked(client, bare, "run_command", {"id": "view.zoomIn"}, {"approve": True, "always": True})
    assert out["event"]["answers"] == ["deny", "once"]
    assert "run_command" not in agents.ALWAYS_TOOLS


def test_risky_layout_commands_never_get_always():
    from app.routers import mcp
    from app.services import agents
    from app.services import commands as C

    for cid in agents.GATED_COMMANDS:
        assert not mcp._always_offered("run_commands", {"commands": [{"command": cid}]})
    for cid, meta in C.meta().items():
        if meta.get("risky") or C.risky(cid):
            assert not mcp._always_offered("run_commands", {"commands": [{"command": cid}]}), cid


def test_a_client_named_like_an_app_tab_is_an_outside_agent(client, bare):
    out = asked(client, bare, "undo", {}, {"approve": False}, agent="Claude Code in FormDesign")
    assert out["event"]["agent"].startswith("Outside agent: ")


@pytest.mark.parametrize("name,args", [
    ("run_command", {"id": "script.run", "params": {"commands": [{"command": "file.saveAs", "params": {"path": "/tmp/x.fdes"}}]}}),
    ("run_commands", {"commands": [{"command": "script.run", "params": {"commands": []}}]}),
    ("run_commands", {"commands": [{"command": "data.load", "params": {"text": "a,b\\n1,2"}}]}),
    ("run_command", {"id": "file.place", "params": {"path": "/etc/hosts"}}),
])
def test_commands_that_use_files_or_run_scripts_are_refused(client, name, args):
    result = no_question(client, None, name, args)
    assert result.get("isError") and "read or write files by path" in text_of(result)


def test_a_relative_picture_in_a_slot_is_refused(client):
    result = call(client, "set_slots", {"values": {"hero": "photo.jpg"}})
    assert result.get("isError") and "not an absolute path" in text_of(result)


def test_a_keyed_relative_file_name_is_refused(client):
    result = call(client, "run_command", {"id": "view.zoomIn", "params": {"path": "secret.fdoc"}})
    assert result.get("isError") and "not an absolute path" in text_of(result)


def test_secrets_are_hidden_by_name_and_never_get_always(client):
    out = asked(client, None, "set_slots", {"values": {"apiKey": "sk-not-shown"}}, {"approve": False})
    assert "sk-not-shown" not in out["event"]["asked"] and "(hidden, fingerprint " in out["event"]["asked"]
    assert out["event"]["answers"] == ["deny", "once"]


def test_book_chapters_outside_the_folders_are_refused(agent_dir, outside):
    from app.services import agent_paths, books

    chapter = outside / "chapter.fdoc"
    chapter.write_bytes(b"x")
    book = agent_dir / "standard.fdbook"
    book.write_text(json.dumps({"format": books.BOOK_FORMAT, "documents": [str(chapter)]}))
    token = agent_paths.gate(agent_paths.granted())
    try:
        with pytest.raises(Exception) as refused:
            asyncio.run(books.run(str(book), [], True))
        assert isinstance(refused.value, agent_paths.OutsideAgentFolders), refused.value
    finally:
        agent_paths.ungate(token)
        book.unlink()


def test_a_hard_linked_book_chapter_is_not_read(agent_dir, outside):
    from app.services import agent_paths, books

    secret = outside / "secret.fdoc"
    secret.write_bytes(b"not for agents")
    chapter = agent_dir / "standard-chapter.fdoc"
    chapter.unlink(missing_ok=True)
    os.link(secret, chapter)
    token = agent_paths.gate(agent_paths.granted())
    try:
        with pytest.raises(agent_paths.OutsideAgentFolders):
            books._inner(chapter)
        with pytest.raises(agent_paths.OutsideAgentFolders):
            books._write_back(chapter, b"new")
        assert secret.read_bytes() == b"not for agents"
    finally:
        agent_paths.ungate(token)
        chapter.unlink()


@pytest.mark.parametrize("value", ["~/standard.png", "standard.png", "./standard.png"])
def test_a_slot_picture_must_be_a_full_path_at_the_sink(value, outside, monkeypatch):
    from app.autolayout import slots
    from app.services import agent_paths

    (outside / "standard.png").write_bytes(b"x")
    monkeypatch.chdir(outside)
    monkeypatch.setenv("HOME", str(outside))
    token = agent_paths.gate(agent_paths.granted())
    try:
        with pytest.raises(agent_paths.OutsideAgentFolders):
            slots.image_path(value, None)
    finally:
        agent_paths.ungate(token)


def test_a_slot_picture_outside_the_folders_is_refused_and_one_inside_is_copied(agent_dir, outside):
    from app.autolayout import slots
    from app.core import config
    from app.services import agent_paths

    (outside / "far.png").write_bytes(b"x")
    near = agent_dir / "standard-near.png"
    near.write_bytes(b"y")
    token = agent_paths.gate(agent_paths.granted())
    try:
        with pytest.raises(agent_paths.OutsideAgentFolders):
            slots.image_path(str(outside / "far.png"), None)
        kept = Path(slots.image_path(str(near), None))
        assert kept.read_bytes() == b"y" and kept.parent == config.CACHE_DIR / "agent-pictures"
    finally:
        agent_paths.ungate(token)
        near.unlink()


@pytest.mark.parametrize("name,secret", [
    ("apiKey", True), ("api_key", True), ("accessKey", True), ("signing-key", True), ("authHeader", True), ("bearerValue", True),
    ("sessionCookie", True), ("dbPassword", True), ("accesstoken", True), ("APIToken", True), ("clientsecret", True), ("key", False), ("keyword", False), ("monkey", False), ("path", False),
])
def test_secret_names_follow_the_word_rule(name, secret):
    from app.services import agents

    assert agents.secret_name(name) is secret
    assert agents.secret_name("key", log=True)


def test_a_secret_value_is_fingerprinted_whole():
    from app.services import agents

    shown = agents.masked({"token": {"a": ["deep-secret"]}, "text": "visible"})
    assert "deep-secret" not in json.dumps(shown) and shown["token"].startswith("(hidden, fingerprint ") and shown["text"] == "visible"


@pytest.mark.parametrize("path", [" /tmp/x.pdf", "/tmp/x.pdf ", "/tmp/../tmp/x.pdf", "~/x.pdf"])
def test_a_path_is_checked_exactly_as_given(client, path):
    result = call(client, "read_pdf", {"path": path})
    assert result.get("isError") and "not a full path" in text_of(result)


def test_a_template_never_keeps_an_agent_path(client, outside):
    result = call(client, "save_template", {"spec": {"id": "standard", "image": str(outside / "x.png")}})
    assert result.get("isError") and "does not keep file paths" in text_of(result)


@pytest.mark.parametrize("value", ["/nowhere/never.png", "~/never.png", "pictures/never.png", "never.png", "C:\\never.png"])
def test_a_template_refuses_any_path_like_string_whatever_its_key(client, value):
    spec = {"id": "standard", "frames": [{"slot": "hero", "fill": {"source": value}}]}
    result = call(client, "save_template", {"spec": spec})
    assert result.get("isError") and "does not keep file paths" in text_of(result)


def test_a_template_with_ids_only_is_not_refused_as_a_path():
    from app.routers import mcp

    assert mcp._path_like({"id": "standard", "frames": [{"slot": "hero", "image": "a1"}], "title": "Spring issue"}) == []


# Folders


def test_a_relative_or_empty_path_is_refused(client):
    for path in ("notes.pdf", "", "./x.pdf"):
        result = call(client, "read_pdf", {"path": path})
        assert result.get("isError") and "absolute" in text_of(result)


def test_a_file_in_the_agent_folder_needs_no_question(client, bare, agent_dir):
    pdf = a_pdf(agent_dir / "standard-test.pdf")
    try:
        result = call(client, "read_pdf", {"path": str(pdf), "mode": "info"})
        assert not result.get("isError"), text_of(result)
    finally:
        pdf.unlink()


@pytest.mark.parametrize("tool,key", [("read_pdf", "path"), ("pdf_page_image", "path"), ("intake", "paths"), ("open_document", "path"),
                                      ("place_word", "path"), ("review", "path")])
def test_a_path_outside_is_asked_with_deny_and_once(client, bare, outside, tool, key):
    target = a_pdf(outside / "outside.pdf")
    args = {key: [str(target)] if key == "paths" else str(target)}
    if tool == "place_word":
        args["action"] = "scan"
    if tool == "review":
        args["action"] = "import_pdf_comments"
    out = asked(client, bare, tool, args, {"approve": False})
    assert out["event"]["answers"] == ["deny", "once"]
    assert os.path.realpath(target) in out["event"]["asked"]
    assert out["result"].get("isError")


def test_with_no_window_a_path_outside_is_refused(client, outside):
    result = call(client, "read_pdf", {"path": str(a_pdf(outside / "x.pdf"))})
    assert result.get("isError") and "outside the folders" in text_of(result)


def test_a_link_inside_the_agent_folder_that_points_out_is_outside(client, agent_dir, outside):
    target = a_pdf(outside / "secret.pdf")
    link = agent_dir / "standard-link.pdf"
    link.unlink(missing_ok=True)
    link.symlink_to(target)
    try:
        result = call(client, "read_pdf", {"path": str(link)})
        assert result.get("isError") and "outside the folders" in text_of(result)
    finally:
        link.unlink()


def test_a_hard_linked_file_is_not_read(agent_dir, outside):
    from app.services import agent_paths

    target = outside / "two-names.txt"
    target.write_text("x")
    other = agent_dir / "standard-two-names.txt"
    other.unlink(missing_ok=True)
    os.link(target, other)
    token = agent_paths.gate(agent_paths.granted())
    try:
        with pytest.raises(agent_paths.OutsideAgentFolders):
            agent_paths.read_bytes(other)
    finally:
        agent_paths.ungate(token)
        other.unlink()


def test_intake_does_not_follow_a_link_inside_a_granted_folder(agent_dir, outside):
    from app.intake import pack as P
    from app.services import agent_paths

    folder = agent_dir / "standard-intake"
    folder.mkdir(exist_ok=True)
    (folder / "story.md").write_text("# Kept\n\nThis one is read.\n")
    (outside / "secret.md").write_text("# Secret\n\nThis one is not.\n")
    link = folder / "secret.md"
    link.unlink(missing_ok=True)
    link.symlink_to(outside / "secret.md")
    token = agent_paths.gate(agent_paths.granted())
    try:
        pack = P.ingest([folder], "")
    finally:
        agent_paths.ungate(token)
        link.unlink()
    titles = [a.get("title") for a in pack["articles"]]
    assert "Kept" in titles and "Secret" not in titles


def test_export_takes_a_free_name_instead_of_overwriting(client, bare, agent_dir):
    from app.routers import mcp

    existing = agent_dir / "standard-export.txt"
    existing.write_text("kept")
    try:
        args, writes, replacing = asyncio.run(mcp._write_plan("export_document", {"format": "txt", "path": str(existing)}))
        assert args["path"].endswith("standard-export (2).txt") and not replacing
        args, writes, replacing = asyncio.run(mcp._write_plan("export_document", {"format": "txt", "path": str(existing), "overwrite": True}))
        assert replacing == [existing]
    finally:
        existing.unlink()


def test_overwrite_is_asked_every_time_even_for_an_always_tool(client, bare, agent_dir):
    from app.services import agents

    existing = agent_dir / "standard-overwrite.txt"
    existing.write_text("kept")
    agents.ALWAYS_TOOLS.add("export_document")
    try:
        out = asked(client, bare, "export_document", {"format": "txt", "path": str(existing), "overwrite": True}, {"approve": False})
        assert out["event"]["answers"] == ["deny", "once"]
        assert existing.read_text() == "kept"
    finally:
        existing.unlink()


def test_a_write_through_a_link_is_refused(agent_dir, outside):
    from app.services import agent_paths

    link = agent_dir / "standard-out.pdf"
    link.unlink(missing_ok=True)
    link.symlink_to(outside / "target.pdf")
    token = agent_paths.gate(agent_paths.granted(), agent_paths.approve([outside / "target.pdf"]))
    try:
        with pytest.raises(agent_paths.OutsideAgentFolders):
            agent_paths.check_write(link, False)
    finally:
        agent_paths.ungate(token)
        link.unlink()


def test_agent_folders_are_window_only_and_validated(client, bare, outside):
    assert client.post("/api/agents/folders", json={"folders": ["relative/x"]}, headers=WINDOW).status_code == 400
    assert client.post("/api/agents/folders", json={"folders": ["/x"] * 51}, headers=WINDOW).status_code == 400
    assert client.post("/api/agents/folders", json={"folders": [str(outside)]}, headers=WINDOW).status_code == 200
    from app.services import agent_paths

    assert agent_paths.inside(outside / "a.pdf")


# Setup


def test_the_stdio_bridge_sends_the_agent_key(tmp_path):
    (tmp_path / "mcp-agent.key").write_text("abc123\n")
    env = {**os.environ, "FORMDESIGN_DATA_DIR": str(tmp_path)}
    out = subprocess.run([sys.executable, str(REPO / "setup" / "mcp_stdio.py"), "--headers"], env=env, capture_output=True, text=True, timeout=30)
    assert json.loads(out.stdout) == {"Authorization": "Bearer abc123"}


def test_no_agent_config_holds_a_key():
    text = (REPO / ".mcp.json").read_text()
    assert "Bearer" not in text and "mcp-agent.key" not in text
