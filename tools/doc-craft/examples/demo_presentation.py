#!/usr/bin/env python3
import os
import sys

# Add src to sys.path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "src"))

from doc_craft import DeckBuilder, ObsidianTheme

def main():
    print("Generating Executive Presentation Deck Demo...")
    deck = DeckBuilder(theme=ObsidianTheme)

    # Slide 1: KPIs
    s1 = deck.add_slide(
        title="Enterprise Document Engine Performance",
        category="Q4 2026 Metrics",
        subtitle="Automated document generation at scale"
    )
    deck.add_kpi_cards(s1, [
        {"value": "99.8%", "label": "Layout Precision Rate"},
        {"value": "120ms", "label": "Mean Deck Build Time"},
        {"value": "100%", "label": "Widescreen 16:9 Compliance"},
        {"value": "0", "label": "External Cloud Dependencies"}
    ])
    deck.add_notes(s1, "Introduce the performance metrics highlighting sub-second generation times.")
    deck.add_footer(s1, 1, 2)

    # Slide 2: Two Column Feature Breakdown
    s2 = deck.add_slide(
        title="Word Reports vs. Presentation Decks",
        category="Architecture Comparison",
        subtitle="Unified theme tokens driving diverse output formats"
    )
    deck.add_two_column_cards(
        s2,
        col1={
            "title": "Word Document Engine (.docx)",
            "bullets": [
                "Full cover page with metadata blocks",
                "Zebra-striped table cells with XML padding",
                "Callout boxes with card backgrounds",
                "Strict Harvard academic referencing"
            ]
        },
        col2={
            "title": "Presentation Deck Engine (.pptx)",
            "bullets": [
                "16:9 widescreen geometric layouts",
                "Dark obsidian and card container shapes",
                "KPI stat blocks and multi-column comparison",
                "Native presenter speaker notes"
            ]
        }
    )
    deck.add_notes(s2, "Explain how both engines share the same palette and typography tokens.")
    deck.add_footer(s2, 2, 2)

    out_file = os.path.join(os.path.dirname(__file__), "..", "output", "Executive_Deck_Demo.pptx")
    deck.save(out_file)
    print(f"[SUCCESS] Successfully created: {os.path.abspath(out_file)}")

if __name__ == "__main__":
    main()
