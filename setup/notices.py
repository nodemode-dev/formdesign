import argparse
import hashlib
import importlib.metadata as md
import json
import os
import platform
import re
import sys
import sysconfig
from typing import Dict, List, Optional, Set, Tuple

sys.dont_write_bytecode = True

import notices_assets  # noqa: E402
import notices_crates  # noqa: E402
import notices_texts  # noqa: E402
import notices_wheels  # noqa: E402
from notices_render import RULE, Section, parse, render  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "THIRD-PARTY-NOTICES.txt")
REQUIREMENTS = ("backend/requirements.txt", "backend/requirements_macos.txt")
BUILD_REQUIREMENTS = ("backend/requirements_desktop.txt", "backend/requirements_desktop_macos.txt")
TARGETS = (
    {"sys_platform": "darwin", "platform_system": "Darwin", "os_name": "posix", "python_version": "3.12", "platform_machine": "arm64"},
    {"sys_platform": "darwin", "platform_system": "Darwin", "os_name": "posix", "python_version": "3.12", "platform_machine": "x86_64"},
    {"sys_platform": "linux", "platform_system": "Linux", "os_name": "posix", "python_version": "3.12", "platform_machine": "x86_64"},
    {"sys_platform": "win32", "platform_system": "Windows", "os_name": "nt", "python_version": "3.12", "platform_machine": "AMD64"},
)
LICENCE_NAME = re.compile(r"^(licen[cs]e|copying|notice|authors|copyright)", re.IGNORECASE)
LICENCE_DIR = re.compile(r"(^|/)licen[cs]es?/", re.IGNORECASE)
CODE_SUFFIXES = (".py", ".pyc", ".pyi", ".so", ".dylib", ".pyd", ".dll")
REQUIREMENT = re.compile(r"\s*([A-Za-z0-9._-]+)\s*(?:\[([^\]]*)\])?\s*(?:==\s*([^\s;#]+))?")
BOOTLOADER_NOTE = ("Only its bootloader ships: it starts the frozen engine, under the bootloader exception to the GPL that "
                   "COPYING.txt below states. Its build-time dependencies do not ship.")
CRATE_NOTES = {
    "no-files": "The published crate carries no licence file; its SPDX licence and repository are given above.",
    "missing": ("Its source was not available in the local cargo registry where this file was generated, so its "
                "licence files are not included; the SPDX licence and repository above are from crates.io."),
}
CRATE_EXTRA = {"hypher": "The hyphenation patterns it embeds keep their own licences; NOTICE.md lists them by language."}
Roots = Dict[str, Tuple[Optional[str], Tuple[str, ...]]]


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _requirements(files: Tuple[str, ...]) -> Roots:
    roots: Roots = {}
    for rel in files:
        with open(os.path.join(REPO, rel), encoding="utf-8") as handle:
            for line in handle:
                match = REQUIREMENT.match(line.split("#", 1)[0])
                if match and match.group(1):
                    extras = tuple(e.strip() for e in (match.group(2) or "").split(",") if e.strip())
                    roots[norm(match.group(1))] = (match.group(3), extras)
    return roots


def requirement_roots() -> Roots:
    return _requirements(REQUIREMENTS)


def build_roots() -> Roots:
    runtime = requirement_roots()
    return {name: spec for name, spec in _requirements(BUILD_REQUIREMENTS).items() if name not in runtime}


def _wanted(requirement: str, extras: Tuple[str, ...]) -> Optional[Tuple[str, Tuple[str, ...]]]:
    match = REQUIREMENT.match(requirement.partition(";")[0])
    if not match:
        return None
    marker = requirement.partition(";")[2].strip()
    if marker:
        try:
            from packaging.markers import Marker

            parsed = Marker(marker)
            if not any(parsed.evaluate({**target, "extra": extra}) for target in TARGETS for extra in (extras or ("",))):
                return None
        except ImportError:
            if "extra" in marker:
                return None
    wanted = tuple(e.strip() for e in (match.group(2) or "").split(",") if e.strip())
    return norm(match.group(1)), wanted


def _distribution(name: str, wheels: Optional[Dict[str, md.Distribution]], missing: Optional[Set[str]]) -> Optional[md.Distribution]:
    try:
        return md.distribution(name)
    except md.PackageNotFoundError:
        dist = (wheels or {}).get(name)
    if dist is None and missing is not None:
        missing.add(name)
    return dist


