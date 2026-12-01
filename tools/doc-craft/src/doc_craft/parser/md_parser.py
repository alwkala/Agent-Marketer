"""
Markdown and YAML Frontmatter parser for Universal Document Synthesis.
Extracts title, metadata, headings, tables, callouts, and lists without external heavy dependencies.
"""

import re
from pathlib import Path
from typing import Dict, Any, List, Tuple

def parse_markdown_document(content: str) -> Dict[str, Any]:
    """
    Parses Markdown text into structured blocks and metadata.
    Supports YAML Frontmatter between leading --- delimiters.
    """
    metadata: Dict[str, str] = {}
    body = content

    # 1. Parse YAML Frontmatter if present
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            raw_meta = parts[1]
            body = parts[2].strip()
            for line in raw_meta.strip().splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    metadata[k.strip()] = v.strip().strip('"').strip("'")

    # 2. Extract Title if not in frontmatter
    title = metadata.get("title", "")
    lines = body.splitlines()
    cleaned_lines = []

    for line in lines:
        if not title and line.startswith("# "):
            title = line[2:].strip()
            continue
        cleaned_lines.append(line)

    # 3. Parse blocks: headings, tables, blockquotes, paragraphs
    blocks: List[Dict[str, Any]] = []
    i = 0
    total = len(cleaned_lines)

    while i < total:
        line = cleaned_lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Page break marker
        if stripped in ("---", "***", "<!-- page-break -->"):
            blocks.append({"type": "page_break"})
            i += 1
            continue

        # Headings
        if stripped.startswith("## "):
            blocks.append({"type": "heading", "level": 1, "text": stripped[3:].strip()})
            i += 1
            continue
        elif stripped.startswith("### "):
            blocks.append({"type": "heading", "level": 2, "text": stripped[4:].strip()})
            i += 1
            continue
        elif stripped.startswith("#### "):
            blocks.append({"type": "heading", "level": 3, "text": stripped[5:].strip()})
            i += 1
            continue

        # Callouts / Blockquotes
        if stripped.startswith("> "):
            callout_lines = []
            while i < total and cleaned_lines[i].strip().startswith("> "):
                callout_lines.append(cleaned_lines[i].strip()[2:].strip())
                i += 1
            full_text = " ".join(callout_lines)
            c_title = "تنبيه تنفيذي"
            if full_text.startswith("[!"):
                # GitHub style alert [!NOTE], [!IMPORTANT]
                m = re.match(r"\[!(NOTE|IMPORTANT|TIP|WARNING)\]\s*(.*)", full_text)
                if m:
                    c_title = m.group(1)
                    full_text = m.group(2)
            blocks.append({"type": "callout", "title": c_title, "text": full_text})
            continue

        # Markdown Tables
        if "|" in stripped and i + 1 < total and "-|-" in cleaned_lines[i+1].replace(" ", "") or (stripped.startswith("|") and i + 1 < total and "|" in cleaned_lines[i+1]):
            # Header line
            header_cells = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2 # Skip header and separator
            table_rows = []
            while i < total and "|" in cleaned_lines[i].strip():
                row_line = cleaned_lines[i].strip()
                if not row_line.startswith("|") and not row_line.endswith("|"):
                    break
                row_cells = [c.strip() for c in row_line.strip("|").split("|")]
                table_rows.append(row_cells)
                i += 1
            blocks.append({"type": "table", "headers": header_cells, "rows": table_rows})
            continue

        # Paragraph
        para_lines = []
        while i < total and cleaned_lines[i].strip() and not cleaned_lines[i].strip().startswith(("#", ">", "|", "---")):
            para_lines.append(cleaned_lines[i].strip())
            i += 1
        blocks.append({"type": "paragraph", "text": " ".join(para_lines)})

    return {
        "title": title,
        "metadata": metadata,
        "blocks": blocks
    }

