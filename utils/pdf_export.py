from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
    Image
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, black
from reportlab.lib.enums import TA_CENTER
from io import BytesIO
import re


# helper
def md_to_rl(text):
    """
    Convert markdown **bold** menjadi <b> untuk ReportLab
    """
    if not text:
        return text

    # **text** -> <b>text</b>
    text = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", text)

    return text

def wrap_content(flowables):
    """
    Membuat container tengah supaya semua teks sejajar rapi
    """
    table = Table(
        [[None, flowables, None]],
        colWidths=[15*mm, 160*mm, 15*mm]
    )

    table.setStyle(TableStyle([
        ("VALIGN", (1,0), (1,0), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 0),
        ("RIGHTPADDING", (0,0), (-1,-1), 0),
        ("TOPPADDING", (0,0), (-1,-1), 0),
        ("BOTTOMPADDING", (0,0), (-1,-1), 0),
    ]))

    return table

def generate_strategy_pdf(kategori, pred, trend, result):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=25,
        rightMargin=25,
        topMargin=28,
        bottomMargin=24,
        title="Doc Recomendation"
    )

    styles = getSampleStyleSheet()

    # ================= STYLES =================

    title_style = ParagraphStyle(
        name="Title",
        fontSize=16,
        leading=20,
        alignment=TA_CENTER,
        spaceAfter=4,
        textColor=black,
    )

    subtitle_style = ParagraphStyle(
        name="Subtitle",
        fontSize=10,
        alignment=TA_CENTER,
        textColor=HexColor("#555555"),
        spaceAfter=10,
    )

    info_style = ParagraphStyle(
        name="Info",
        fontSize=10,
        alignment=TA_CENTER,
        spaceAfter=12,
        textColor=HexColor("#333333"),
    )

    section_title = ParagraphStyle(
        name="Section",
        fontSize=12,
        leading=14,
        textColor=black,
        spaceAfter=6,
    )

    body = ParagraphStyle(
        name="Body",
        fontSize=10,
        leading=14,
        leftIndent=20,
        textColor=HexColor("#222222"),
    )

    bullet = ParagraphStyle(
        name="Bullet",
        fontSize=10,
        leading=13,
        leftIndent=20, ###### 
        spaceAfter=3,
    )
    
    strategy_body = ParagraphStyle(
        name="StrategyBody",
        fontSize=10,
        leading=14,
        leftIndent=31,   ##
        spaceBefore=2,
        spaceAfter=2,
    )

    strategy_highlight = ParagraphStyle(
        name="StrategyHighlight",
        fontSize=10,
        leading=13,
        # backColor=HexColor("#f5f5f5"),
        borderPadding=6,
        leftIndent=31,   # ikut masuk
        spaceBefore=2,
    )

    highlight = ParagraphStyle(
        name="Highlight",
        fontSize=10,
        leading=13,
        # backColor=HexColor("#f5f5f5"),
        borderPadding=6,
        spaceBefore=2,
        spaceAfter=6,
        leftIndent=31,
    )
    
    step_bullet = ParagraphStyle(
        name="StepBullet",
        fontSize=10,
        leading=13,
        leftIndent=44,        # s
        firstLineIndent=-12,  
        spaceAfter=3,
    )

    elements = []

    # ================= HEADER =================

    elements.append(
        Paragraph("<b>Rekomendasi Strategi Digital Marketing</b>", title_style)
    )

    elements.append(
        Paragraph(
            f"Rekomendasi otomatis berbasis forecasting & analisis data - Kategori {kategori}",
            subtitle_style,
        )
    )

    elements.append(
        HRFlowable(width="100%", thickness=1, color=HexColor("#999999"))
    )

    elements.append(Spacer(1, 8))

    info_text = f"""
    <b>Kategori:</b> {kategori}
    &nbsp;&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp;
    <b>Prediksi:</b> {pred:.2f}% ({trend})
    """

    elements.append(Paragraph(info_text, info_style))

    # ================= HELPER SECTION =================

    def section_with_icon(title, items, icon_path="icon_eksport.png"):

    # ===== HEADER (ICON + TITLE) =====
        icon = Image(icon_path, width=14, height=14)

        header = Table(
            [[icon, Paragraph(f"<b>{title}</b>", section_title)]],
            colWidths=[16, 430],
        )

        header.setStyle(TableStyle([
            ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
            ("LEFTPADDING", (0,0), (-1,-1), 0),
            ("RIGHTPADDING", (0,0), (-1,-1), 0),
        ]))

        elements.append(header)
        elements.append(Spacer(1,4))

        # ===== BULLETS (FULL WIDTH — TANPA OFFSET ICON) =====
        for text in items:
            elements.append(Paragraph(f"• {text}", bullet))

        elements.append(Spacer(1,8))
        
    # ================= KONDISI BISNIS =================

    section_with_icon(
        "Kondisi Bisnis",
        result["diagnosis"][:4],
    )

    # ================= DAMPAK =================

    section_with_icon(
        "Potensi Dampak Marketing",
        result["marketing_impacts"][:3],
    )

    # ================= STRATEGI =================

    section_with_icon(
        "Rekomendasi Strategi Digital Marketing",
        [],
    )

    for i, strat in enumerate(result["strategies"][:3], 1):

        elements.append(
            Paragraph(f"<b>{i}. {strat['title']}</b>", body)
        )

        # Dampak
        elements.append(
            Paragraph(f"<b>Dampak:</b> {strat['impact']}", strategy_highlight)
        )

        # Langkah
        elements.append(Paragraph("<b>Langkah Eksekusi:</b>", strategy_body))

        for idx, step in enumerate(strat["steps"]):
            letter = chr(97 + idx)   # a,b,c,d
            elements.append(
                Paragraph(f"{letter}. {step}", step_bullet)
            )

        # 
        elements.append(
            Paragraph(
                f"<b>Contoh:</b> {md_to_rl(strat['example'])}",
                highlight
            )
        )

        elements.append(Spacer(1, 6))

    # ================= BUILD =================

    doc.build([wrap_content(elements)])

    buffer.seek(0)
    return buffer