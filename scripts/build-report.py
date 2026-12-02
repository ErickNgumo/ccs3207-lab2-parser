#!/usr/bin/env python3
"""Build the Lab 2 shared test record PDF from its Markdown source."""

from __future__ import annotations

import html
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    LongTable,
    PageBreak,
    PageTemplate,
    Paragraph,
    Preformatted,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "report" / "Lab-2-Shared-Test-Record.md"
OUTPUT = ROOT / "report" / "Lab-2-Shared-Test-Record.pdf"

NAVY = colors.HexColor("#17324D")
BLUE = colors.HexColor("#2E6F9E")
PALE_BLUE = colors.HexColor("#EAF2F8")
INK = colors.HexColor("#202B33")
MUTED = colors.HexColor("#5E6A73")
LINE = colors.HexColor("#C9D4DC")
CODE_BG = colors.HexColor("#F3F6F8")
WHITE = colors.white


def register_fonts() -> tuple[str, str, str, str]:
    candidates = [
        (
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        ),
        (
            "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation2/LiberationMono-Regular.ttf",
            "/usr/share/fonts/truetype/liberation2/LiberationMono-Bold.ttf",
        ),
    ]
    for regular, bold, mono, mono_bold in candidates:
        if all(Path(item).exists() for item in (regular, bold, mono, mono_bold)):
            pdfmetrics.registerFont(TTFont("LabSans", regular))
            pdfmetrics.registerFont(TTFont("LabSans-Bold", bold))
            pdfmetrics.registerFont(TTFont("LabMono", mono))
            pdfmetrics.registerFont(TTFont("LabMono-Bold", mono_bold))
            return "LabSans", "LabSans-Bold", "LabMono", "LabMono-Bold"
    return "Helvetica", "Helvetica-Bold", "Courier", "Courier-Bold"


SANS, SANS_BOLD, MONO, MONO_BOLD = register_fonts()


def ascii_text(value: str) -> str:
    replacements = {
        "\u2010": "-",
        "\u2011": "-",
        "\u2012": "-",
        "\u2013": "-",
        "\u2014": "-",
        "\u2212": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2026": "...",
        "\u2192": "->",
    }
    for old, new in replacements.items():
        value = value.replace(old, new)
    return value


def inline_markup(text: str) -> str:
    text = ascii_text(text.strip())
    code_values: list[str] = []

    def hold_code(match: re.Match[str]) -> str:
        code_values.append(match.group(1))
        return f"@@CODE{len(code_values) - 1}@@"

    text = re.sub(r"`([^`]+)`", hold_code, text)
    text = html.escape(text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", text)
    for index, value in enumerate(code_values):
        token = f"@@CODE{index}@@"
        rendered = (
            f'<font name="{MONO}" color="#17324D">'
            f"{html.escape(ascii_text(value))}</font>"
        )
        text = text.replace(token, rendered)
    return text


def make_styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="BodyLab",
            parent=styles["BodyText"],
            fontName=SANS,
            fontSize=9.2,
            leading=13.3,
            textColor=INK,
            spaceAfter=5.5,
        )
    )
    styles.add(
        ParagraphStyle(
            name="H1Lab",
            parent=styles["Heading1"],
            fontName=SANS_BOLD,
            fontSize=19,
            leading=23,
            textColor=NAVY,
            spaceBefore=8,
            spaceAfter=9,
            keepWithNext=True,
        )
    )
    styles.add(
        ParagraphStyle(
            name="H2Lab",
            parent=styles["Heading2"],
            fontName=SANS_BOLD,
            fontSize=14,
            leading=18,
            textColor=NAVY,
            spaceBefore=13,
            spaceAfter=7,
            keepWithNext=True,
        )
    )
    styles.add(
        ParagraphStyle(
            name="H3Lab",
            parent=styles["Heading3"],
            fontName=SANS_BOLD,
            fontSize=10.5,
            leading=14,
            textColor=BLUE,
            spaceBefore=10,
            spaceAfter=5,
            keepWithNext=True,
        )
    )
    styles.add(
        ParagraphStyle(
            name="QuoteLab",
            parent=styles["BodyLab"],
            leftIndent=10,
            rightIndent=7,
            borderColor=BLUE,
            borderWidth=0,
            borderPadding=7,
            backColor=PALE_BLUE,
            textColor=NAVY,
            spaceBefore=4,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="ListLab",
            parent=styles["BodyLab"],
            leftIndent=12,
            firstLineIndent=-7,
            bulletIndent=2,
            spaceAfter=3,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CodeLab",
            fontName=MONO,
            fontSize=7.4,
            leading=10.2,
            textColor=INK,
            leftIndent=7,
            rightIndent=7,
            borderColor=LINE,
            borderWidth=0.4,
            borderPadding=7,
            backColor=CODE_BG,
            spaceBefore=3,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="TableCellLab",
            parent=styles["BodyLab"],
            fontSize=7.5,
            leading=10.2,
            spaceAfter=0,
        )
    )
    styles.add(
        ParagraphStyle(
            name="TableHeadLab",
            parent=styles["TableCellLab"],
            fontName=SANS_BOLD,
            textColor=WHITE,
        )
    )
    return styles


