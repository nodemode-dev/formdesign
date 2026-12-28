import asyncio
import os
import secrets
import shutil
import signal
import struct
import subprocess
import sys
import threading
from dataclasses import dataclass, field
from pathlib import Path

from app.core import config

MAX_SESSIONS = 12
SCROLLBACK = 256 * 1024
ANDROID_NOTE = ("Terminals and agent programs inside FormDesign are desktop only. On Android, start Claude Code, Codex, OpenCode or "
                "Grok Build in Termux from the dock's Termux agents tab, or use a provider in the Assistant tab.")

PRESETS = [
    {"id": "shell", "label": "Shell", "cmd": None},
    {"id": "claude", "label": "Claude Code", "cmd": "claude", "install": "npm install -g @anthropic-ai/claude-code"},
    {"id": "codex", "label": "Codex", "cmd": "codex", "install": "npm install -g @openai/codex"},
    {"id": "cursor", "label": "Cursor CLI", "cmd": "cursor-agent", "install": "curl https://cursor.com/install -fsS | bash"},
    {"id": "antigravity", "label": "Antigravity", "cmd": "agy", "install": "curl -fsSL https://antigravity.google/cli/install.sh | bash"},
    {"id": "grok", "label": "Grok Build", "cmd": "grok", "install": "curl -fsSL https://x.ai/cli/install.sh | bash"},
    {"id": "opencode", "label": "OpenCode", "cmd": "opencode", "install": "curl -fsSL https://opencode.ai/install | bash"},
    {"id": "ollama", "label": "Ollama", "cmd": "ollama", "install": "curl -fsSL https://ollama.com/install.sh | sh"},
]


def workdir() -> Path:
    root = config.REPO_ROOT
    if not config.FROZEN and (root / "formdesign").exists():
        return root
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    return config.DATA_DIR


def shell_argv() -> list[str]:
    if sys.platform == "win32":
        comspec = os.environ.get("COMSPEC", "")
        if comspec and os.path.isfile(comspec):
            return [comspec]
        return [shutil.which("powershell.exe") or shutil.which("pwsh.exe") or "cmd.exe"]
    sh = os.environ.get("SHELL") or shutil.which("bash") or "/bin/sh"
    return [sh, "-l"] if Path(sh).name in ("bash", "zsh") else [sh]


def presets() -> list[dict]:
    out = []
    for p in PRESETS:
        if p["cmd"] is None:
            found = True
        else:
            from app.services import agent_programs
            found = bool(agent_programs.status()[p["id"]]["installed"])
        out.append({"id": p["id"], "label": p["label"], "available": found, "install": None if found else p.get("install")})
    return out


def found_again() -> None:
    from app.services import agent_lookup, agent_programs, claude_code
    agent_lookup.forget()
    agent_programs._cache["value"] = None
    claude_code._cache["value"] = None


def environment() -> dict[str, str]:
    env = dict(os.environ)
    root = str(workdir())
    env["TERM"] = "xterm-256color"
    env["COLORTERM"] = "truecolor"
    env["FORMDESIGN_ENGINE_URL"] = f"http://{config.HOST}:{config.PORT}"
    env["FORMDESIGN_TERMINAL"] = "1"
    if not config.FROZEN:
        env["PATH"] = root + os.pathsep + env.get("PATH", "")
    elif sys.platform != "win32":
        for name in ("LD_LIBRARY_PATH", "DYLD_LIBRARY_PATH"):
            kept = env.get(name + "_ORIG")
            if kept is None:
                env.pop(name, None)
            else:
                env[name] = kept
    return env


