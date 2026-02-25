from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, black
from reportlab.lib.enums import TA_CENTER
from io import BytesIO


def generate_strategy_pdf(kategori, pred, trend, result):
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=25,
        rightMargin=25,
        topMargin=30,
        bottomMargin=25,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        name="TitleCustom",
        fontSize=16,
        leading=20,
        spaceAfter=10,
        alignment=TA_CENTER,
        textColor=black,
    )

    section_title = ParagraphStyle(
        name="SectionTitle",
        fontSize=12,
        leading=14,
        spaceBefore=12,
        spaceAfter=6,
        textColor=HexColor("#111111"),
        bold=True,
    )

    body = ParagraphStyle(
        name="BodyCustom",
        fontSize=10,
        leading=14,
    )

    elements = []

    # ================= HEADER =================
    elements.append(Paragraph("Strategi Digital Marketing Berbasis AI", title_style))
    elements.append(Spacer(1, 6))

    header_text = f"""
    <b>Kategori:</b> {kategori}<br/>
    <b>Prediksi Pertumbuhan:</b> {pred:.2f}% ({trend})
    """
    elements.append(Paragraph(header_text, body))

    # ================= FORECAST =================
    elements.append(Paragraph("Ringkasan Forecast", section_title))

    forecast_text = f"""
    Bisnis diprediksi akan mengalami <b>{trend}</b>.
    Rekomendasi disusun berdasarkan pola data penjualan dan faktor utama
    yang paling berpengaruh terhadap performa bisnis.
    """
    elements.append(Paragraph(forecast_text, body))

    # ================= KONDISI BISNIS =================
    elements.append(Paragraph("Kondisi Bisnis", section_title))

    for d in result["diagnosis"]:
        elements.append(Paragraph(f"• {d}", body))

    # ================= DAMPAK MARKETING =================
    elements.append(Paragraph("Potensi Dampak Marketing", section_title))

    for imp in result["marketing_impacts"]:
        elements.append(Paragraph(f"• {imp}", body))

    # ================= STRATEGI =================
    elements.append(Paragraph("Strategi Rekomendasi", section_title))

    for i, strat in enumerate(result["strategies"], 1):
        elements.append(Spacer(1, 4))
        elements.append(Paragraph(f"<b>{i}. {strat['title']}</b>", body))
        elements.append(Paragraph(f"<b>Dampak:</b> {strat['impact']}", body))

        elements.append(Paragraph("<b>Langkah Eksekusi:</b>", body))
        for step in strat["steps"]:
            elements.append(Paragraph(f"- {step}", body))

        elements.append(Paragraph(f"<b>Contoh:</b> {strat['example']}", body))

    doc.build(elements)
    buffer.seek(0)
    return buffer