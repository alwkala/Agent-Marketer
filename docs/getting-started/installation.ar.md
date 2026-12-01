# التثبيت والإعداد

<span class="status-badge status-implemented">IMPLEMENTED</span>

## المتطلبات الأساسية

- **Python 3.11+** (تم التحقق على Python 3.12 في ويندوز و3.11 في أوبونتو CI).
- **Git** لاستنساخ المستودع.
- *(اختياري)* أداة **`uv`** لتثبيت `googleads/google-ads-mcp` (`v0.0.6`).

## خطوات التثبيت

```bash
git clone https://github.com/alwkala/Agent-Marketer.git
cd Agent-Marketer
python -m venv .venv
```

تفعيل البيئة الافتراضية وتثبيت الحزم:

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

## التحقق من التثبيت

```bash
pytest -q tests/
```

النتيجة المتوقعة: نجاح الاختبارات الستة (`6 passed`).
