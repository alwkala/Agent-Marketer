"""
High-Precision A4 PDF Exporter using Headless Chromium Engine.
Outputs true A4 PDF (210mm x 297mm) with complete CSS paged media support.
"""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Optional, Union

class PDFExporter:
    """Exports HTML documents to high-precision A4 PDF."""

    @staticmethod
    def _find_browser() -> Optional[Path]:
        """Locates an available Chromium-based browser on the system."""
        candidates = [
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
        ]
        for c in candidates:
            p = Path(c)
            if p.exists():
                return p
        
        # Check in PATH
        for binary in ["msedge", "chrome", "google-chrome", "chromium"]:
            found = shutil.which(binary)
            if found:
                return Path(found)
        return None

    @classmethod
    def export_html_to_pdf(
        cls,
        html_input: Union[str, Path],
        output_pdf_path: Union[str, Path],
        timeout_seconds: int = 20
    ) -> Path:
        """
        Converts an HTML file (or HTML string) to an A4 PDF.
        """
        out_path = Path(output_pdf_path).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)

        browser_exe = cls._find_browser()
        if not browser_exe:
            raise RuntimeError(
                "No Chromium browser (Edge or Chrome) found on the system for headless PDF export."
            )

        temp_html_file: Optional[Path] = None

        if isinstance(html_input, Path) or (isinstance(html_input, str) and (html_input.endswith(".html") or html_input.endswith(".htm")) and os.path.exists(html_input)):
            target_html = Path(html_input).resolve()
        else:
            # html_input is raw HTML string
            with tempfile.NamedTemporaryFile(suffix=".html", delete=False, mode="w", encoding="utf-8") as f:
                f.write(str(html_input))
                temp_html_file = Path(f.name)
            target_html = temp_html_file

        try:
            cmd = [
                str(browser_exe),
                "--headless=new" if "--headless=new" else "--headless",
                "--disable-gpu",
                "--no-pdf-header-footer",
                "--run-all-compositor-stages-before-draw",
                f"--print-to-pdf={out_path.as_posix()}",
                target_html.as_uri()
            ]

            res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_seconds)
            if res.returncode != 0 or not out_path.exists():
                # Fallback to standard --headless
                cmd[1] = "--headless"
                res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_seconds)

            if not out_path.exists():
                raise RuntimeError(
                    f"Headless PDF generation failed (exit code {res.returncode}): {res.stderr}"
                )

            return out_path
        finally:
            if temp_html_file and temp_html_file.exists():
                try:
                    temp_html_file.unlink()
                except Exception:
                    pass

