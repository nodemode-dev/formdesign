import importlib.metadata as md
import os
import re
import zipfile
from typing import Dict, Optional


class WheelDistribution(md.Distribution):
    def __init__(self, path: str) -> None:
        self._zip = zipfile.ZipFile(path)
        tops = {name.split("/", 1)[0] for name in self._zip.namelist()}
        self._info = next(top for top in sorted(tops) if top.endswith(".dist-info"))

    def read_text(self, filename) -> Optional[str]:
        try:
            return self._zip.read(f"{self._info}/{filename}").decode("utf-8")
        except KeyError:
            return None

    def locate_file(self, path) -> zipfile.Path:
        return zipfile.Path(self._zip, at=str(path))


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def load(folder: Optional[str]) -> Dict[str, md.Distribution]:
    if not folder:
        return {}
    found: Dict[str, md.Distribution] = {}
    for base in sorted(os.listdir(folder)):
        if base.endswith(".whl"):
            dist = WheelDistribution(os.path.join(folder, base))
            found.setdefault(norm(dist.metadata["Name"]), dist)
    return found