def python_closure(roots: Roots, missing: Optional[Set[str]] = None,
                   wheels: Optional[Dict[str, md.Distribution]] = None) -> Dict[str, md.Distribution]:
    found: Dict[str, md.Distribution] = {}
    queue = [(name, spec[1]) for name, spec in roots.items()]
    while queue:
        name, extras = queue.pop()
        if name in found:
            continue
        dist = _distribution(name, wheels, missing)
        if dist is None:
            continue
        found[name] = dist
        queue.extend(dep for dep in (_wanted(r, extras) for r in dist.requires or []) if dep and dep[0] not in found)
    return found


def _python_files(dist: md.Distribution) -> List[Tuple[str, str]]:
    picked, seen = [], set()
    for path in sorted(dist.files or [], key=str):
        text = str(path).replace("\\", "/")
        base = text.rsplit("/", 1)[-1]
        if text.endswith(CODE_SUFFIXES) or not (LICENCE_NAME.match(base) or LICENCE_DIR.search(text)):
            continue
        try:
            body = dist.locate_file(path).read_text(encoding="utf-8", errors="replace")
        except (OSError, KeyError):
            continue
        digest = hashlib.sha256(body.encode()).hexdigest()
        if digest not in seen:
            seen.add(digest)
            picked.append((text, body))
    return picked


def _python_licence(dist: md.Distribution) -> str:
    meta = dist.metadata
    for value in (meta.get("License-Expression"), meta.get("License")):
        if value and len(value) < 120 and "\n" not in value.strip():
            return value.strip()
    classifiers = [c.rsplit("::", 1)[-1].strip() for c in meta.get_all("Classifier") or [] if c.startswith("License ::")]
    return ", ".join(classifiers) or "see the licence text"


def _python_source(dist: md.Distribution) -> str:
    meta = dist.metadata
    urls = [u.split(",", 1)[-1].strip() for u in meta.get_all("Project-URL") or []]
    return meta.get("Home-page") or (urls[0] if urls else f"https://pypi.org/project/{meta['Name']}/")


def python_sections(closure: Dict[str, md.Distribution], note: str = "") -> List[Section]:
    sections = []
    for name, dist in sorted(closure.items()):
        files = _python_files(dist)
        said = note or ("" if files else "The distribution carries no licence file; its licence is given above.")
        sections.append(Section("python", name, dist.version, _python_licence(dist), _python_source(dist), files, said))
    return sections


def runtime_section() -> Section:
    path = os.path.join(sysconfig.get_paths()["stdlib"], "LICENSE.txt")
    files = [("LICENSE.txt", open(path, encoding="utf-8").read())] if os.path.isfile(path) else []
    note = "The interpreter frozen into the engine." + ("" if files else " Its LICENSE.txt was not available where this file was generated.")
    return Section("runtime", "python", platform.python_version(), "PSF-2.0", "https://www.python.org/", files, note)


def npm_production(lock_path: str) -> List[Tuple[str, dict]]:
    with open(lock_path, encoding="utf-8") as handle:
        packages = json.load(handle)["packages"]
    return sorted((path.split("node_modules/")[-1], meta) for path, meta in packages.items()
                  if path.startswith("node_modules/") and not meta.get("dev") and not meta.get("devOptional"))


def npm_sections() -> List[Section]:
    sections = []
    for name, meta in npm_production(os.path.join(REPO, "frontend", "package-lock.json")):
        folder = os.path.join(REPO, "frontend", "node_modules", name)
        files = []
        if os.path.isdir(folder):
            for base in sorted(os.listdir(folder)):
                if LICENCE_NAME.match(base) and os.path.isfile(os.path.join(folder, base)):
                    files.append((base, open(os.path.join(folder, base), encoding="utf-8", errors="replace").read()))
        note = "" if files else "Its licence file was not available where this file was generated (run npm ci first)."
        sections.append(Section("npm", name, meta["version"], meta.get("license", "unknown here"),
                                meta.get("resolved", f"https://www.npmjs.com/package/{name}"), files, note))
    return sections


def crate_sections(offline: bool, registry_only: bool) -> List[Section]:
    metadata = notices_crates.cargo_metadata(REPO, offline, registry_only)
    sections = []
    for crate in notices_crates.locked_crates(REPO):
        info = notices_crates.describe(crate, metadata)
        files, said = info["files"], CRATE_NOTES.get(info["state"], "")
        vendored = None if files else notices_texts.lookup(REPO, "crate", *crate)
        if vendored:
            files, said = vendored
        note = " ".join(n for n in (said, CRATE_EXTRA.get(crate[0], "")) if n)
        sections.append(Section("crate", crate[0], crate[1], info["licence"], info["source"], files, note))
    return sections


