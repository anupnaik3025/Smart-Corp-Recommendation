from datetime import datetime, timezone
import io
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def build_recommendation_pdf(report_data):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#1B4332"),
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#4B5563"),
        spaceAfter=12,
    )
    section_style = ParagraphStyle(
        "SectionHeader",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#2D6A4F"),
        spaceBefore=10,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "BodyTextCustom",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#1F2937"),
    )
    disclaimer_style = ParagraphStyle(
        "DisclaimerStyle",
        parent=styles["Normal"],
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#7C2D12"),
    )

    elements = []
    generated_at = report_data.get("created_at") or datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    farmer_name = report_data.get("user_name") or "Farmer"
    farmer_email = report_data.get("user_email") or "Not provided"
    location = report_data.get("location") or "Not specified"

    elements.append(Paragraph("Smart Crop Advisor - Crop Recommendation Report", title_style))
    elements.append(
        Paragraph(
            f"Generated: {generated_at} | Farmer: {farmer_name} ({farmer_email}) | Location: {location}",
            subtitle_style,
        )
    )

    elements.append(Paragraph("1. Soil & Environmental Input Parameters", section_style))
    inputs = report_data.get("inputs", {})
    input_rows = [
        ["Parameter", "Measured Value", "Unit"],
        ["Nitrogen (N)", str(inputs.get("N", "")), "kg/ha"],
        ["Phosphorus (P)", str(inputs.get("P", "")), "kg/ha"],
        ["Potassium (K)", str(inputs.get("K", "")), "kg/ha"],
        ["Temperature", str(inputs.get("temperature", "")), "C"],
        ["Relative Humidity", str(inputs.get("humidity", "")), "%"],
        ["Soil pH", str(inputs.get("ph", "")), "pH"],
        ["Rainfall", str(inputs.get("rainfall", "")), "mm"],
    ]
    input_table = Table(input_rows, colWidths=[70 * mm, 55 * mm, 45 * mm])
    input_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2D6A4F")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F9F4")]),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(input_table)
    elements.append(Spacer(1, 8))

    elements.append(
        Paragraph("2. Machine Learning Prediction (Random Forest Classifier)", section_style)
    )
    predicted_crop = str(report_data.get("recommended_crop", "")).title()
    confidence_percent = report_data.get("confidence_percent", 0)
    elements.append(
        Paragraph(
            f"<b>ML Prediction:</b> {predicted_crop} (Model Confidence: {confidence_percent}%)",
            body_style,
        )
    )
    elements.append(Spacer(1, 4))

    top_rows = [["Rank", "Predicted Crop (ML Prediction)", "Confidence"]]
    for item in report_data.get("top_predictions", []):
        top_rows.append(
            [
                f"#{item.get('rank', '')}",
                str(item.get("crop", "")).title(),
                f"{item.get('confidence_percent', 0)}%",
            ]
        )
    top_table = Table(top_rows, colWidths=[30 * mm, 95 * mm, 45 * mm])
    top_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#40916C")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F9F4")]),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(top_table)
    elements.append(Spacer(1, 8))

    crop_info = report_data.get("crop_info") or {}
    if crop_info:
        elements.append(
            Paragraph("3. General Crop Advisory (Informational Profile)", section_style)
        )
        elements.append(
            Paragraph(
                f"<b>Crop:</b> {crop_info.get('display_name', predicted_crop)} "
                f"({crop_info.get('category', 'Crop')})",
                body_style,
            )
        )
        elements.append(
            Paragraph(f"<b>Description:</b> {crop_info.get('description', '')}", body_style)
        )
        elements.append(
            Paragraph(
                f"<b>Growing Season:</b> {crop_info.get('growing_season', '')}", body_style
            )
        )
        elements.append(
            Paragraph(
                f"<b>Estimated Duration:</b> {crop_info.get('estimated_duration', '')}",
                body_style,
            )
        )
        elements.append(
            Paragraph(
                f"<b>Soil Suitability:</b> {crop_info.get('soil_suitability', '')}",
                body_style,
            )
        )
        elements.append(Spacer(1, 8))

    guidance = report_data.get("fertilizer_guidance") or {}
    observations = guidance.get("observations") or []
    if observations:
        elements.append(
            Paragraph("4. General Nutrient & Soil Guidance (Non-Dosage)", section_style)
        )
        for obs in observations:
            elements.append(
                Paragraph(
                    f"<b>{obs.get('nutrient')} ({obs.get('status')}):</b> {obs.get('guidance')}",
                    body_style,
                )
            )
            elements.append(Spacer(1, 3))

    elements.append(Spacer(1, 10))
    disclaimer_text = guidance.get("disclaimer") or (
        "All crop predictions are ML predictions based on historical dataset patterns and are not guaranteed yields. "
        "General nutrient guidance does not include fixed chemical dosages. Please confirm with a certified soil "
        "test and consult your local agriculture officer before planting or applying fertilizers."
    )
    disclaimer_table = Table(
        [[Paragraph(f"<b>Important Notice:</b> {disclaimer_text}", disclaimer_style)]],
        colWidths=[170 * mm],
    )
    disclaimer_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FFF7ED")),
                ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#EA580C")),
                ("PADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    elements.append(disclaimer_table)

    doc.build(elements)
    buffer.seek(0)
    return buffer
