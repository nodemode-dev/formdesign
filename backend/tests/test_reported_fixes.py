import json
import os
import stat
from pathlib import Path

import pytest

from app.engine.core import core
from conftest import INAPP_HEADER, MCP_PATH, inapp_token, own_origin, set_policy


def docs_and_pages(client):
    st = client.portal.call(core.state)
    return len(st["docs"]), client.portal.call(core.inspect)["pageCount"]


def new_document(client, pages=1):
    r = client.post("/api/documents/new", json={"preset": "Letter", "pages": pages, "facingPages": False})
    assert r.status_code == 200, r.text
    return docs_and_pages(client)


def mcp_call(client, name, args, headers=None):
    init = {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "family-test-agent", "version": "1"}}}
    r = client.post(MCP_PATH, json=init, headers=headers or {})
    hdrs = {**(headers or {}), **({"mcp-session-id": r.headers["mcp-session-id"]} if r.headers.get("mcp-session-id") else {})}
    r = client.post(MCP_PATH, json={"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}, headers=hdrs)
    assert r.status_code == 200, r.text
    return r.json()


def test_rest_command_runs_in_the_active_document(client):
    docs, pages = new_document(client)
    r = client.post("/api/commands/layout.pages.insert", json={"params": {"count": 2}}, headers={"origin": own_origin()})
    assert r.status_code == 200, r.text
    assert docs_and_pages(client) == (docs, pages + 2)


def test_mcp_run_command_runs_in_the_active_document(client):
    docs, pages = new_document(client)
    set_policy("allowed")
    try:
        reply = mcp_call(client, "run_command", {"id": "layout.pages.insert", "params": {"count": 2}})
    finally:
        set_policy("ask")
    assert not reply["result"].get("isError"), reply
    assert docs_and_pages(client) == (docs, pages + 2)


def test_routed_commands_still_open_new_documents(client):
    docs, _ = new_document(client)
    r = client.post("/api/commands/file.new", json={"params": {"preset": "A4", "pages": 3}}, headers={"origin": own_origin()})
    assert r.status_code == 200, r.text
    assert docs_and_pages(client) == (docs + 1, 3)


def test_save_into_a_folder_that_cannot_be_made_answers_422(client, tmp_path):
    new_document(client)
    blocker = tmp_path / "a-file"
    blocker.write_text("not a folder", encoding="utf-8")
    r = client.post("/api/documents/save", json={"path": str(blocker / "sub" / "layout.fdes")})
    assert r.status_code == 422, r.text
    assert "cannot save" in r.json()["detail"]


def test_mcp_tool_name_that_is_not_a_string_is_a_jsonrpc_error(client):
    for name in (["outline"], {"n": 1}, 7, None):
        reply = mcp_call(client, name, {})
        assert reply["error"]["code"] == -32602, reply


def test_mcp_arguments_that_are_not_an_object_are_a_jsonrpc_error(client):
    reply = mcp_call(client, "outline", ["page", 1])
    assert reply["error"]["code"] == -32602, reply
    assert "arguments" in reply["error"]["message"]


def export_png(client, page):
    return client.post("/api/documents/export", json={"format": "png", "options": {"page": page, "scale": 0.25}})


def core_png(client, index):
    return client.portal.call(lambda: core.call("page.png", {"page": index, "scale": 0.25, "bleed": False, "format": "png"})).bin


def test_png_export_counts_pages_from_1_like_svg(client):
    assert client.post("/api/templates/magazine-longread-swiss/new", json={}).status_code == 200
    assert client.portal.call(core.inspect)["pageCount"] >= 2
    first, second = export_png(client, 1), export_png(client, 2)
    assert first.status_code == 200 and second.status_code == 200, (first.text[:300], second.text[:300])
    assert first.content == core_png(client, 0)
    assert second.content == core_png(client, 1)
    assert first.content != second.content
    zero = export_png(client, 0)
    assert zero.status_code == 422 and "1-based" in zero.json()["detail"]
    assert export_png(client, "two").status_code == 422
    svg = client.post("/api/documents/export", json={"format": "svg", "options": {"page": 0}})
    assert svg.status_code == 422 and "1-based" in svg.json()["detail"]


def test_mcp_export_description_says_pages_count_from_1():
    from app.routers.mcp import TOOLS
    desc = next(t["description"] for t in TOOLS if t["name"] == "export_document")
    assert "options.page counts from 1" in desc and "from 0" not in desc


def config_of(argv):
    i = argv.index("--mcp-config") if "--mcp-config" in argv else -1
    return argv[i + 1] if i >= 0 else None


@pytest.mark.parametrize("launch", ["terminal", "chat"])
def test_in_app_token_is_never_on_the_claude_command_line(launch, monkeypatch):
    from app.services import claude_chat, claude_code
    monkeypatch.setattr(claude_code, "wrap", lambda cmd: cmd)
    token, mcp_file = claude_code.issue()
    argv = claude_code.argv("/usr/bin/claude", mcp_file, "hello") if launch == "terminal" else claude_chat._argv("/usr/bin/claude", "hello", None, mcp_file)
    assert not any(token in a for a in argv), "the token is readable by any process that lists command lines"
    path = Path(config_of(argv))
    assert path.is_file()
    servers = json.loads(path.read_text(encoding="utf-8"))["mcpServers"]
    assert servers["formdesign_tab"]["headers"][INAPP_HEADER] == token
    if os.name != "nt":
        assert stat.S_IMODE(path.stat().st_mode) == 0o600


@pytest.mark.parametrize("cid", ["file.recovery.open", "file.recovery.save"])
def test_an_outside_agent_asks_before_running_recovery(cid):
    from app.services import agents as A
    assert A.gate_reason("run_command", {"id": cid, "params": {"dir": "/tmp/x"}})
    assert A.gate_reason("run_commands", {"commands": [{"command": cid, "params": {"dir": "/tmp/x"}}]})


@pytest.mark.parametrize("action", ["paginate", "sync"])
def test_an_outside_agent_asks_before_a_book_rewrites_its_chapters(action):
    from app.services import agents as A
    assert A.gate_reason("book", {"action": action, "book": "x.fdbook"})


def chapter_bytes(inner):
    import io
    import zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("document.fdoc", inner)
        z.writestr("meta.json", "{}")
    return buf.getvalue()


def test_a_book_keeps_the_chapter_as_it_was_before_rewriting_it(tmp_path):
    import zipfile
    from app.services import books, versions
    chapter = tmp_path / "Chapter.fdes"
    before = chapter_bytes(b"old")
    chapter.write_bytes(before)
    assert books._write_back(chapter, b"new")
    with zipfile.ZipFile(chapter) as z:
        assert z.read("document.fdoc") == b"new"
    kept = versions.listing(str(chapter))
    assert kept and versions.read(str(chapter), kept[0]["id"]) == before
    assert [p.name for p in tmp_path.iterdir()] == ["Chapter.fdes"]


def test_a_failed_write_leaves_the_file_whole(tmp_path, monkeypatch):
    import os
    from app.core import files
    target = tmp_path / "Doc.fdes"
    target.write_bytes(b"whole")
    def broken(src, dst):
        raise OSError(28, "No space left on device")
    monkeypatch.setattr(files.os, "replace", broken)
    with pytest.raises(OSError):
        files.write_atomic(target, b"partial")
    assert target.read_bytes() == b"whole"
    assert [p.name for p in tmp_path.iterdir()] == ["Doc.fdes"]
    assert os.access(target, os.R_OK)


def test_a_review_page_can_list_and_post_its_comments(client, bare):
    new_document(client)
    r = client.post("/api/review/share")
    assert r.status_code == 200, r.text
    view = r.json()
    page = bare.get(f"/sites/{view['slug']}/")
    assert page.status_code == 200
    csp = page.headers["content-security-policy"]
    assert "sandbox" not in csp and "connect-src 'self'" in csp and "script-src 'self'" in csp
    token = view["token"]
    same = {"origin": own_origin(), "sec-fetch-site": "same-origin"}
    listed = client.get(f"/api/review/public/{token}/comments", headers={"sec-fetch-site": "same-origin"})
    assert listed.status_code == 200, listed.text
    posted = client.post(f"/api/review/public/{token}/comments", json={"name": "Sam", "text": "Looks good", "page": 0, "x": 0.5, "y": 0.5}, headers=same)
    assert posted.status_code == 200, posted.text
    assert client.post("/api/review/stop").status_code == 200


def test_a_published_site_stays_sandboxed(client, bare, tmp_path):
    from app.services.website import PUBLISHED_DIR
    site = PUBLISHED_DIR / "plain-site"
    site.mkdir(parents=True, exist_ok=True)
    (site / "index.html").write_text("<p>hi</p>", encoding="utf-8")
    try:
        page = bare.get("/sites/plain-site/")
        assert page.status_code == 200
        assert page.headers["content-security-policy"].startswith("sandbox")
    finally:
        (site / "index.html").unlink()
        site.rmdir()


NPM_SHIM = """@ECHO off\r
GOTO start\r
:find_dp0\r
SET dp0=%~dp0\r
EXIT /b\r
:start\r
SETLOCAL\r
CALL :find_dp0\r
\r
IF EXIST "%dp0%\\node.exe" (\r
  SET "_prog=%dp0%\\node.exe"\r
) ELSE (\r
  SET "_prog=node"\r
  SET PATHEXT=%PATHEXT:;.JS;=;%\r
)\r
\r
endLocal & goto #_undefined_# 2>NUL || title %COMSPEC% & "%_prog%"  "%dp0%\\node_modules\\@anthropic-ai\\claude-code\\cli.js" %*\r
"""
AWKWARD = ['Make the headline say "Sale" & add a CTA', "first line\nsecond line", "100% of %USERPROFILE%", "a|b"]


def test_a_windows_npm_shim_runs_node_directly_with_the_text_untouched(tmp_path):
    from app.services import agent_lookup
    shim = tmp_path / "claude.cmd"
    shim.write_text(NPM_SHIM, encoding="utf-8")
    (tmp_path / "node.exe").write_bytes(b"")
    script = tmp_path / "node_modules" / "@anthropic-ai" / "claude-code" / "cli.js"
    script.parent.mkdir(parents=True)
    script.write_text("", encoding="utf-8")
    for text in AWKWARD:
        argv = agent_lookup.start_argv([str(shim), "-p", "--", text], env={"COMSPEC": "cmd.exe"}, platform="win32")
        assert argv == [str(tmp_path / "node.exe"), str(script), "-p", "--", text]


def test_a_windows_shim_that_names_an_exe_runs_it_directly(tmp_path):
    from app.services import agent_lookup
    shim = tmp_path / "claude.cmd"
    exe = tmp_path / "node_modules" / "pkg" / "bin" / "claude.exe"
    exe.parent.mkdir(parents=True)
    exe.write_bytes(b"")
    shim.write_text('@ECHO off\r\n"%dp0%\\node_modules\\pkg\\bin\\claude.exe"   %*\r\n', encoding="utf-8")
    assert agent_lookup.start_argv([str(shim), "--", "a & b"], env={}, platform="win32") == [str(exe), "--", "a & b"]


CMD_REFUSED = ['say "Sale" now', '"quoted"', "first line\nsecond line", "100% done", "%USERPROFILE%", "a&b", "plain words & more",
               "a|b", "a < b", "a > b", "^caret", "(group)", "wow!", "x\x7fy", "tab\there", "nul\x00byte", "esc\x1b"]


def _plain_bat(folder):
    folder.mkdir(parents=True, exist_ok=True)
    bat = folder / "claude.bat"
    bat.write_text("@echo off\r\nsomething %*\r\n", encoding="utf-8")
    return bat


@pytest.mark.parametrize("text", CMD_REFUSED)
def test_text_the_windows_command_interpreter_would_act_on_is_refused(tmp_path, text):
    from app.services import agent_lookup
    bat = _plain_bat(tmp_path)
    with pytest.raises(agent_lookup.StartRefused, match="standard input or a file"):
        agent_lookup.start_argv([str(bat), "--", text], env={"COMSPEC": "cmd.exe"}, platform="win32")


@pytest.mark.parametrize("folder", ["plain", "Program Files"])
def test_spaces_do_not_let_special_characters_through_the_windows_command_interpreter(tmp_path, folder):
    from app.services import agent_lookup
    bat = _plain_bat(tmp_path / folder)
    with pytest.raises(agent_lookup.StartRefused):
        agent_lookup.start_argv([str(bat), "--", "plain words & more"], env={"COMSPEC": "cmd.exe"}, platform="win32")
    with pytest.raises(agent_lookup.StartRefused):
        agent_lookup.start_argv([str(bat), "--", "nospaces&more"], env={"COMSPEC": "cmd.exe"}, platform="win32")


def test_plain_words_pass_through_the_windows_command_interpreter(tmp_path):
    from app.services import agent_lookup
    bat = _plain_bat(tmp_path / "Program Files")
    argv = agent_lookup.start_argv([str(bat), "--", "plain words", "--model=x.y"], env={"COMSPEC": "C:/Windows/cmd.exe"}, platform="win32")
    assert argv == ["C:/Windows/cmd.exe", "/d", "/v:off", "/c", str(bat), "--", "plain words", "--model=x.y"]


def test_a_cmd_file_that_is_not_a_shim_goes_through_the_strict_interpreter_path(tmp_path):
    from app.services import agent_lookup
    cmd = tmp_path / "tool.cmd"
    cmd.write_text("@echo off\r\nsomething %*\r\n", encoding="utf-8")
    assert agent_lookup.start_argv([str(cmd), "ok"], env={}, platform="win32") == ["cmd.exe", "/d", "/v:off", "/c", str(cmd), "ok"]
    with pytest.raises(agent_lookup.StartRefused):
        agent_lookup.start_argv([str(cmd), "a&b"], env={}, platform="win32")


def test_a_program_path_with_a_special_character_is_refused_on_the_interpreter_path(tmp_path):
    from app.services import agent_lookup
    bat = _plain_bat(tmp_path / "Tools (x86)")
    with pytest.raises(agent_lookup.StartRefused):
        agent_lookup.start_argv([str(bat), "plain"], env={"COMSPEC": "cmd.exe"}, platform="win32")


def test_a_shim_whose_script_is_missing_falls_back_to_the_strict_interpreter_path(tmp_path):
    from app.services import agent_lookup
    shim = tmp_path / "claude.cmd"
    shim.write_text(NPM_SHIM, encoding="utf-8")
    (tmp_path / "node.exe").write_bytes(b"")
    assert agent_lookup.start_argv([str(shim), "-p"], env={"COMSPEC": "cmd.exe"}, platform="win32")[:4] == ["cmd.exe", "/d", "/v:off", "/c"]
    with pytest.raises(agent_lookup.StartRefused):
        agent_lookup.start_argv([str(shim), "-p", "a & b"], env={"COMSPEC": "cmd.exe"}, platform="win32")


def test_a_shim_finds_node_on_path_when_none_sits_beside_it(tmp_path):
    from app.services import agent_lookup
    shim_dir = tmp_path / "npm"
    shim_dir.mkdir()
    shim = shim_dir / "claude.cmd"
    shim.write_text(NPM_SHIM, encoding="utf-8")
    script = shim_dir / "node_modules" / "@anthropic-ai" / "claude-code" / "cli.js"
    script.parent.mkdir(parents=True)
    script.write_text("", encoding="utf-8")
    node_dir = tmp_path / "nodejs"
    node_dir.mkdir()
    node = node_dir / "node"
    node.write_text("", encoding="utf-8")
    node.chmod(0o755)
    argv = agent_lookup.start_argv([str(shim), "--", "a & b %X%"], env={"PATH": str(node_dir)}, platform="win32")
    assert argv == [str(node), str(script), "--", "a & b %X%"]


def test_a_windows_exe_is_started_as_it_is(tmp_path):
    from app.services import agent_lookup
    assert agent_lookup.start_argv(["C:/x/claude.exe", "--", "a\nb & 100%"], env={}, platform="win32") == ["C:/x/claude.exe", "--", "a\nb & 100%"]


def test_an_atomic_save_through_a_link_writes_the_linked_file(tmp_path):
    from app.core import files
    real = tmp_path / "real" / "Doc.fdes"
    real.parent.mkdir()
    real.write_bytes(b"before")
    link = tmp_path / "Doc.fdes"
    link.symlink_to(real)
    files.write_atomic(link, b"after")
    assert link.is_symlink() and real.read_bytes() == b"after"


def test_a_website_is_never_published_into_a_review_folder(client, bare):
    new_document(client)
    view = client.post("/api/review/share").json()
    try:
        r = client.post("/api/website/publish", json={"slug": view["slug"]})
        assert r.status_code == 200, r.text
        assert r.json()["slug"] != view["slug"]
        assert bare.get(f"/sites/{r.json()['slug']}/").headers["content-security-policy"].startswith("sandbox")
        assert client.post("/api/website/unpublish", json={"slug": r.json()["slug"]}).status_code == 200
    finally:
        assert client.post("/api/review/stop").status_code == 200


def test_only_the_files_a_review_writes_get_its_page_policy(client, bare):
    from app.services.website import PUBLISHED_DIR
    new_document(client)
    view = client.post("/api/review/share").json()
    extra = PUBLISHED_DIR / view["slug"] / "extra.html"
    extra.write_text("<p>hi</p>", encoding="utf-8")
    try:
        assert "sandbox" not in bare.get(f"/sites/{view['slug']}/review.js").headers["content-security-policy"]
        assert bare.get(f"/sites/{view['slug']}/extra.html").headers["content-security-policy"].startswith("sandbox")
    finally:
        extra.unlink()
        assert client.post("/api/review/stop").status_code == 200