STYLES = make_styles()


def header_footer(canvas, doc):
    canvas.saveState()
    width, height = A4
    if doc.page > 1:
        canvas.setStrokeColor(LINE)
        canvas.setLineWidth(0.5)
        canvas.line(18 * mm, height - 15 * mm, width - 18 * mm, height - 15 * mm)
        canvas.setFont(SANS_BOLD, 7.2)
        canvas.setFillColor(NAVY)
        canvas.drawString(18 * mm, height - 11.5 * mm, "CCS 3207")
        canvas.setFont(SANS, 7.2)
        canvas.setFillColor(MUTED)
        canvas.drawRightString(width - 18 * mm, height - 11.5 * mm, "GROUP LAB 2")
        canvas.setStrokeColor(LINE)
        canvas.line(18 * mm, 14 * mm, width - 18 * mm, 14 * mm)
        canvas.setFont(SANS, 7.2)
        canvas.setFillColor(MUTED)
        canvas.drawString(18 * mm, 9.5 * mm, "Shared test record")
        canvas.drawRightString(width - 18 * mm, 9.5 * mm, f"Page {doc.page}")
    canvas.restoreState()


def cover_story():
    story = [Spacer(1, 31 * mm)]
    story.append(
        Paragraph(
            "CCS 3207<br/><font size=13>COMPILER CONSTRUCTION</font>",
            ParagraphStyle(
                "CoverCourse",
                fontName=SANS_BOLD,
                fontSize=20,
                leading=24,
                textColor=BLUE,
                alignment=TA_LEFT,
                spaceAfter=15 * mm,
            ),
        )
    )
    story.append(
        Table(
            [[""]],
            colWidths=[33 * mm],
            rowHeights=[2.2 * mm],
            style=TableStyle([("BACKGROUND", (0, 0), (-1, -1), BLUE)]),
        )
    )
    story.append(Spacer(1, 10 * mm))
    story.append(
        Paragraph(
            "Can you trust an<br/>accepted expression?",
            ParagraphStyle(
                "CoverTitle",
                fontName=SANS_BOLD,
                fontSize=28,
                leading=33,
                textColor=NAVY,
                spaceAfter=8 * mm,
            ),
        )
    )
    story.append(
        Paragraph(
            "Group Lab 2 - Shared Test Record",
            ParagraphStyle(
                "CoverSub",
                fontName=SANS,
                fontSize=15,
                leading=20,
                textColor=MUTED,
                spaceAfter=30 * mm,
            ),
        )
    )
    details = [
        ["Correct grammar", "TeamArithmetic.jacc"],
        ["Review grammar", "ReviewCopy.jacc"],
        ["Prepared for", "Live group demonstration"],
        ["Date", "2 December 2026"],
    ]
    detail_table = Table(details, colWidths=[36 * mm, 92 * mm])
    detail_table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (0, -1), SANS_BOLD),
                ("FONTNAME", (1, 0), (1, -1), SANS),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("TEXTCOLOR", (0, 0), (0, -1), NAVY),
                ("TEXTCOLOR", (1, 0), (1, -1), INK),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("LINEBELOW", (0, 0), (-1, -2), 0.35, LINE),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )
    story.extend([detail_table, Spacer(1, 25 * mm)])
    story.append(
        Paragraph(
            "Verified with jacc: 0 shift/reduce and 0 reduce/reduce conflicts",
            ParagraphStyle(
                "CoverStatus",
                fontName=SANS_BOLD,
                fontSize=9.2,
                leading=12,
                textColor=NAVY,
                backColor=PALE_BLUE,
                borderColor=BLUE,
                borderWidth=0.5,
                borderPadding=8,
                alignment=TA_CENTER,
            ),
        )
    )
    story.append(PageBreak())
    return story


def table_widths(raw_rows: list[list[str]], available: float) -> list[float]:
    column_count = max(len(row) for row in raw_rows)
    if column_count == 2:
        weights = [0.29, 0.71]
    elif column_count == 3:
        first_heading = raw_rows[0][0].strip().lower()
        if first_heading == "file":
            weights = [0.17, 0.28, 0.55]
        elif first_heading == "grammar":
            weights = [0.23, 0.48, 0.29]
        else:
            weights = [0.13, 0.27, 0.60]
    elif column_count == 4:
        weights = [0.18, 0.20, 0.28, 0.34]
    else:
        weights = [1 / column_count] * column_count
    return [available * weight for weight in weights]


