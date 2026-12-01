# Agent Orchestration & Routing

<span class="status-badge status-implemented">IMPLEMENTED</span>

- `agent.md` defines the central routing matrix, tool-effect classification (`Read-Only`, `External`, `State-Changing`), and `Definition of Done` gates.
- `.agents/plugins/marketer/agents/` defines 3 explicit subagent profiles: `auditor.json` (`read_only`), `guardian.json` (`read_only` security/budget review), and `operator.json` (`execute_with_approval`).
