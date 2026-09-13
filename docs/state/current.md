updated: 2026-06-21
agent: OpenAgentMCP v0.3
phase: Phase 9 — repos.db Cache
certified_floor: 122/0/0
test_floor: 122 passing, 0 failing, 0 skipped
what_is_built: SSE transport, GitContextReader, TestCommandResolver, AsyncTestRunner, TestLogReader, RepoScanner, RepoCache (SQLite), run_tests MCP tool, get_test_log MCP tool, list_repos MCP tool (cached), get_repo MCP tool, ADR-006
what_is_next: Phase 10 — Collectors Integration

open_questions:
- Which OpenRouter models for cheap/capable stage routing?
- SOUL.md interview — run openagent init on first use or bundled?

recent_decisions:
- Two transport modes locked: stdio for Claude Desktop, SSE for NSSM
- Port 8008 locked as SSE default; SSE binds 127.0.0.1 by default (override via OPENAGENT_HOST)
- PyPI v0.3.0 published: https://pypi.org/project/openagent-directive/0.3.0/
- GitContextReader added as separate module (not in Scanner)
- Test execution uses shell=False with shlex-split argv (ADR-006 amended; was shell=True); run_tests rejects non-existent repo_path
- TestCommandResolver resolution order: AGENT_CONTRACT.md → detection → None
- Log: docs/state/openagent_test.log, PID: docs/state/openagent_test.pid

directive_generated: 2026-06-21
