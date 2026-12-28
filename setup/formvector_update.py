#!/usr/bin/env python3
"""Finds a newer formvector release than the one frontend/formvector.json pins, verifies it, and moves the pin.

  python3 setup/formvector_update.py            print the newest release and whether it is newer than the pin
  python3 setup/formvector_update.py --apply    also verify it and write its record to frontend/formvector.json

A release counts only when its tag is formvector-<x.y.z>, it carries formvector-<x.y.z>.tar, its record
formvector-<x.y.z>.json and SHA256SUMS, and three things agree: the archive's own SHA-256, the record's sha256 and
the archive's line in SHA256SUMS. Then the archive is unpacked into frontend/vendor/formvector by setup/formvector.py,
so the build and tests that follow use it. Anything that does not agree leaves the pin as it is.

It writes `version=`, `newer=` and `tag=` lines to $GITHUB_OUTPUT when that is set, for the update workflow.
Releases are read from the GitHub API (GITHUB_TOKEN or GH_TOKEN is used when set, for the rate limit), or from
FORMVECTOR_RELEASES when that names a saved answer of that API, for a machine that cannot reach the API. The assets
are still downloaded and verified.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

sys.dont_write_bytecode = True

REPO = Path(__file__).resolve().parent.parent
RECORD = REPO / "frontend" / "formvector.json"
SOURCE = "nodemode-dev/formai-binaries"
API = f"https://api.github.com/repos/{SOURCE}/releases?per_page=100"
TAG = re.compile(r"formvector-(\d+)\.(\d+)\.(\d+)")


def say(text: str) -> None:
    print(f"[formvector-update] {text}")


def get(url: str, json_api: bool = False) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "formvector-update"})
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if json_api:
        request.add_header("Accept", "application/vnd.github+json")
        if token:
            request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


def newest() -> tuple[tuple[int, int, int], dict] | None:
    best = None
    saved = os.environ.get("FORMVECTOR_RELEASES", "").strip()
    listing = Path(saved).read_bytes() if saved else get(API, json_api=True)
    for release in json.loads(listing):
        match = TAG.fullmatch(release.get("tag_name", ""))
        if not match or release.get("draft") or release.get("prerelease"):
            continue
        version = tuple(int(part) for part in match.groups())
        if best is None or version > best[0]:
            best = (version, release)
    return best


def asset(release: dict, name: str) -> bytes:
    for item in release.get("assets", []):
        if item.get("name") == name:
            return get(item["browser_download_url"])
    raise SystemExit(f"[formvector-update] {release['tag_name']} has no {name}; the pin stays")


def output(**values: str) -> None:
    path = os.environ.get("GITHUB_OUTPUT")
    if path:
        with open(path, "a", encoding="utf-8") as out:
            out.writelines(f"{key}={value}\n" for key, value in values.items())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--apply", action="store_true", help="verify the newer release and write its record")
    args = parser.parse_args()
    pinned = json.loads(RECORD.read_text(encoding="utf-8"))
    current = tuple(int(part) for part in pinned["version"].split("."))
    found = newest()
    if found is None:
        say("no formvector release found; the pin stays")
        output(newer="false")
        return 0
    version, release = found
    text = ".".join(map(str, version))
    if version <= current:
        say(f"the pin, formvector {pinned['version']}, is the newest release")
        output(newer="false", version=pinned["version"])
        return 0
    say(f"formvector {text} is newer than the pin, {pinned['version']}")
    output(newer="true", version=text, tag=release["tag_name"])
    if not args.apply:
        return 0
    name = f"formvector-{text}.tar"
    record = json.loads(asset(release, f"formvector-{text}.json"))
    archive = asset(release, name)
    sums = asset(release, "SHA256SUMS").decode("utf-8")
    digest = hashlib.sha256(archive).hexdigest()
    listed = {line.split()[1]: line.split()[0] for line in sums.splitlines() if len(line.split()) == 2}
    if record.get("version") != text or record.get("asset") != name:
        raise SystemExit(f"[formvector-update] the record names {record.get('version')} {record.get('asset')}, not {text} {name}; the pin stays")
    if not (record.get("sha256") == digest == listed.get(name)):
        raise SystemExit(f"[formvector-update] {name} is {digest}, the record says {record.get('sha256')}, "
                         f"SHA256SUMS says {listed.get(name)}; the pin stays")
    old = pinned["version"]
    changes = {
        REPO / "THIRD-PARTY-NOTICES.txt": [(f"library: formvector {old}\n", f"library: formvector {text}\n"),
                                           (f"/releases/tag/formvector-{old}\n", f"/releases/tag/formvector-{text}\n")],
        REPO / "NOTICE.md": [(f"| formvector {old} (", f"| formvector {text} (")],
    }
    edited = {}
    for path, pairs in changes.items():
        body = path.read_text(encoding="utf-8")
        for before, after in pairs:
            if body.count(before) != 1:
                raise SystemExit(f"[formvector-update] {path.name} should name {before.strip()!r} once; the pin stays")
            body = body.replace(before, after)
        edited[path] = body
    RECORD.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for path, body in edited.items():
        path.write_text(body, encoding="utf-8")
    say(f"pinned formvector {text} ({digest[:12]}) in {RECORD.relative_to(REPO)}, NOTICE.md and THIRD-PARTY-NOTICES.txt")
    local = REPO / "frontend" / "vendor" / f".{name}"
    local.parent.mkdir(parents=True, exist_ok=True)
    local.write_bytes(archive)
    try:
        subprocess.run([sys.executable, str(REPO / "setup" / "formvector.py")], check=True,
                       env={**os.environ, "FORMVECTOR_ARCHIVE": str(local)})
    finally:
        local.unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
