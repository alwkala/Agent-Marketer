# Security Policy

## Supported Versions

| Version | Supported |
| :--- | :---: |
| `0.13.x` | Yes |
| `< 0.13.0` | No |

## Reporting a Vulnerability

Please **do not** report security vulnerabilities through public GitHub issues.

1. Use **GitHub Private Vulnerability Reporting** on this repository (`Security -> Advisories -> Report a vulnerability`), or contact **Alwkala Digital Agency** directly at `https://alwkala.com`.
2. Include steps to reproduce, affected files/tools, and potential impact.

### Response SLAs

- **Acknowledgment:** Within `48 hours`
- **Initial Triage & Severity Assessment:** Within `7 business days`
- **Fix / Mitigation Timeline:** Coordinated with reporter prior to public disclosure

## Repository Secret Hygiene

- Never commit `.env`, `*client_secret*.json`, OAuth credentials, or `?token=` MCP URLs.
- Never commit real client account IDs, customer prospect exports (`data/prospects/`), CRM dumps (`data/crm_exports/`), or client ad reports (`data/reports/`). All client outputs belong outside tracked Git history.
