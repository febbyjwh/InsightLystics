from html import escape
from io import BytesIO
import math
from pathlib import Path
import re

from reportlab.lib.colors import HexColor, black
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (
    HRFlowable,
    Image,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


LEFT_MARGIN = 25
RIGHT_MARGIN = 25
TOP_MARGIN = 28
BOTTOM_MARGIN = 24
MISSING_VALUE = "Tidak tersedia"


def md_to_rl(text):
    """Convert markdown bold markers to ReportLab paragraph markup."""
    if text is None:
        return ""
    escaped = escape(str(text))
    return re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", escaped)


def _text(value, fallback=""):
    if value is None:
        return fallback
    result = str(value).strip()
    return result if result else fallback


def _number_value(value):
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return number if math.isfinite(number) else None


def _format_prediction(value):
    number = _number_value(value)
    return f"{number:.2f}%" if number is not None else MISSING_VALUE


def _items(value):
    if isinstance(value, str):
        return [value] if value.strip() else []
    if isinstance(value, (list, tuple)):
        return [
            item
            for item in value
            if item is not None and str(item).strip()
        ]
    return []


def _display_item(item):
    if isinstance(item, dict):
        for key in ("description", "impact", "text", "title"):
            if item.get(key):
                return _text(item[key])
        return ""
    return _text(item)


def _load_icon(icon_style):
    icon_path = Path(__file__).resolve().parents[1] / "icon_eksport.png"
    try:
        resolved_path = icon_path.resolve(strict=True)
        ImageReader(str(resolved_path)).getSize()
        return Image(str(resolved_path), width=12, height=12)
    except (OSError, TypeError, ValueError):
        return Paragraph("•", icon_style)


def generate_strategy_pdf(kategori, pred, trend, result, report_context=None):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=LEFT_MARGIN,
        rightMargin=RIGHT_MARGIN,
        topMargin=TOP_MARGIN,
        bottomMargin=BOTTOM_MARGIN,
        title="Rekomendasi Strategi Digital Marketing",
    )
    content_width = A4[0] - LEFT_MARGIN - RIGHT_MARGIN

    title_style = ParagraphStyle(
        "ReportTitle",
        fontSize=16,
        leading=20,
        alignment=TA_CENTER,
        spaceAfter=3,
        textColor=black,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        fontSize=9,
        leading=12,
        alignment=TA_CENTER,
        spaceAfter=5,
        textColor=HexColor("#666666"),
    )
    info_style = ParagraphStyle(
        "ReportInfo",
        fontSize=9,
        leading=12,
        alignment=TA_CENTER,
        spaceAfter=8,
        textColor=HexColor("#333333"),
    )
    section_style = ParagraphStyle(
        "ReportSection",
        fontSize=11,
        leading=14,
        spaceBefore=5,
        spaceAfter=3,
        textColor=black,
    )
    bullet_style = ParagraphStyle(
        "ReportBullet",
        fontSize=9.5,
        leading=12.5,
        leftIndent=16,
        firstLineIndent=-9,
        spaceAfter=1.5,
        splitLongWords=1,
        textColor=HexColor("#222222"),
    )
    strategy_title_style = ParagraphStyle(
        "ReportStrategyTitle",
        fontSize=10,
        leading=13,
        leftIndent=16,
        spaceBefore=3,
        spaceAfter=1,
        splitLongWords=1,
        textColor=black,
    )
    strategy_text_style = ParagraphStyle(
        "ReportStrategyText",
        fontSize=9.5,
        leading=12.5,
        leftIndent=28,
        spaceAfter=1,
        splitLongWords=1,
        textColor=HexColor("#222222"),
    )
    step_style = ParagraphStyle(
        "ReportStrategyStep",
        fontSize=9.5,
        leading=12.5,
        leftIndent=42,
        firstLineIndent=-12,
        spaceAfter=1,
        splitLongWords=1,
        textColor=HexColor("#222222"),
    )
    icon_style = ParagraphStyle(
        "ReportIconFallback",
        fontSize=11,
        leading=12,
        textColor=HexColor("#3568d4"),
    )

    elements = [
        Paragraph(
            "<b>Rekomendasi Strategi Digital Marketing</b>",
            title_style,
        ),
        Paragraph(
            "Rekomendasi otomatis berbasis forecasting &amp; analisis data"
            f" - Kategori {md_to_rl(_text(kategori))}",
            subtitle_style,
        ),
    ]

    info_text = (
        f"<b>Kategori:</b> {md_to_rl(_text(kategori))}"
        "&nbsp;&nbsp;|&nbsp;&nbsp;"
        f"<b>Prediksi:</b> {md_to_rl(_format_prediction(pred))}"
        f" ({md_to_rl(_text(trend))})"
    )
    elements.extend(
        [
            Paragraph(info_text, info_style),
            HRFlowable(width="100%", thickness=0.8, color=HexColor("#aeb6c2")),
            Spacer(1, 5),
        ]
    )

    def add_section(title):
        header = Table(
            [
                [
                    _load_icon(icon_style),
                    Paragraph(f"<b>{md_to_rl(title)}</b>", section_style),
                ]
            ],
            colWidths=[15, content_width - 15],
            hAlign="LEFT",
        )
        header.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                    ("TOPPADDING", (0, 0), (-1, -1), 0),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                ]
            )
        )
        header.keepWithNext = 1
        elements.append(header)

    def add_bullets(values, limit):
        for item in _items(values)[:limit]:
            text = _display_item(item)
            if text:
                elements.append(Paragraph(f"• {md_to_rl(text)}", bullet_style))

    data = result if isinstance(result, dict) else {}

    add_section("Kondisi Bisnis")
    add_bullets(data.get("diagnosis"), 4)

    add_section("Potensi Dampak Marketing")
    add_bullets(data.get("marketing_impacts"), 3)

    add_section("Rekomendasi Strategi Digital Marketing")
    strategies = [
        item
        for item in _items(data.get("strategies"))
        if isinstance(item, dict)
    ][:3]

    for index, strategy in enumerate(strategies, 1):
        title = _text(strategy.get("title"))
        if not title:
            continue

        priority_value = _number_value(strategy.get("priority"))
        priority = (
            str(int(priority_value))
            if priority_value is not None
            and priority_value > 0
            and priority_value.is_integer()
            else str(index)
        )
        title_paragraph = Paragraph(
            f"<b>{priority}. {md_to_rl(title)}</b>",
            strategy_title_style,
        )
        title_paragraph.keepWithNext = 1
        elements.append(title_paragraph)

        impact = _text(strategy.get("impact"))
        if impact:
            elements.append(
                Paragraph(
                    f"<b>Dampak:</b> {md_to_rl(impact)}",
                    strategy_text_style,
                )
            )

        steps = _items(strategy.get("steps"))
        if steps:
            step_heading = Paragraph(
                "<b>Langkah Eksekusi:</b>",
                strategy_text_style,
            )
            step_heading.keepWithNext = 1
            elements.append(step_heading)
            for step_index, step in enumerate(steps, 1):
                letter = chr(96 + step_index) if step_index <= 26 else str(step_index)
                elements.append(
                    Paragraph(f"{letter}. {md_to_rl(step)}", step_style)
                )

        example = _text(strategy.get("example"))
        if example:
            elements.append(
                Paragraph(
                    f"<b>Contoh:</b> {md_to_rl(example)}",
                    strategy_text_style,
                )
            )
        elements.append(Spacer(1, 3))

    doc.build(elements)
    buffer.seek(0)
    return buffer
