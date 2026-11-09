#!/usr/bin/env python3
import os
import sys

# Add src to sys.path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "src"))

from doc_craft import WordReportBuilder, ExecutiveTheme

def main():
    print("Generating Executive Word Report Demo...")
    builder = WordReportBuilder(theme=ExecutiveTheme)

    builder.add_cover_page(
        title="Enterprise AI Strategy & Architecture Report",
        subtitle="Operationalizing Synthetic Datasets & Autonomous Agents",
        metadata={
            "Author": "DocuMaster Engineering",
            "Project": "doc-craft Independent Engine",
            "Status": "Approved for Production",
            "Date": "October 2026",
            "Classification": "Confidential"
        }
    )

    builder.add_heading("1. Executive Summary", level=1)
    builder.add_paragraph(
        "This report outlines the architecture and operational deployment of doc-craft, "
        "a decoupled document generation engine designed to synthesize executive-grade reports "
        "and presentation slide decks with strict design tokens."
    )

    builder.add_callout(
        text="All typography, spacing, and cell padding metrics are strictly enforced through "
             "deterministic token configurations without reliance on ad-hoc formatting.",
        title="Key Architectural Invariant"
    )

    builder.add_heading("2. Core Performance Benchmarks", level=1)
    builder.add_paragraph("Table 1 summarizes engine metrics across varying artifact formats:")

    headers = ["Component", "Output Format", "Avg Build Time", "Design Compliance"]
    rows = [
        ["WordReportBuilder", ".docx", "85 ms", "100% (Strict Margins)"],
        ["DeckBuilder (16:9)", ".pptx", "120 ms", "100% (Dark Obsidian)"],
        ["TableEngine", "XML Tables", "30 ms", "Zebra Striped"]
    ]
    builder.add_styled_table(headers, rows, col_widths=[2.0, 1.5, 1.5, 1.5])

    builder.add_heading("3. Conclusion & Next Steps", level=1)
    builder.add_paragraph(
        "The doc-craft engine is fully decoupled and ready for standalone library distribution."
    )

    out_file = os.path.join(os.path.dirname(__file__), "..", "output", "Executive_Report_Demo.docx")
    builder.save(out_file)
    print(f"[SUCCESS] Successfully created: {os.path.abspath(out_file)}")

if __name__ == "__main__":
    main()
