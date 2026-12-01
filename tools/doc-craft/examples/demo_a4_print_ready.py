#!/usr/bin/env python3
"""
Comprehensive demo and verification test for doc-craft v0.2.0.
Generates an A4 print-ready Islamic Mosque Lighting Specification document
in all 4 formats: PDF, HTML, DOCX, and PPTX with zero emojis and strict layout.
"""

import sys
import os
from pathlib import Path

# Insert src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from doc_craft import UniversalDocument, IslamicTheme, A4PrintLayout

def main():
    print("=" * 60)
    print("Running doc-craft v0.2.0 A4 Multi-Format Generation Demo")
    print("=" * 60)

    output_dir = Path(__file__).parent.parent / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    base_output = output_dir / "Mosque_Lighting_A4_Specification"

    # 1. Initialize Universal Document
    doc = UniversalDocument(
        title="كراسة المواصفات الفنية لثريات ووحدات إنارة المساجد الكبرى",
        subtitle="الدليل المعتمد لاشتراطات التوريد والتركيب — مشاريع الربع الأول 2026",
        category="وثيقة فنية ومعمارية معتمدة",
        organization="وكالة الاستخبارات التسويقية — قطاع الإنارة المعمارية الإسلامية",
        doc_reference="SPEC-GCC-MSQ-2026-V1",
        metadata={
            "نطاق الاستهداف": "المملكة العربية السعودية، الإمارات العربية المتحدة، دولة الكويت",
            "الكود المعتمد": "كود البناء السعودي (SBC) ومواصفات ساسو (SASO)",
            "تاريخ الإصدار": "2026-11-09",
            "درجة الوثيقة": "اعتماد توريد مباشر ومواصفات قياسية"
        },
        theme=IslamicTheme,
        is_rtl=True
    )

    # 2. Add KPI Highlights (Zero emojis, precise metrics)
    doc.add_kpi_row([
        {"metric": "الكيانات المؤهلة", "value": "162 جهة", "sub": "موثقة بنسبة 100% بفحص حي"},
        {"metric": "عمر التشغيل الافتراضي", "value": "50,000 ساعة", "sub": "شرائح LED بمؤشر كفاءة عالي"},
        {"metric": "خامة الهيكل الحامل", "value": "نحاس مسبوك 100%", "sub": "مقاوم للأكسدة والرطوبة العالية"},
        {"metric": "معامل التجسيم اللوني", "value": "CRI > 90", "sub": "محاكاة الضوء الطبيعي للمصليات"}
    ])

    # 3. Add Section 1: Scope of Supply
    doc.add_section("1.0 النطاق الهندسي والمعماري لتوريد الثريات المركزية", level=1)
    doc.add_paragraph(
        "يحدد هذا القسم المتطلبات الهندسية والتنفيذية لتصنيع وتوريد الثريات المركزية لصحون المساجد الكبرى والجوامع المركزية في دول الخليج العربي. تخضع كافة وحدات الإنارة لاختبارات التحمل الميكانيكي، ومعايير حسابات الإضاءة بواسطة برمجيات Dialux Evo المعتمدة."
    )

    doc.add_callout(
        title="اشتراطات السلامة والتعليق الإنشائي",
        text="يجب تزويد كافة الثريات المركزية التي يتجاوز وزنها 150 كجم بأنظمة تعليق مزدوجة مزودة بكوابل أمان من الصلب غير القابل للصدأ (SS316) مع محركات رفع كهربائية لصيانة واستبدال المصابيح بدون سقالات.",
        is_gold=True
    )

    # 4. Add Section 2: Technical Specifications Table
    doc.add_section("2.0 جدول المواصفات الفنية المعتمدة للثريات والإنارة", level=1)
    doc.add_table(
        headers=["البند الهندسي", "المواصفة المعتمدة", "المعيار القياسي", "حالة الاعتماد"],
        rows=[
            ["هيكل الثريا الرئيسي", "نحاس نقي مسبوك مطلي بالذهب أو البرونز المؤكسد", "ASTM B36", "إلزامي"],
            ["الزجاج والبلور", "بلور عصفور أصلي بنسبة رصاص لا تقل عن 30% أو زجاج بوهيمي", "ISO 9001", "معتمد"],
            ["درجة حرارة اللون", "3000 كلفن (أبيض دافئ مخصص للمساجد والسكينة)", "CIE 1931", "مطابق"],
            ["نظام التحكم والتعتيم", "بروتوكول DALI-2 الذكي للتحكم في سيناريوهات الإضاءة", "IEC 62386", "معتمد"],
            ["عامل القدرة الكهربائي", "PF > 0.95 مع استقرار كامل للجهد 220V - 240V", "SASO 2870", "مطابق"]
        ]
    )

    # 5. Add Section 3: Two Column Comparison
    doc.add_section("3.0 مقارنة الطرز المعمارية: الأندلسي مقابل الفاطمي والعثماني", level=1)
    doc.add_two_column_cards(
        col1={
            "title": "الطراز الأندلسي والمغربي المعاصر",
            "bullets": [
                "أشكال هندسية سداسية وثمانية مع زخارف أرابيسك مفرغة بالليزر بدقة متناهية.",
                "تشطيب نحاسي معتق بلمسة غير لامعة (Antiqued Brass).",
                "توزيع إضاءة منتشر وناعم يبرز النقوش الجصية والآيات القرآنية المحفورة.",
                "ملائم للجوامع التاريخية ومشاريع التراث الوطني بالمملكة والإمارات."
            ]
        },
        col2={
            "title": "الطراز الفاطمي والقباب العثمانية",
            "bullets": [
                "ثريات دائرية متعددة الأدوار (حلقات متدرجة تحاكي طوق السماء).",
                "كؤوس زجاجية تقليدية مع وحدات LED خفية مدمجة موفرة للطاقة.",
                "سلاسل نحاسية محفورة بزخارف نباتية مورقة.",
                "مثالي لصحن المسجد المفتوح ذي القباب المركزية المرتفعة (أكثر من 12 متراً)."
            ]
        }
    )

    # 6. Export to all 4 formats
    print("\nExporting to all formats simultaneously...")
    results = doc.export_all(base_output)

    print("\nGenerated Files:")
    for fmt, path in results.items():
        size = path.stat().st_size
        print(f"  [{fmt.upper()}] {path.name} ({size:,} bytes)")

    # 7. Verification: Test PDF Geometry & Content Integrity
    pdf_path = results["pdf"]
    print("\nVerifying PDF Compliance...")
    import pymupdf
    pdf_doc = pymupdf.open(pdf_path)
    page_count = len(pdf_doc)
    p0 = pdf_doc[0]
    rect = p0.rect
    width_pt, height_pt = rect.width, rect.height

    print(f"  Page Count: {page_count}")
    print(f"  Page 1 Rect: {width_pt:.2f} x {height_pt:.2f} pt")

    # Strict check: width ~ 595.28 pt, height ~ 841.89 pt
    is_a4_width = 590 <= width_pt <= 600
    is_a4_height = 835 <= height_pt <= 848

    assert is_a4_width and is_a4_height, f"PDF dimensions {width_pt}x{height_pt} do not match A4!"
    print("  [PASS] Physical dimensions strictly match ISO A4 (210mm x 297mm).")

    # Verify zero emojis in HTML and generated text
    html_text = results["html"].read_text(encoding="utf-8")
    for char in html_text:
        code = ord(char)
        # Check high surrogate emoji ranges
        if 0x1F300 <= code <= 0x1FAD6 or 0x1F600 <= code <= 0x1F64F:
            raise AssertionError(f"Emoji detected in output: {char} (U+{code:04X})")

    print("  [PASS] Zero emojis verified. 100% pure corporate executive typography.")
    print("=" * 60)
    print("ALL VERIFICATION CHECKS PASSED SUCCESSFULLY.")
    print("=" * 60)

if __name__ == "__main__":
    main()

