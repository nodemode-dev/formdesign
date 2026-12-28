import json
import os
import re
from typing import List, Set, Tuple

FONTSOURCE = "node_modules/@fontsource/"
FULL_FONTS = "assets/fonts/full"
FULL_COMMIT = "e7db6ca603fd"
FULL_SOURCE = "https://github.com/google/fonts/tree/e7db6ca603fd4862010383ff17ffd6cc4ffac1c0"
CORE_FONTS = "native/formdesign-core/fonts"
CORE_SOURCES = {"Inter": "https://github.com/rsms/inter", "JetBrainsMono": "https://github.com/JetBrains/JetBrainsMono",
                "SourceSans3": "https://github.com/adobe-fonts/source-sans", "SourceSerif4": "https://github.com/adobe-fonts/source-serif"}
DICTIONARY = "native/formdesign-core/dict/en_US.COPYRIGHT.txt"
ICC_NOTE = ("CGATS001Compat-v2-micro.icc from the Compact ICC Profiles collection, frozen into the engine. CC0-1.0 asks for "
            "no notice; it is listed so the file says where the profile came from.")
LIBRARY_PIN = "frontend/formvector.json"
LIBRARY_NOTE = ("Fetched by setup/formvector.py, checked against the sha256 in frontend/formvector.json, unpacked into "
                "frontend/vendor/formvector and built into the window; the archive's own THIRD-PARTY-NOTICES lists the works it carries.")
SKIP = {"inter", "jetbrains-mono"}
BUNDLED = "bundled"
Item = Tuple[str, str, str, str, List[Tuple[str, str]], str]


def _read(path: str) -> str:
    with open(path, encoding="utf-8", errors="replace") as handle:
        return handle.read()


def template_fonts(repo: str) -> List[Tuple[str, dict]]:
    with open(os.path.join(repo, "frontend", "package-lock.json"), encoding="utf-8") as handle:
        packages = json.load(handle)["packages"]
    full = set(_full_folders(repo))
    picked = []
    for path, meta in packages.items():
        if not path.startswith(FONTSOURCE) or path.count("node_modules/") != 1:
            continue
        slug = path[len(FONTSOURCE):]
        if slug not in SKIP and slug.replace("-", "") not in full:
            picked.append((f"@fontsource/{slug}", meta))
    return sorted(picked)


def _full_folders(repo: str) -> List[str]:
    folder = os.path.join(repo, FULL_FONTS)
    return sorted(name for name in os.listdir(folder) if os.path.isfile(os.path.join(folder, name, "OFL.txt"))) if os.path.isdir(folder) else []


def _core_fonts(repo: str) -> List[str]:
    folder = os.path.join(repo, CORE_FONTS)
    return sorted(m.group(1) for name in os.listdir(folder) if (m := re.match(r"OFL-(.+)\.txt$", name)))


def _library(repo: str) -> dict:
    return json.loads(_read(os.path.join(repo, LIBRARY_PIN)))


def expected(repo: str) -> Set[Tuple[str, str, str]]:
    pin = _library(repo)
    found: Set[Tuple[str, str, str]] = {("library", pin["library"], pin["version"])}
    found |= {("font", name, meta["version"]) for name, meta in template_fonts(repo)}
    found |= {("font", folder, FULL_COMMIT) for folder in _full_folders(repo)}
    found |= {("font", name, BUNDLED) for name in _core_fonts(repo)}
    return found | {("data", "en_US-dictionary", BUNDLED), ("data", "CGATS001Compat-v2-micro", BUNDLED)}


def sections(repo: str) -> List[Item]:
    pin = _library(repo)
    items: List[Item] = [("library", pin["library"], pin["version"], pin["licence"],
                          f"https://github.com/{pin['source']['repository']}/releases/tag/{pin['tag']}",
                          [("LICENSE", _read(os.path.join(repo, "LICENSE")))], LIBRARY_NOTE)]
    for name, meta in template_fonts(repo):
        lic = os.path.join(repo, "frontend", "node_modules", name, "LICENSE")
        files = [("LICENSE", _read(lic))] if os.path.isfile(lic) else []
        note = "A face of the template font library, converted into the engine's fonts folder by setup/fonts.py."
        if not files:
            note += " Its licence file was not available where this file was generated (run npm ci first)."
        items.append(("font", name, meta["version"], meta.get("license", "OFL-1.1"), meta.get("resolved", ""), files, note))
    for folder in _full_folders(repo):
        files = [("OFL.txt", _read(os.path.join(repo, FULL_FONTS, folder, "OFL.txt")))]
        items.append(("font", folder, FULL_COMMIT, "OFL-1.1", FULL_SOURCE, files, "A full family of the template font library, copied unmodified."))
    for name in _core_fonts(repo):
        files = [(f"OFL-{name}.txt", _read(os.path.join(repo, CORE_FONTS, f"OFL-{name}.txt")))]
        items.append(("font", name, BUNDLED, "OFL-1.1", CORE_SOURCES.get(name, ""), files, "Embedded in the layout core, formdesign-core."))
    items.append(("data", "en_US-dictionary", BUNDLED, "SCOWL", "http://wordlist.aspell.net/",
                  [("en_US.COPYRIGHT.txt", _read(os.path.join(repo, DICTIONARY)))],
                  "The US English Hunspell dictionary embedded in the layout core."))
    items.append(("data", "CGATS001Compat-v2-micro", BUNDLED, "CC0-1.0", "https://github.com/saucecontrol/Compact-ICC-Profiles", [], ICC_NOTE))
    return items
