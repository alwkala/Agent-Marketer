# Security Model

<span class="status-badge status-implemented">IMPLEMENTED</span>

1. **Tool Effect Classification (`agent.md`):** Distinguishes `Read-Only`, `External`, and `State-Changing` operations.
2. **PreToolUse Safety Hook (`tools/safety_gate.py`):** Blocks destructive shell commands, force pushes to `main`, staging `.env`/`client_secret`, and inline token exposure.
3. **GitHub Supply Chain Controls:** SHA-pinned Actions (`sec-01`), minimal `contents: read` permissions (`sec-02`), Secret Scanning & Push Protection enabled (`sec-03`), Dependabot weekly updates, and protected `main` branch.
