# Frequently Asked Questions (FAQ)

<span class="status-badge status-implemented">IMPLEMENTED</span>

**Does Agent-Marketer spend ad budget automatically?**
No. All MCP campaign creation defaults to `PAUSED`, `google-ads-mcp` uses two-step `validate_only=True` checksums, and Google Ads Editor CSVs export as `Paused`.

**Can I run it without Google Cloud Billing?**
Yes. You can use `pipeboard-ads` (`https://ads.mcp.pipeboard.co/`) or `adspirer-analytics`, or run the B2B prospecting, SEO preflight, and reporting tools locally without any ad API.

**Are client reports or prospect lists included in the public repo?**
No. Only synthetic samples live in `data/examples/`. Runtime `data/` directories are strictly git-ignored.

**Can I use Agent-Marketer inside a commercial agency or SaaS product?**
Yes—either comply with `AGPL-3.0` (`LICENSE`) or obtain a commercial license from Alwkala Digital Agency (`COMMERCIAL_LICENSE.md`).
