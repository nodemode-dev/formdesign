import asyncio
import json
import logging
import os
from contextlib import asynccontextmanager, contextmanager, suppress
from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import Any, Callable

from app.core import config

log = logging.getLogger("formdesign.core")

# The agent turn the running MCP tool belongs to (set by routers/mcp.call_tool). Requests that change the document
# carry it as `turn`, and the core folds one turn's changes into one undo entry.
turn_var: ContextVar[str | None] = ContextVar("formdesign_turn", default=None)
TURN_METHODS = ("exec", "batch", "text", "key", "pointer", "findChange")
holding_var: ContextVar[bool] = ContextVar("formdesign_holding", default=False)
SWITCH_COMMANDS = ("file.new", "file.open", "file.openBytes", "file.openIdml", "file.close", "file.recovery.open")


def _switches_document(method: str, params: dict) -> bool:
    if method in ("docs.activate", "docs.close"):
        return True
    if method == "exec":
        return params.get("command") in SWITCH_COMMANDS
    if method == "batch":
        return any(isinstance(c, dict) and c.get("command") in SWITCH_COMMANDS for c in params.get("commands") or [])
    return False


class CoreError(Exception):
    pass


@dataclass
class Reply:
    result: Any
    bin: bytes | None = None
    meta: dict = field(default_factory=dict)