@dataclass
class Session:
    id: str
    preset: str
    proc: object
    fd: int = -1
    win: object = None
    buffer: bytearray = field(default_factory=bytearray)
    out: bytearray = field(default_factory=bytearray)
    listeners: set = field(default_factory=set)
    exited: int | None = None
    title: str = ""
    argv: list = field(default_factory=list)
    cwd: str = ""
    env: dict = field(default_factory=dict)
    cols: int = 100
    rows: int = 30
    gen: int = 0
    on_close: list = field(default_factory=list)
    on_exit: list = field(default_factory=list)
    typed: set = field(default_factory=set)
    notice: bytes = b""

    @property
    def alive(self) -> bool:
        return self.exited is None

    def replay(self, typed: bool = False) -> bytes:
        return bytes(self.buffer) if typed else bytes(self.buffer) + self.notice

    def tell(self, message: dict) -> None:
        for q in list(self.typed):
            q.put_nowait(message)

    def write(self, data: bytes) -> None:
        if self.exited is not None:
            return
        if self.win is not None:
            self.win.write(data.decode("utf-8", "replace"))
        else:
            self.out.extend(data)
            self._flush()

    def _flush(self) -> None:
        fd = self.fd
        while self.out and fd >= 0:
            try:
                n = os.write(fd, self.out)
            except BlockingIOError:
                break
            except OSError:
                self.out.clear()
                break
            del self.out[:n]
        if fd < 0:
            return
        if self.out:
            asyncio.get_running_loop().add_writer(fd, self._flush)
        else:
            asyncio.get_running_loop().remove_writer(fd)

    def drop_pending(self) -> None:
        self.out.clear()
        if self.fd >= 0:
            try:
                asyncio.get_running_loop().remove_writer(self.fd)
            except (RuntimeError, ValueError):
                pass

    def resize(self, cols: int, rows: int) -> None:
        cols, rows = max(2, min(500, cols)), max(1, min(300, rows))
        self.cols, self.rows = cols, rows
        if self.win is not None:
            self.win.setwinsize(rows, cols)
            return
        import fcntl
        import termios
        fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))

    def feed(self, data: bytes) -> None:
        self.buffer.extend(data)
        if len(self.buffer) > SCROLLBACK:
            del self.buffer[: len(self.buffer) - SCROLLBACK]
        for q in list(self.listeners):
            q.put_nowait(data)


