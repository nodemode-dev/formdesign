import os
import shutil
import stat
import tempfile
import sys
from contextvars import ContextVar
from dataclasses import dataclass
from pathlib import Path

from app.core import config

SETTING = "agentFolders"
AGENT_FOLDER = "Agent"
NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
CLOEXEC = getattr(os, "O_CLOEXEC", 0)
UNKNOWN = -1


@dataclass(frozen=True)
class Gate:
    folders: tuple[Path, ...]
    approved: tuple[tuple[str, int, int], ...] = ()


_GATE: ContextVar[Gate | None] = ContextVar("agent_read_gate", default=None)


class OutsideAgentFolders(PermissionError):
    pass


def agent_dir() -> Path:
    folder = config.DATA_DIR / AGENT_FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    if os.name != "nt":
        os.chmod(folder, 0o700)
    return folder


def granted() -> list[Path]:
    from app.services import agents

    named = [Path(x).expanduser() for x in agents.folders()]
    return [agent_dir(), config.EXPORTS_DIR, *[p for p in named if p.is_absolute()]]


def real(path) -> Path:
    return Path(os.path.realpath(path))


def inside(path: Path, folders: list[Path] | None = None) -> bool:
    target = real(path)
    for folder in folders if folders is not None else granted():
        try:
            target.relative_to(real(folder))
            return True
        except ValueError:
            continue
    return False


def outside(paths: list[Path]) -> list[Path]:
    folders = granted()
    return [p for p in paths if not inside(p, folders)]


def identity(path) -> tuple[str, int, int]:
    target = real(path)
    try:
        st = os.stat(target)
    except OSError:
        return str(target), UNKNOWN, UNKNOWN
    return str(target), st.st_dev, st.st_ino


def approve(paths: list[Path]) -> tuple[tuple[str, int, int], ...]:
    return tuple(identity(p) for p in paths)


def gate(folders: list[Path], approved: tuple[tuple[str, int, int], ...] = ()):
    return _GATE.set(Gate(tuple(real(f) for f in folders), tuple(approved)))


def gate_with(g: Gate):
    return _GATE.set(g)


def current() -> Gate | None:
    return _GATE.get()


F_GETPATH = 50
MAXPATHLEN = 1024


def fd_path(fd: int) -> Path | None:
    if sys.platform == "darwin":
        import fcntl

        try:
            raw = fcntl.fcntl(fd, F_GETPATH, b"\0" * MAXPATHLEN)
        except OSError:
            return None
        return Path(os.fsdecode(raw.split(b"\0", 1)[0]))
    if sys.platform.startswith("linux"):
        try:
            return Path(os.readlink(f"/proc/self/fd/{fd}"))
        except OSError:
            return None
    return None


def ungate(token) -> None:
    _GATE.reset(token)


def active() -> bool:
    return _GATE.get() is not None


def _refused(path, why: str = "") -> OutsideAgentFolders:
    return OutsideAgentFolders(why or f"{path} is outside the folders agents may use. Put the file in FormDesign's Agent folder (Window > Agent Connect lists it), or ask the person to add its folder there.")


def _same(st: os.stat_result | None, dev: int, ino: int) -> bool:
    return dev == UNKNOWN or (st is not None and (st.st_dev, st.st_ino) == (dev, ino))


def _approved(target: Path, st: os.stat_result | None, g: Gate) -> bool:
    for path, dev, ino in g.approved:
        if str(target) == path:
            return _same(st, dev, ino)
        try:
            target.relative_to(path)
        except ValueError:
            continue
        try:
            folder = os.stat(path)
        except OSError:
            return False
        if stat.S_ISDIR(folder.st_mode) and _same(folder, dev, ino):
            return True
    return False


def _allowed(target: Path, st: os.stat_result | None, g: Gate) -> bool:
    return inside(target, list(g.folders)) or _approved(target, st, g)


def check(path) -> Path:
    g = _GATE.get()
    if g is None:
        return Path(path)
    target = real(path)
    try:
        st = os.stat(target)
    except OSError:
        st = None
    if not _allowed(target, st, g):
        raise _refused(path)
    return target


def read_bytes(path) -> bytes:
    g = _GATE.get()
    if g is None:
        return Path(path).read_bytes()
    target = check(path)
    fd = os.open(target, os.O_RDONLY | NOFOLLOW | CLOEXEC)
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise _refused(path, f"{path} is not a regular file.")
        if st.st_nlink > 1:
            raise _refused(path, f"{path} has other names (a hard link), so FormDesign cannot tell where it really lives; agents may not read it. Copy it into FormDesign's Agent folder instead.")
        try:
            now = os.lstat(target)
        except OSError:
            now = None
        if real(path) != target or now is None or (now.st_dev, now.st_ino) != (st.st_dev, st.st_ino) or not _allowed(target, st, g):
            raise _refused(path, f"{path} changed while FormDesign was reading it; agents may not read it now.")
        opened = fd_path(fd)
        if opened is not None and not _allowed(opened, st, g):
            raise _refused(path, f"{path} changed while FormDesign was reading it; agents may not read it now.")
        chunks = []
        while True:
            chunk = os.read(fd, 1 << 20)
            if not chunk:
                break
            chunks.append(chunk)
        return b"".join(chunks)
    finally:
        os.close(fd)


def check_write(path, overwrite: bool) -> Path:
    target = check(path)
    if not active():
        return Path(path)
    if os.path.islink(path) or os.path.islink(target):
        raise _refused(path, f"{path} is a link; FormDesign does not write through a link for an agent. Give the real path.")
    if overwrite:
        try:
            st = os.lstat(target)
        except OSError:
            return target
        if stat.S_ISREG(st.st_mode) and st.st_nlink > 1:
            raise _refused(path, f"{path} has other names (a hard link); FormDesign does not replace it for an agent.")
    return target


COPIES: ContextVar[list[Path] | None] = ContextVar("agent_read_copies", default=None)


def private_copy(path) -> Path:
    if _GATE.get() is None:
        return Path(path)
    folder = Path(tempfile.mkdtemp(prefix="agent-read-", dir=str(_copies_root())))
    try:
        target = copy_into(path, folder)
    except BaseException:
        shutil.rmtree(folder, ignore_errors=True)
        raise
    held = COPIES.get()
    if held is not None:
        held.append(folder)
    return target


def _copies_root() -> Path:
    root = config.CACHE_DIR / "agent-reads"
    root.mkdir(parents=True, exist_ok=True)
    if os.name != "nt":
        os.chmod(root, 0o700)
    return root


def hold_copies():
    return COPIES.set([])


def drop_copies(token) -> None:
    held = COPIES.get() or []
    COPIES.reset(token)
    for folder in held:
        shutil.rmtree(folder, ignore_errors=True)


def copy_into(path, folder: Path) -> Path:
    data = read_bytes(path)
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    stem, suffix = real(path).stem, real(path).suffix
    for n in range(1, 10_000):
        target = folder / (f"{stem}{suffix}" if n == 1 else f"{stem} ({n}){suffix}")
        try:
            fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | NOFOLLOW | CLOEXEC, 0o600)
        except FileExistsError:
            continue
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        return target
    raise _refused(path, f"{path} could not be copied for reading.")


def allowed(path) -> bool:
    try:
        check(path)
    except OutsideAgentFolders:
        return False
    return True
