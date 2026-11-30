"""THIRD-PARTY-NOTICES.txt: setup/notices.py --check covers what ships, and the engine serves the file to the window."""

import importlib
import sys
from pathlib import Path

import pytest

from conftest import REPO

SETUP = REPO / "setup"


@pytest.fixture()
def notices(monkeypatch):
    monkeypatch.syspath_prepend(str(SETUP))
    for name in ("notices", "notices_assets", "notices_crates", "notices_render", "notices_texts", "notices_wheels"):
        sys.modules.pop(name, None)
    return importlib.import_module("notices")


def test_the_notices_cover_everything_that_ships(notices):
    assert notices.check() == []


def test_every_pinned_package_has_a_notice_even_one_that_ships_on_another_platform(notices):
    listed = {(s.kind, s.name, s.version) for s in notices._previous()}
    for name, (pin, _extras) in {**notices.requirement_roots(), **notices.build_roots()}.items():
        assert ("python", name, pin) in listed
    assert ("python", "pywinpty", "3.0.5") in listed
    assert any(kind == "python" and name == "pyinstaller" for kind, name, _version in listed)


def test_every_section_carries_a_licence_text_or_says_why_not(notices):
    for section in notices._previous():
        assert section.files or section.note, f"{section.kind} {section.name} {section.version}"


def _write(notices, path: Path, sections) -> None:
    path.write_text(notices.render(sections), encoding="utf-8")


def test_the_check_names_a_component_with_no_notice_and_one_that_no_longer_ships(notices, tmp_path, monkeypatch):
    sections = notices._previous()
    dropped = next(s for s in sections if s.kind == "crate")
    stale = notices.Section("npm", "left-behind", "1.0.0", "MIT", "", [("LICENSE", "MIT text\n")])
    out = tmp_path / "THIRD-PARTY-NOTICES.txt"
    _write(notices, out, [s for s in sections if s is not dropped] + [stale])
    monkeypatch.setattr(notices, "OUT", str(out))
    problems = notices.check()
    assert f"crate {dropped.name} {dropped.version} ships but has no notice" in problems
    assert "npm left-behind 1.0.0 has a notice but no longer ships" in problems
    out.unlink()
    missing = notices.check()
    assert len(missing) == 1 and missing[0].endswith("THIRD-PARTY-NOTICES.txt is missing")


def test_the_check_names_a_pin_the_notices_do_not_match(notices, tmp_path, monkeypatch):
    sections = [s for s in notices._previous() if not (s.kind == "python" and s.name == "pypdf")]
    sections.append(notices.Section("python", "pypdf", "0.0.1", "BSD-3-Clause", "", [("LICENSE", "text\n")]))
    out = tmp_path / "THIRD-PARTY-NOTICES.txt"
    _write(notices, out, sections)
    monkeypatch.setattr(notices, "OUT", str(out))
    pin = notices.requirement_roots()["pypdf"][0]
    assert f"python pypdf {pin} is pinned but the notices list 0.0.1" in notices.check()


def test_a_licence_text_shared_by_several_components_is_printed_once_and_read_back_whole(notices):
    text = "Permission is hereby granted.\n\nThe software is provided as is.\n"
    sections = [notices.Section("crate", name, "1.0.0", "MIT", "https://example.org", [("LICENSE-MIT", text)]) for name in ("a", "b")]
    sections.append(notices.Section("crate", "c", "2.0.0", "MIT", "https://example.org", [], "no files"))
    rendered = notices.render(sections)
    assert rendered.count("Permission is hereby granted.") == 1
    back = {s.name: s for s in notices.parse(rendered)}
    assert back["a"].files == [("LICENSE-MIT", text)] and back["b"].files == [("LICENSE-MIT", text)]
    assert back["c"].files == [] and back["c"].note == "no files"


