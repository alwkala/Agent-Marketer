# Human Approval Gates

<span class="status-badge status-implemented">IMPLEMENTED</span>

- **`google-ads-mcp`:** Two-step `Propose (validate_only=True) -> Checksum -> Confirm`.
- **`pipeboard-ads`:** Mandatory summary of account ID, daily budget, and `PAUSED` default status before any write call; explicit user approval before activating spend.
- **Google Ads Editor CSV:** Always exported as `Paused` for human review.
- **OpenAI Ads / ChatGPT Ads:** This release provides planning and analysis from user-provided/exported data only. Apply changes in OpenAI Ads Manager after explicit user approval; do not automate browser actions or treat a proposed budget as approved spend. No public API/MCP contract has been verified.
