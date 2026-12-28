"""Hands a file, a folder or a web address to the system's program for it. On Windows that program is started outside
the job that holds the engine, so quitting FormDesign does not end it."""

import os
import subprocess
import sys

BREAKAWAY = 0x01000000


def open_outside(target: str) -> None:
    quiet = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if os.name == "nt":
        quoted = target.replace('"', "%22")
        command = f'explorer "{quoted}"'
        try:
            subprocess.Popen(command, creationflags=BREAKAWAY, **quiet)  # noqa: S603
        except OSError:
            subprocess.Popen(command, **quiet)  # noqa: S603
        return
    tool = "open" if sys.platform == "darwin" else "xdg-open"
    subprocess.Popen([tool, target], start_new_session=True, **quiet)  # noqa: S603