class Terminals:
    def __init__(self) -> None:
        self.sessions: dict[str, Session] = {}

    def list(self) -> list[dict]:
        return [{"id": s.id, "preset": s.preset, "title": s.title, "alive": s.alive, "exited": s.exited} for s in self.sessions.values()]

    def live(self, preset: str) -> Session | None:
        return next((s for s in self.sessions.values() if s.preset == preset and s.alive), None)

    async def reuse(self, preset: str, prompt: str | None) -> Session | None:
        s = self.live(preset)
        if s is not None and prompt:
            await self.paste(s, prompt)
        return s

    async def create(self, preset: str, cols: int, rows: int, prompt: str | None = None, resume: str | None = None) -> Session:
        if config.ANDROID:
            raise ValueError(ANDROID_NOTE)
        if len(self.sessions) >= MAX_SESSIONS:
            raise ValueError(f"at most {MAX_SESSIONS} terminals can be open")
        spec = next((p for p in PRESETS if p["id"] == preset), None)
        if spec is None:
            raise ValueError(f"unknown preset `{preset}`")
        env, cwd = environment(), str(workdir())
        title = spec["label"]
        token, later = "", None
        if spec["cmd"] is None:
            from app.services import agent_lookup
            env = agent_lookup.shell_env(env)
            argv = shell_argv()
            title = "Terminal"
        elif preset == "claude":
            title = "Claude Code (from Chat)" if resume else "Claude Code"
            from app.services import claude_code
            found = await asyncio.to_thread(claude_code.info, True)
            if not found["installed"]:
                raise ValueError(found["said"])
            try:
                cwd = str(claude_code.workdir())
            except claude_code.ClaudeError as exc:
                raise ValueError(str(exc)) from None
            try:
                token, mcp_file = claude_code.issue()
            except claude_code.ClaudeError as exc:
                raise ValueError(str(exc)) from None
            try:
                argv, later = claude_code.launch(found["path"], mcp_file, token, Path(cwd), prompt or claude_code.prefs().get("claudeFirstMessage") or None, resume)
            except OSError as exc:
                claude_code.revoke(token)
                raise ValueError(str(exc)) from None
            env = claude_code.child_env(found["path"])
        else:
            from app.services import agent_programs
            try:
                argv, env, cwd, token = await asyncio.to_thread(agent_programs.launch, preset)
            except agent_programs.ProgramError as exc:
                raise ValueError(str(exc)) from None
        sid = secrets.token_hex(6)
        s = Session(sid, preset, None, title=title, argv=argv, cwd=cwd, env=env, cols=max(2, min(500, cols)), rows=max(1, min(300, rows)))
        if token:
            from app.services import claude_code
            s.on_close.append(lambda: claude_code.revoke(token))
        from app.services import agent_programs
        if preset in agent_programs.OWN_FOLDER:
            s.on_close.append(lambda: agent_programs.remove_tab_entry(Path(cwd), token, preset))
        try:
            self._start(s, asyncio.get_running_loop())
        except OSError as e:
            for done in s.on_close:
                done()
            raise ValueError(f"{title} cannot start in {cwd}: {e.strerror or e}") from None
        self.sessions[sid] = s
        if later:
            asyncio.get_running_loop().create_task(self.type_when_ready(s, later))
        return s

    async def install(self, kind: str, cols: int, rows: int) -> Session:
        from app.services import agent_lookup
        if config.ANDROID:
            raise ValueError(ANDROID_NOTE)
        if kind not in agent_lookup.PROGRAMS:
            raise KeyError(kind)
        name = agent_lookup.PROGRAMS[kind]["title"]
        env = agent_lookup.shell_env(environment())
        argv = agent_lookup.install_argv(kind, env)
        if not argv:
            raise LookupError(f"FormDesign has no install command for {name} on this computer")
        if len(self.sessions) >= MAX_SESSIONS:
            raise ValueError(f"at most {MAX_SESSIONS} terminals can be open")
        s = Session(secrets.token_hex(6), "shell", None, title=f"Install {name}", argv=argv, cwd=str(workdir()), env=env,
                    cols=max(2, min(500, cols)), rows=max(1, min(300, rows)))
        s.on_exit.append(found_again)
        s.feed(f"{agent_lookup.install(kind)}\r\n".encode("utf-8"))
        try:
            self._start(s, asyncio.get_running_loop())
        except OSError as e:
            raise ValueError(f"{s.title} cannot start in {s.cwd}: {e.strerror or e}") from None
        self.sessions[s.id] = s
        return s

    async def type_when_ready(self, s: Session, text: str, limit: float = 45.0) -> None:
        gen, waited, still, seen = s.gen, 0.0, 0.0, b""
        while s.alive and s.gen == gen and waited < limit:
            await asyncio.sleep(0.3)
            waited += 0.3
            now = bytes(s.buffer[-2000:])
            still = still + 0.3 if now and now == seen else 0.0
            seen = now
            if still >= 1.5:
                await self.paste(s, text)
                return

    async def paste(self, s: Session, text: str) -> None:
        from app.services import claude_code
        s.write((claude_code.PASTE[0] + text + claude_code.PASTE[1]).encode("utf-8"))
        await asyncio.sleep(0.05)
        s.write(b"\r")

    def _start(self, s: Session, loop: asyncio.AbstractEventLoop) -> None:
        if sys.platform == "win32":
            from winpty import PtyProcess
            proc = PtyProcess.spawn(s.argv, cwd=s.cwd, env=s.env, dimensions=(s.rows, s.cols))
            s.proc, s.win = proc, proc
            threading.Thread(target=self._pump_win, args=(s, loop, s.gen), daemon=True).start()
            return
        import pty
        master, slave = pty.openpty()
        s.fd = master
        s.resize(s.cols, s.rows)
        try:
            proc = subprocess.Popen(s.argv, stdin=slave, stdout=slave, stderr=slave, cwd=s.cwd, env=s.env,
                                    start_new_session=True, close_fds=True)
        except OSError:
            os.close(slave)
            os.close(master)
            s.fd = -1
            raise
        os.close(slave)
        s.proc = proc
        os.set_blocking(master, False)
        loop.add_reader(master, self._on_readable, s, loop)

    async def restart(self, sid: str) -> Session:
        s = self.sessions.get(sid)
        if s is None:
            raise KeyError(sid)
        loop = asyncio.get_running_loop()
        s.gen += 1
        old, was_alive = s.proc, s.exited is None
        if s.fd >= 0:
            s.drop_pending()
            try:
                loop.remove_reader(s.fd)
            except (RuntimeError, ValueError):
                pass
            try:
                os.close(s.fd)
            except OSError:
                pass
            s.fd = -1
        if was_alive:
            try:
                if s.win is not None:
                    s.win.terminate(force=True)
                else:
                    os.killpg(old.pid, signal.SIGKILL)
                    await loop.run_in_executor(None, lambda: old.wait(timeout=3))
            except (OSError, ProcessLookupError, subprocess.TimeoutExpired):
                pass
            if self.sessions.get(sid) is not s:
                raise KeyError(sid)
        s.exited, s.win = None, None
        s.buffer.clear()
        s.notice = b""
        try:
            Path(s.cwd).mkdir(parents=True, exist_ok=True)
            self._start(s, loop)
        except OSError as e:
            self._exit(s, 1)
            raise ValueError(f"{s.title} cannot start in {s.cwd}: {e.strerror or e}") from None
        s.feed(b"\x1bc")
        s.tell({"type": "hello", "alive": True, "kind": s.preset})
        return s

    def _on_readable(self, s: Session, loop: asyncio.AbstractEventLoop) -> None:
        try:
            data = os.read(s.fd, 65536)
        except BlockingIOError:
            return
        except OSError:
            data = b""
        if data:
            s.feed(data)
            return
        loop.remove_reader(s.fd)
        self._exit(s, s.proc.wait())

    def _pump_win(self, s: Session, loop: asyncio.AbstractEventLoop, gen: int) -> None:
        win = s.win
        while True:
            try:
                text = win.read(65536)
            except EOFError:
                break
            if s.gen != gen:
                return
            if text:
                loop.call_soon_threadsafe(s.feed, text.encode("utf-8"))
        if s.gen == gen:
            loop.call_soon_threadsafe(self._exit, s, win.exitstatus or 0, gen)

    def _exit(self, s: Session, code: int, gen: int | None = None) -> None:
        if s.exited is not None or (gen is not None and gen != s.gen):
            return
        s.exited = code
        for done in s.on_exit:
            done()
        line = "Claude Code exited" if s.preset == "claude" else f"Process exited with code {code}"
        s.notice = f"\r\n[{line} · Restart runs it again]\r\n".encode()
        for q in list(s.listeners):
            q.put_nowait({"type": "exit", "code": code} if q in s.typed else s.notice)
        s.drop_pending()
        if s.fd >= 0:
            try:
                os.close(s.fd)
            except OSError:
                pass
            s.fd = -1

    def close(self, sid: str) -> None:
        s = self.sessions.pop(sid, None)
        if not s:
            return
        for done in s.on_close:
            done()
        if s.exited is None:
            try:
                if s.win is not None:
                    s.win.terminate(force=True)
                else:
                    os.killpg(s.proc.pid, signal.SIGHUP)
            except (OSError, ProcessLookupError):
                pass
        if s.fd >= 0:
            s.drop_pending()
            try:
                asyncio.get_running_loop().remove_reader(s.fd)
            except (RuntimeError, ValueError):
                pass
            try:
                os.close(s.fd)
            except OSError:
                pass

    def close_all(self) -> None:
        for sid in list(self.sessions):
            self.close(sid)


terminals = Terminals()
