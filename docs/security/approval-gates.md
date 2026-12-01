# Human Approval Gates

<span class="status-badge status-implemented">IMPLEMENTED</span>

- **`google-ads-mcp`:** Two-step `Propose (validate_only=True) -> Checksum -> Confirm`.
- **`pipeboard-ads`:** Mandatory summary of account ID, daily budget, and `PAUSED` default status before any write call; explicit user approval before activating spend.
- **Google Ads Editor CSV:** Always exported as `Paused` for human review.
