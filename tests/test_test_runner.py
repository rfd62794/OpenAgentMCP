"""
Tests for AsyncTestRunner.
All subprocess calls mocked. No real processes spawned. No network.
"""
from __future__ import annotations
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch

from openagent.test_runner import AsyncTestRunner, LOG_FILENAME, PID_FILENAME, _STATE_DIR


def _make_mock_proc(pid: int = 42):
    proc = MagicMock()
    proc.pid = pid
    return proc


class TestAsyncTestRunner:
    def test_run_returns_started(self, tmp_path):
        mock_proc = _make_mock_proc(pid=42)
        with patch("openagent.test_runner.subprocess.Popen", return_value=mock_proc):
            result = AsyncTestRunner().run(str(tmp_path), "pytest")
        assert result["status"] == "started"
        assert result["pid"] == 42
        assert result["cmd"] == "pytest"
        assert "log_path" in result

    def test_run_writes_pid_file(self, tmp_path):
        mock_proc = _make_mock_proc(pid=99)
        with patch("openagent.test_runner.subprocess.Popen", return_value=mock_proc):
            AsyncTestRunner().run(str(tmp_path), "pytest")
        pid_path = tmp_path / _STATE_DIR / PID_FILENAME
        assert pid_path.exists()
        assert pid_path.read_text(encoding="utf-8").strip() == "99"

    def test_run_writes_log_header(self, tmp_path):
        mock_proc = _make_mock_proc(pid=7)
        with patch("openagent.test_runner.subprocess.Popen", return_value=mock_proc):
            AsyncTestRunner().run(str(tmp_path), "pytest")
        log_path = tmp_path / _STATE_DIR / LOG_FILENAME
        assert log_path.exists()
        content = log_path.read_text(encoding="utf-8")
        assert content.startswith("# Test run started:")

    def test_run_uses_shell_false_with_argv(self, tmp_path):
        mock_proc = _make_mock_proc()
        with patch("openagent.test_runner.shutil.which", return_value=None), \
             patch("openagent.test_runner.subprocess.Popen", return_value=mock_proc) as mock_popen:
            AsyncTestRunner().run(str(tmp_path), 'pytest -k "foo bar"')
        args, kwargs = mock_popen.call_args
        assert kwargs.get("shell") is False
        assert args[0] == ["pytest", "-k", "foo bar"]

    def test_run_does_not_interpret_shell_metacharacters(self, tmp_path):
        mock_proc = _make_mock_proc()
        with patch("openagent.test_runner.shutil.which", return_value=None), \
             patch("openagent.test_runner.subprocess.Popen", return_value=mock_proc) as mock_popen:
            AsyncTestRunner().run(str(tmp_path), "pytest & echo pwned")
        args, kwargs = mock_popen.call_args
        assert kwargs.get("shell") is False
        assert args[0] == ["pytest", "&", "echo", "pwned"]

    def test_run_resolves_bare_executable_via_which(self, tmp_path):
        mock_proc = _make_mock_proc()
        with patch("openagent.test_runner.shutil.which", return_value=r"C:\node\npm.CMD") as mock_which, \
             patch("openagent.test_runner.subprocess.Popen", return_value=mock_proc) as mock_popen:
            AsyncTestRunner().run(str(tmp_path), "npm test")
        mock_which.assert_called_once_with("npm")
        assert mock_popen.call_args[0][0] == [r"C:\node\npm.CMD", "test"]

    def test_run_does_not_resolve_explicit_paths(self, tmp_path):
        mock_proc = _make_mock_proc()
        with patch("openagent.test_runner.shutil.which") as mock_which, \
             patch("openagent.test_runner.subprocess.Popen", return_value=mock_proc) as mock_popen:
            AsyncTestRunner().run(str(tmp_path), ".venv/bin/python -m pytest")
        mock_which.assert_not_called()
        assert mock_popen.call_args[0][0][0] == ".venv/bin/python"

    def test_run_rejects_nonexistent_repo_path(self, tmp_path):
        missing = tmp_path / "does-not-exist"
        with patch("openagent.test_runner.subprocess.Popen") as mock_popen:
            result = AsyncTestRunner().run(str(missing), "pytest")
        assert result["status"] == "error"
        assert result["pid"] is None
        mock_popen.assert_not_called()
        assert not missing.exists()

    def test_run_rejects_empty_command(self, tmp_path):
        with patch("openagent.test_runner.subprocess.Popen") as mock_popen:
            result = AsyncTestRunner().run(str(tmp_path), "   ")
        assert result["status"] == "error"
        mock_popen.assert_not_called()
