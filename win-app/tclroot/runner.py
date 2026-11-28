"""Körning av externa kommandon med strömmad logg (Windows + övriga)."""
from __future__ import annotations

import subprocess
import threading
from dataclasses import dataclass
from typing import Callable, Sequence

LogSink = Callable[[str], None]


def _quote(arg: str) -> str:
    """Enkel, plattformsoberoende citering för logg/visning."""
    s = str(arg)
    if not s or any(c in s for c in ' \t"'):
        return '"' + s.replace('"', '\\"') + '"'
    return s


@dataclass
class CommandResult:
    args: list[str]
    returncode: int
    stdout: str
    stderr: str = ""

    @property
    def ok(self) -> bool:
        return self.returncode == 0

    @property
    def output(self) -> str:
        parts = [p for p in (self.stdout, self.stderr) if p]
        return "\n".join(parts)


def format_command(args: Sequence[str]) -> str:
    return " ".join(_quote(a) for a in args)


def run(
    args: Sequence[str],
    *,
    log: LogSink | None = None,
    timeout: float | None = None,
    check: bool = False,
    input_text: str | None = None,
) -> CommandResult:
    args = [str(a) for a in args]
    if log:
        log(f"> {format_command(args)}")
    try:
        proc = subprocess.run(
            args,
            capture_output=True,
            text=True,
            timeout=timeout,
            input=input_text,
        )
    except FileNotFoundError:
        result = CommandResult(args, 127, "", f"kommandot hittades inte: {args[0]}")
        if log:
            log(result.stderr)
        if check:
            raise
        return result
    except subprocess.TimeoutExpired as exc:
        result = CommandResult(args, 124, exc.stdout or "", "tidsgräns överskreds")
        if log:
            log(result.stderr)
        if check:
            raise
        return result

    result = CommandResult(args, proc.returncode, proc.stdout or "", proc.stderr or "")
    if log:
        for line in result.output.splitlines():
            log(line)
    if check and not result.ok:
        raise RuntimeError(
            f"kommandot misslyckades ({result.returncode}): {format_command(args)}\n{result.output}"
        )
    return result


def run_streaming(
    args: Sequence[str],
    *,
    log: LogSink,
    timeout: float | None = None,
) -> CommandResult:
    args = [str(a) for a in args]
    log(f"> {format_command(args)}")
    collected: list[str] = []
    try:
        proc = subprocess.Popen(
            args,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
    except FileNotFoundError:
        msg = f"kommandot hittades inte: {args[0]}"
        log(msg)
        return CommandResult(args, 127, "", msg)

    assert proc.stdout is not None
    timer = None
    if timeout:
        timer = threading.Timer(timeout, proc.kill)
        timer.start()
    try:
        for line in proc.stdout:
            line = line.rstrip("\n")
            collected.append(line)
            log(line)
        proc.wait()
    finally:
        if timer:
            timer.cancel()
    return CommandResult(args, proc.returncode, "\n".join(collected))
