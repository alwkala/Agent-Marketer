# Verification & Reachability

<span class="status-badge status-implemented">IMPLEMENTED</span>

`tools/prospect_pipeline.py --verify` checks live HTTP status codes across candidate websites and records `http_status`, `final_url`, and `attempts` in SQLite. Network timeouts or CAPTCHA walls are recorded honestly without fabricating active status.
