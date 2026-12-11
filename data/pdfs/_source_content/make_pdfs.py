"""
One-off utility used to generate the three sample PDF documents for this
project from their plain-text source content. Not part of the RAG pipeline
itself -- run once to (re)produce data/pdfs/*.pdf.

Usage:
    python make_pdfs.py
"""
import os
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib import colors

HERE = os.path.dirname(os.path.abspath(__file__))
PDF_DIR = os.path.abspath(os.path.join(HERE, ".."))  # data/pdfs/

DOCS = [
    {
        "source": "employee_policy.txt",
        "output": "employee_policy.pdf",
        "title": "Employee Policy Manual",
    },
    {
        "source": "information_security_policy.txt",
        "output": "information_security_policy.pdf",
        "title": "Information Security Policy",
    },
    {
        "source": "business_continuity_report.txt",
        "output": "business_continuity_report.pdf",
        "title": "IT Operations and Business Continuity Report",
    },
]

styles = getSampleStyleSheet()

title_style = ParagraphStyle(
    "DocTitle", parent=styles["Title"], fontSize=16, spaceAfter=4, alignment=TA_LEFT,
)
subtitle_style = ParagraphStyle(
    "DocSubtitle", parent=styles["Normal"], fontSize=10, textColor=colors.grey, spaceAfter=18,
)
h1_style = ParagraphStyle(
    "H1", parent=styles["Heading1"], fontSize=13, spaceBefore=14, spaceAfter=8,
    textColor=colors.HexColor("#1a1a2e"),
)
h2_style = ParagraphStyle(
    "H2", parent=styles["Heading2"], fontSize=11, spaceBefore=10, spaceAfter=6,
    textColor=colors.HexColor("#333333"),
)
body_style = ParagraphStyle(
    "Body", parent=styles["Normal"], fontSize=10, leading=14, spaceAfter=8,
)
footer_style = ParagraphStyle(
    "Footer", parent=styles["Normal"], fontSize=8, textColor=colors.grey,
)


def build_story(lines, title):
    story = []
    story.append(Paragraph("NORTHBRIDGE FINANCIAL SERVICES", subtitle_style))
    story.append(Paragraph(title, title_style))
    story.append(Spacer(1, 0.15 * inch))

    para_buffer = []

    def flush():
        if para_buffer:
            text = " ".join(para_buffer).strip()
            if text:
                story.append(Paragraph(text, body_style))
            para_buffer.clear()

    for raw in lines:
        line = raw.rstrip("\n")
        stripped = line.strip()

        if stripped == "":
            flush()
            continue

        if stripped.startswith("SECTION "):
            flush()
            story.append(Paragraph(stripped, h1_style))
            continue

        # Sub-headings like "2.1 Password Requirements" (short, numbered, no trailing period run-on)
        if len(stripped) < 70 and stripped[0:1].isdigit() and "." in stripped[:5]:
            flush()
            story.append(Paragraph(stripped, h2_style))
            continue

        if stripped in ("NORTHBRIDGE FINANCIAL SERVICES",) or stripped.startswith("Version "):
            continue  # already rendered as title/subtitle

        if stripped.startswith("END OF DOCUMENT"):
            flush()
            story.append(Spacer(1, 0.2 * inch))
            story.append(Paragraph(stripped, footer_style))
            continue

        para_buffer.append(stripped)

    flush()
    return story


def main():
    os.makedirs(PDF_DIR, exist_ok=True)
    for doc in DOCS:
        src_path = os.path.join(HERE, doc["source"])
        out_path = os.path.join(PDF_DIR, doc["output"])

        with open(src_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        # Drop the first two lines (company name + doc title) since we render them explicitly
        content_lines = lines[2:]

        pdf = SimpleDocTemplate(
            out_path,
            pagesize=LETTER,
            topMargin=0.9 * inch,
            bottomMargin=0.8 * inch,
            leftMargin=0.9 * inch,
            rightMargin=0.9 * inch,
            title=doc["title"],
            author="Syed Omar Zarir",
        )
        story = build_story(content_lines, doc["title"])
        pdf.build(story)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
