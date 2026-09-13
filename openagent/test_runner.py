"""
AsyncTestRunner — spawns a test suite as a detached background process.

Uses shell=False with an argv list (ADR-006 amended: caller-supplied commands
must not be interpreted by a shell). Returns within one second.
Writes stdout+stderr to docs/state/openagent_test.log.
Writes PID to docs/state/openagent_test.pid.
Never blocks. Any spawn error surfaces in the return dict.
"""
from __future__ import annotations
import os
import shlex
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path


LOG_FILENAME = "openagent_test.log"
PID_FILENAME = "openagent_test.pid"
_STATE_DIR = Path("docs") / "state"


def split_command(cmd: str) -> list[str]:
    """Split a command string into argv without invoking a shell."""
    if os.name == "nt":
        parts = shlex.split(cmd, posix=False)
        # posix=False keeps surrounding quotes; strip them for argv.
        return [
            p[1:-1] if len(p) >= 2 and p[0] == p[-1] and p[0] in "\"'" else p
            for p in parts
        ]
    return shlex.split(cmd, posix=True)


class AsyncTestRunner:
    def run(self, repo_path: str, cmd: str) -> dict:
        """
        Spawn cmd as a detached background process in repo_path.

        Returns:
          {"status": "started", "pid": int, "log_path": str, "cmd": str}
          {"status": "error",   "reason": str, "pid": None, "cmd": str}
        """
        repo = Path(repo_path).resolve()
        if not repo.is_dir():
            return {
                "status": "error",
                "reason": f"repo_path is not an existing directory: {repo_path}",
                "pid": None,
                "cmd": cmd,
            }

        try:
            argv = split_command(cmd)
        except ValueError as exc:
            return {"status": "error", "reason": f"invalid test command: {exc}", "pid": None, "cmd": cmd}
        if not argv:
            return {"status": "error", "reason": "empty test command", "pid": None, "cmd": cmd}
        # Without a shell, Windows won't apply PATHEXT, so bare names like
        # "npm" (npm.cmd) fail to start. Resolve them explicitly.
        if not os.path.dirname(argv[0]):
            argv[0] = shutil.which(argv[0]) or argv[0]

        state_dir = repo / _STATE_DIR
        state_dir.mkdir(parents=True, exist_ok=True)

        log_path = state_dir / LOG_FILENAME
        pid_path = state_dir / PID_FILENAME

        try:
            log_file = log_path.open("w", encoding="utf-8")
            log_file.write(f"# Test run started: {datetime.now(timezone.utc).isoformat()}\n")
            log_file.write(f"# Command: {cmd}\n")
            log_file.flush()

            proc = subprocess.Popen(
                argv,
                shell=False,
                cwd=str(repo),
                stdout=log_file,
                stderr=log_file,
            )
            pid_path.write_text(str(proc.pid), encoding="utf-8")

            return {
                "status": "started",
                "pid": proc.pid,
                "log_path": str(log_path),
                "cmd": cmd,
            }
        except Exception as exc:
            return {
                "status": "error",
                "reason": str(exc),
                "pid": None,
                "cmd": cmd,
            }
