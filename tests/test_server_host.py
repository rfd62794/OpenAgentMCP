"""SSE bind host: defaults to localhost, overridable via OPENAGENT_HOST."""
from unittest.mock import MagicMock, patch

import openagent.server


def test_sse_binds_localhost_by_default(monkeypatch):
    monkeypatch.delenv("OPENAGENT_HOST", raising=False)
    mock_mcp = MagicMock()
    with patch.object(openagent.server, "_MCP_AVAILABLE", True), \
         patch("openagent.server._build_server", return_value=mock_mcp):
        openagent.server.main(transport="sse", port=8008)
    mock_mcp.run.assert_called_once_with(transport="sse", host="127.0.0.1", port=8008)


def test_sse_host_env_override(monkeypatch):
    monkeypatch.setenv("OPENAGENT_HOST", "0.0.0.0")
    mock_mcp = MagicMock()
    with patch.object(openagent.server, "_MCP_AVAILABLE", True), \
         patch("openagent.server._build_server", return_value=mock_mcp):
        openagent.server.main(transport="sse", port=8008)
    mock_mcp.run.assert_called_once_with(transport="sse", host="0.0.0.0", port=8008)
