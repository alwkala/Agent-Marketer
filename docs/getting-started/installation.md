# Installation

<span class="status-badge status-implemented">IMPLEMENTED</span>

## Prerequisites

- **Python 3.11+** (verified with Python 3.12 on Windows and 3.11 on Ubuntu CI).
- **Git** for cloning and version tracking.
- *(Optional)* **`uv`** for installing `googleads/google-ads-mcp` (`v0.0.6`).
- *(Optional)* **Node.js / Playwright browsers** when running full headless browser discovery via `camoufox` or `playwright`.

## Step-by-Step Setup

```bash
git clone https://github.com/alwkala/Agent-Marketer.git
cd Agent-Marketer
python -m venv .venv
```

Activate the virtual environment:

=== "Windows (PowerShell)"
    ```powershell
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    copy .env.example .env
    ```

=== "Linux / macOS"
    ```bash
    source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env
    ```

## Verify Local Installation

Run the automated test suite against synthetic fixtures in `data/examples/`:

```bash
pytest -q tests/
```

Expected output: `6 passed`.