def test_an_extra_only_dependency_is_followed_only_for_the_extras_asked_for(notices):
    assert notices._wanted("uvloop>=0.15; sys_platform != 'win32' and extra == 'standard'", ("standard",)) == ("uvloop", ())
    assert notices._wanted("uvloop>=0.15; extra == 'standard'", ()) is None
    assert notices._wanted('pywin32-ctypes>=0.2.0; sys_platform == "win32"', ()) == ("pywin32-ctypes", ())
    assert notices._wanted('importlib_metadata>=4; python_version < "3.12"', ()) is None


def test_the_engine_serves_the_notices(client):
    res = client.get("/api/notices")
    assert res.status_code == 200 and res.headers["content-type"].startswith("text/plain")
    for line in ("runtime: python ", "python: pypdf ", "npm: @xterm/xterm ", "crate: tauri ", "font: Inter bundled"):
        assert line in res.text


def test_missing_notices_are_reported_not_invented(client, tmp_path, monkeypatch):
    from app.core import config

    monkeypatch.setattr(config, "notices_path", lambda: tmp_path / "none.txt")
    assert client.get("/api/notices").status_code == 404


def test_the_frozen_engine_reads_the_notices_from_its_bundle(tmp_path, monkeypatch):
    from app.core import config

    monkeypatch.setattr(config, "FROZEN", True)
    monkeypatch.setattr(config, "BUNDLE_DIR", tmp_path)
    assert config.notices_path() == tmp_path / "THIRD-PARTY-NOTICES.txt"


def test_the_notices_ship_in_the_frozen_engine_and_the_installers():
    assert '"../THIRD-PARTY-NOTICES.txt": "THIRD-PARTY-NOTICES.txt"' in (REPO / "src-tauri" / "tauri.conf.json").read_text(encoding="utf-8")
    assert '--add-data "$FORMDESIGN_ROOT/THIRD-PARTY-NOTICES.txt${sep}."' in (SETUP / "freeze_backend").read_text(encoding="utf-8")
    assert '--add-data "%ROOT%\\THIRD-PARTY-NOTICES.txt;."' in (SETUP / "freeze_backend.bat").read_text(encoding="utf-8")


def test_a_crate_that_ships_no_licence_file_takes_the_vendored_text_and_names_its_source(notices, tmp_path):
    upstream = tmp_path / "licence-texts" / "crate" / "spirv-0.4.0+sdk-1.4.341.0"
    upstream.mkdir(parents=True)
    (upstream / "LICENSE").write_text("Apache text\n", encoding="utf-8")
    (upstream / "SOURCE.txt").write_text("Upstream licence files.\nFiles:\n  LICENSE: https://example.org/blob/abc/LICENSE\n", encoding="utf-8")
    rebuilt = tmp_path / "licence-texts" / "crate" / "sigchld-0.2.5"
    rebuilt.mkdir(parents=True)
    (rebuilt / "LICENSE").write_text("MIT text\n", encoding="utf-8")
    (rebuilt / "SOURCE.txt").write_text("reconstructed from SPDX MIT, holders from authors in the crate's Cargo.toml\n"
                                        "  LICENSE: https://example.org/MIT.txt\n", encoding="utf-8")
    texts = notices.notices_texts
    assert texts.vendored(str(tmp_path), "crate") == {("spirv", "0.4.0+sdk-1.4.341.0"), ("sigchld", "0.2.5")}
    files, note = texts.lookup(str(tmp_path), "crate", "spirv", "0.4.0+sdk-1.4.341.0")
    assert files == [("LICENSE", "Apache text\n")] and "upstream file https://example.org/blob/abc/LICENSE" in note
    files, note = texts.lookup(str(tmp_path), "crate", "sigchld", "0.2.5")
    assert files == [("LICENSE", "MIT text\n")] and "reconstructed from the SPDX MIT text" in note
    assert texts.lookup(str(tmp_path), "crate", "absent", "1.0.0") is None


def test_every_vendored_licence_text_is_in_the_notices(notices):
    bare = {(s.name, s.version) for s in notices._previous() if s.kind == "crate" and not s.files}
    vendored = notices.notices_texts.vendored(notices.REPO, "crate")
    assert vendored and not vendored & bare
