"""Vendored licence texts for packages whose published copy carries no licence file.

Each package has a folder licence-texts/<kind>/<name>-<version>/ holding the
licence files fetched from its upstream repository (or reconstructed from the
SPDX standard text when none exists upstream) and a SOURCE.txt that says where
each file came from.
"""

import os
import re
from typing import List, Optional, Set, Tuple

FOLDER = "licence-texts"
SOURCE = "SOURCE.txt"
FILE_LINE = re.compile(r"^\s+(\S[^:]*): (https?://\S+)$")
ENTRY = re.compile(r"^(.+?)-(\d+\.\d+\.\d+\S*)$")
RECONSTRUCTED = re.compile(r"^reconstructed from SPDX (.+?), holders from (.+)$")
Files = List[Tuple[str, str]]


def _folder(repo: str, kind: str, name: str, version: str) -> str:
    return os.path.join(repo, FOLDER, kind, f"{name}-{version}")


def vendored(repo: str, kind: str) -> Set[Tuple[str, str]]:
    base = os.path.join(repo, FOLDER, kind)
    if not os.path.isdir(base):
        return set()
    found = set()
    for entry in os.listdir(base):
        match = ENTRY.match(entry)
        if match and os.path.isfile(os.path.join(base, entry, SOURCE)):
            found.add((match.group(1), match.group(2)))
    return found


def _read(path: str) -> str:
    with open(path, encoding="utf-8", errors="replace") as handle:
        return handle.read()


def _note(source: str) -> str:
    lines = source.splitlines()
    urls = [m.group(2) for m in (FILE_LINE.match(line) for line in lines) if m]
    rebuilt = RECONSTRUCTED.match(lines[0]) if lines else None
    if rebuilt:
        return (f"No licence file exists in the published package or upstream; the text below is reconstructed from "
                f"the SPDX {rebuilt.group(1)} text ({', '.join(urls)}), with the copyright holders from {rebuilt.group(2)}.")
    said = "the text below is the upstream file" if len(urls) == 1 else "the texts below are the upstream files"
    return f"The published package carries no licence file; {said} {', '.join(urls)}."


def lookup(repo: str, kind: str, name: str, version: str) -> Optional[Tuple[Files, str]]:
    """Return the vendored licence files and a note naming their source, or None when none are vendored."""
    folder = _folder(repo, kind, name, version)
    source = os.path.join(folder, SOURCE)
    if not os.path.isfile(source):
        return None
    files = [(entry, _read(os.path.join(folder, entry))) for entry in sorted(os.listdir(folder))
             if entry != SOURCE and os.path.isfile(os.path.join(folder, entry))]
    if not files:
        raise ValueError(f"{os.path.relpath(folder, repo)} has a {SOURCE} but no licence file")
    return files, _note(_read(source))