def asset_sections() -> List[Section]:
    return [Section(*item) for item in notices_assets.sections(REPO)]


def _previous() -> List[Section]:
    if not os.path.isfile(OUT):
        return []
    with open(OUT, encoding="utf-8") as handle:
        return parse(handle.read())


def generate(offline: bool, registry_only: bool, wheel_dir: Optional[str]) -> List[Section]:
    wheels = notices_wheels.load(wheel_dir)
    missing: Set[str] = set()
    closure = python_closure(requirement_roots(), missing, wheels)
    build = {name: dist for name in build_roots() if (dist := _distribution(name, wheels, missing))}
    shipped = set(closure) | set(build)
    kept = [s for s in _previous() if s.kind == "python" and s.name not in shipped]
    for name in sorted(missing - {s.name for s in kept}):
        print(f"required on some platform but not installed here or given as a wheel: {name}", file=sys.stderr)
    for section in kept:
        print(f"kept from the previous file (not installed here): {section.name} {section.version}", file=sys.stderr)
    return [runtime_section(), *python_sections(closure), *python_sections(build, BOOTLOADER_NOTE), *kept,
            *npm_sections(), *crate_sections(offline, registry_only), *asset_sections()]


def check() -> List[str]:
    if not os.path.isfile(OUT):
        return [f"{os.path.relpath(OUT, REPO)} is missing"]
    listed = {(s.kind, s.name, s.version) for s in _previous()}
    python = {name: version for kind, name, version in listed if kind == "python"}
    problems: List[str] = []
    roots = requirement_roots()
    for name, (pin, _extras) in {**roots, **build_roots()}.items():
        if pin and python.get(name) != pin:
            problems.append(f"python {name} {pin} is pinned but the notices list {python.get(name)}")
    for name, dist in python_closure(roots).items():
        if name not in python:
            problems.append(f"python {name} {dist.version} ships but has no notice")
    problems += _compare("npm", {(n, m["version"]) for n, m in npm_production(os.path.join(REPO, "frontend", "package-lock.json"))}, listed)
    crates = set(notices_crates.locked_crates(REPO))
    problems += _compare("crate", crates, listed)
    problems += _vendored_problems(crates)
    assets = notices_assets.expected(REPO)
    for kind in ("font", "data", "library"):
        problems += _compare(kind, {(n, v) for k, n, v in assets if k == kind}, listed)
    if not any(kind == "runtime" for kind, _name, _version in listed):
        problems.append("the Python runtime has no notice")
    return problems


def _vendored_problems(crates: Set[Tuple[str, str]]) -> List[str]:
    bare = {(s.name, s.version) for s in _previous() if s.kind == "crate" and not s.files}
    vendored = notices_texts.vendored(REPO, "crate")
    return ([f"crate {n} {v} has a vendored licence text in {notices_texts.FOLDER}/ but no longer ships" for n, v in sorted(vendored - crates)]
            + [f"crate {n} {v} has a vendored licence text but its notice carries none (regenerate the notices)"
               for n, v in sorted(vendored & bare)])


def _compare(kind: str, expected: Set[Tuple[str, str]], listed: Set[Tuple[str, str, str]]) -> List[str]:
    have = {(name, version) for k, name, version in listed if k == kind}
    return ([f"{kind} {n} {v} ships but has no notice" for n, v in sorted(expected - have)]
            + [f"{kind} {n} {v} has a notice but no longer ships" for n, v in sorted(have - expected)])


def main() -> int:
    parser = argparse.ArgumentParser(description="Write or check THIRD-PARTY-NOTICES.txt")
    parser.add_argument("--check", action="store_true", help="fail when the file does not cover what ships")
    parser.add_argument("--offline", action="store_true", help="pass --offline to cargo metadata")
    parser.add_argument("--registry-only", action="store_true", help="read each crate's manifest from the cargo registry instead of running cargo metadata")
    parser.add_argument("--wheels", help="a folder of wheels for packages that ship only on another platform")
    args = parser.parse_args()
    if args.check:
        problems = check()
        print("\n".join(problems) or "third-party notices cover everything that ships")
        return 1 if problems else 0
    text = render(generate(args.offline, args.registry_only, args.wheels))
    with open(OUT, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    print(f"wrote {os.path.relpath(OUT, REPO)} ({len(text) // 1024} KiB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