def build_table(raw_rows: list[list[str]], available: float):
    column_count = max(len(row) for row in raw_rows)
    normalized = [row + [""] * (column_count - len(row)) for row in raw_rows]
    rendered = []
    for row_index, row in enumerate(normalized):
        style = STYLES["TableHeadLab"] if row_index == 0 else STYLES["TableCellLab"]
        rendered.append([Paragraph(inline_markup(cell), style) for cell in row])
    table = LongTable(
        rendered,
        colWidths=table_widths(raw_rows, available),
        repeatRows=1,
        hAlign="LEFT",
    )
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, colors.HexColor("#F7F9FA")]),
                ("GRID", (0, 0), (-1, -1), 0.35, LINE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return table


def markdown_story(markdown: str, available: float):
    lines = markdown.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("### Group members"))
    lines = lines[start:]
    story = []
    paragraph_buffer: list[str] = []

    def flush_paragraph():
        if paragraph_buffer:
            joined = " ".join(item.strip().rstrip("  ") for item in paragraph_buffer)
            story.append(Paragraph(inline_markup(joined), STYLES["BodyLab"]))
            paragraph_buffer.clear()

    index = 0
    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        if not stripped:
            flush_paragraph()
            index += 1
            continue
        if stripped.startswith("```"):
            flush_paragraph()
            index += 1
            code_lines = []
            while index < len(lines) and not lines[index].strip().startswith("```"):
                code_lines.append(ascii_text(lines[index]))
                index += 1
            story.append(Preformatted("\n".join(code_lines), STYLES["CodeLab"]))
            index += 1
            continue
        if stripped.startswith("|") and index + 1 < len(lines):
            separator = lines[index + 1].strip()
            if separator.startswith("|") and re.fullmatch(r"[|:\- ]+", separator):
                flush_paragraph()
                rows = []
                rows.append([cell.strip() for cell in stripped.strip("|").split("|")])
                index += 2
                while index < len(lines) and lines[index].strip().startswith("|"):
                    rows.append([cell.strip() for cell in lines[index].strip().strip("|").split("|")])
                    index += 1
                story.extend([build_table(rows, available), Spacer(1, 4)])
                continue
        heading = re.match(r"^(#{1,3})\s+(.+)$", stripped)
        if heading:
            flush_paragraph()
            level = len(heading.group(1))
            style_name = {1: "H1Lab", 2: "H2Lab", 3: "H3Lab"}[level]
            story.append(Paragraph(inline_markup(heading.group(2)), STYLES[style_name]))
            index += 1
            continue
        if stripped.startswith(">"):
            flush_paragraph()
            quote_lines = []
            while index < len(lines) and lines[index].strip().startswith(">"):
                quote_lines.append(lines[index].strip()[1:].strip())
                index += 1
            story.append(Paragraph(inline_markup(" ".join(quote_lines)), STYLES["QuoteLab"]))
            continue
        bullet = re.match(r"^[-*]\s+(.+)$", stripped)
        numbered = re.match(r"^(\d+)\.\s+(.+)$", stripped)
        if bullet or numbered:
            flush_paragraph()
            if bullet:
                prefix, content = "-", bullet.group(1)
            else:
                prefix, content = f"{numbered.group(1)}.", numbered.group(2)
            story.append(
                Paragraph(
                    f"<b>{html.escape(prefix)}</b> {inline_markup(content)}",
                    STYLES["ListLab"],
                )
            )
            index += 1
            continue
        paragraph_buffer.append(stripped)
        index += 1
    flush_paragraph()
    return story


def build_pdf():
    page_width, page_height = A4
    left = right = 18 * mm
    top = 21 * mm
    bottom = 23 * mm
    doc = BaseDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        leftMargin=left,
        rightMargin=right,
        topMargin=top,
        bottomMargin=bottom,
        title="CCS 3207 Group Lab 2 - Shared Test Record",
        author="CCS 3207 Lab Group",
        subject="jacc grammar, parser traces, and review experiment",
    )
    frame = Frame(left, bottom, page_width - left - right, page_height - top - bottom, id="main")
    doc.addPageTemplates([PageTemplate(id="Lab", frames=[frame], onPage=header_footer)])
    source_text = SOURCE.read_text(encoding="utf-8")
    story = cover_story()
    story.extend(markdown_story(source_text, page_width - left - right))
    doc.build(story)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    build_pdf()