class Core:
    def __init__(self) -> None:
        self.proc: asyncio.subprocess.Process | None = None
        self.lock = asyncio.Lock()
        self.next_id = 0
        self.rev = 0
        self.sel_rev = 0
        self.listeners: set[asyncio.Queue] = set()
        self.version = ""
        self.binary = None
        self._stderr_task: asyncio.Task | None = None
        self.restarts = 0
        self.guard = None
        self.on_restart: Callable[[list], None] | None = None
        self.held = False

    @contextmanager
    def hold_document(self):
        if holding_var.get():
            yield
            return
        if self.held:
            raise CoreError("a layout is already being made; try again when it has finished")
        self.held = True
        token = holding_var.set(True)
        try:
            yield
        finally:
            holding_var.reset(token)
            self.held = False

    async def start(self) -> None:
        binary = config.core_binary()
        if binary is None:
            raise CoreError("the layout core is not built: run ./formdesign install-core")
        self.binary = binary
        env = dict(os.environ)
        env["FORMDESIGN_FONT_DIRS"] = os.pathsep.join(str(d) for d in config.font_dirs())
        env["FORMDESIGN_DICT_DIRS"] = os.pathsep.join(str(d) for d in config.dictionary_dirs())
        self.proc = await asyncio.create_subprocess_exec(
            str(binary), stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
            env=env, limit=1 << 30)
        self._stderr_task = asyncio.create_task(self._drain_stderr())
        hello = await self.call("hello")
        self.version = hello.result.get("core", "")
        log.info("formdesign-core %s: %s commands, %s tools", self.version, hello.result.get("commands"), hello.result.get("tools"))

    async def _drain_stderr(self) -> None:
        assert self.proc and self.proc.stderr
        while True:
            line = await self.proc.stderr.readline()
            if not line:
                return
            log.warning(line.decode(errors="replace").rstrip())

    def alive(self) -> bool:
        return self.proc is not None and self.proc.returncode is None

    async def stop(self) -> None:
        if self.proc and self.proc.returncode is None:
            try:
                self.proc.stdin.close()
                await asyncio.wait_for(self.proc.wait(), 3)
            except (asyncio.TimeoutError, OSError):
                self.proc.kill()

    def announce(self, event: dict) -> None:
        for q in list(self.listeners):
            try:
                q.put_nowait(event)
            except asyncio.QueueFull:
                pass

    @asynccontextmanager
    async def exclusive(self):
        async with self.lock:
            if not self.alive():
                raise CoreError("the layout core is not running")
            holder = self
            last: dict = {}

            class Held:
                async def call(self, method: str, params: dict | None = None) -> Reply:
                    head, data = await holder._round_trip(method, params, 300)
                    last.update({k: head.get(k) for k in ("rev", "selRev", "changed", "damage") if k in head})
                    if not head.get("ok"):
                        raise CoreError(head.get("error") or f"{method} failed")
                    return Reply(head.get("result"), data, {})

            try:
                yield Held()
            finally:
                pass
        await self._notify(last, "engine", "exclusive")

    async def call(self, method: str, params: dict | None = None, *, source: str = "engine", timeout: float = 300) -> Reply:
        if self.held and not holding_var.get() and _switches_document(method, params or {}):
            raise CoreError("a layout is being made; switch, open or close documents when it has finished")
        if self.guard is not None and source != "guard" and method in ("exec", "batch", "text", "key", "pointer", "findChange"):
            await self.guard(method, params or {}, source)
        turn = turn_var.get()
        if turn and method in TURN_METHODS:
            params = {**(params or {}), "turn": turn}
        async with self.lock:
            if not self.alive():
                if self.proc is not None:
                    self.restarts += 1
                    log.error("formdesign-core stopped (exit %s); restarting", self.proc.returncode)
                    await self._restart_unlocked()
                else:
                    raise CoreError("the layout core is not running")
            head, data = await self._round_trip(method, params, timeout)
        meta ={k: head.get(k) for k in ("rev", "selRev", "changed", "damage", "requests") if k in head}
        await self._notify(meta, source, method)
        if not head.get("ok"):
            raise CoreError(head.get("error") or f"{method} failed")
        return Reply(head.get("result"), data, meta)

    async def _restart_unlocked(self) -> None:
        self.proc = None
        binary = config.core_binary()
        env = dict(os.environ)
        env["FORMDESIGN_FONT_DIRS"] = os.pathsep.join(str(d) for d in config.font_dirs())
        env["FORMDESIGN_DICT_DIRS"] = os.pathsep.join(str(d) for d in config.dictionary_dirs())
        self.proc = await asyncio.create_subprocess_exec(
            str(binary), stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
            env=env, limit=1 << 30)
        self._stderr_task = asyncio.create_task(self._drain_stderr())
        recovery = config.CACHE_DIR / "recovery"
        opened: list = []
        if recovery.is_dir():
            head, _ = await self._round_trip("exec", {"command": "file.recovery.open", "params": {"dir": str(recovery)}}, 300)
            if head.get("ok"):
                opened = (head.get("result") or {}).get("documents") or []
            else:
                log.error("recovery after the restart failed: %s", head.get("error"))
        if self.on_restart is not None:
            self.on_restart(opened)

    async def _round_trip(self, method: str, params: dict | None, timeout: float) -> tuple[dict, bytes | None]:
        """One request and its whole reply, with the lock held. A cancelled caller still reads the reply to its end, and a
        stream that cannot be read ends the core, so the next request never reads what was left of this one."""
        self.next_id += 1
        proc = self.proc
        io = asyncio.ensure_future(self._exchange(self.next_id, method, params, timeout))
        try:
            return await asyncio.shield(io)
        except asyncio.CancelledError:
            while not io.done():
                with suppress(asyncio.CancelledError):
                    await asyncio.wait({io})
            if not io.cancelled() and io.exception() is not None:
                await self._drop(proc)
            raise
        except Exception as exc:
            await self._drop(proc)
            why = str(exc) or ("no answer in time" if isinstance(exc, asyncio.TimeoutError) else type(exc).__name__)
            raise CoreError(f"the layout core stopped while answering {method}: {why}") from exc

    async def _exchange(self, req_id: int, method: str, params: dict | None, timeout: float) -> tuple[dict, bytes | None]:
        req = json.dumps({"id": req_id, "method": method, "params": params or {}}, separators=(",", ":"))
        self.proc.stdin.write(req.encode() + b"\n")
        await self.proc.stdin.drain()
        while True:
            line = await asyncio.wait_for(self.proc.stdout.readline(), timeout)
            if not line:
                raise CoreError("the layout core closed its output")
            head = json.loads(line)
            data = await asyncio.wait_for(self.proc.stdout.readexactly(head["bin"]), timeout) if head.get("bin") else None
            if head.get("id") in (None, req_id):
                return head, data
            log.warning("formdesign-core: skipped the late reply to request %s", head.get("id"))

    async def _drop(self, proc: asyncio.subprocess.Process) -> None:
        if proc.returncode is None:
            with suppress(ProcessLookupError):
                proc.kill()
            await proc.wait()

    async def _notify(self, meta: dict, source: str, method: str) -> None:
        rev, sel = meta.get("rev", self.rev), meta.get("selRev", self.sel_rev)
        if rev == self.rev and sel == self.sel_rev:
            return
        event = {"type": "changed", "rev": rev, "selRev": sel, "docChanged": rev != self.rev, "source": source, "method": method}
        if meta.get("changed"):
            event["damage"] = meta.get("damage")
        self.rev, self.sel_rev = rev, sel
        for q in list(self.listeners):
            try:
                q.put_nowait(event)
            except asyncio.QueueFull:
                pass

    def subscribe(self) -> asyncio.Queue:
        q: asyncio.Queue = asyncio.Queue(maxsize=256)
        self.listeners.add(q)
        return q

    def unsubscribe(self, q: asyncio.Queue) -> None:
        self.listeners.discard(q)

    async def exec(self, command: str, params: dict | None = None, *, source: str = "engine") -> Any:
        return (await self.call("exec", {"command": command, "params": params or {}}, source=source)).result

    async def batch(self, commands: list[dict] | None = None, script: str | None = None, *, atomic: bool = True, source: str = "engine") -> Any:
        p: dict = {"atomic": atomic}
        if script is not None:
            p["script"] = script
        else:
            p["commands"] = commands or []
        return (await self.call("batch", p, source=source)).result

    async def state(self) -> dict:
        return (await self.call("state")).result

    async def inspect(self) -> dict:
        return (await self.call("inspect")).result


core = Core()
