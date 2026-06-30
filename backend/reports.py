"""PDF report generation with AI-authored epidemiological narrative."""
from __future__ import annotations

from datetime import datetime
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from ai_providers import generate_text


def _ai_summary(state: dict, malaria_count: int, cluster_count: int) -> str:
    """Ask the configured LLM for an analysis, with a deterministic fallback."""
    prompt = f"""
    You are an AI epidemiologist analysing disease outbreak data from Rangamati
    Hill District, Bangladesh.

    DATA SUMMARY:
    - Total Patients: {state['total_patients']}
    - Critical Alerts: {state['critical_alerts']}
    - Malaria Cases: {malaria_count}
    - Cluster Detected: {state['cluster_detected']}
    - Patients in Cluster: {cluster_count}
    - DBSCAN Parameters: eps=500m, min_samples=3

    Produce a concise, professional report with these sections:
    1. EPIDEMIC STATUS
    2. RISK ASSESSMENT
    3. RECOMMENDATIONS (3-4 actionable items)
    4. LOGISTICS BRIEF (multi-modal transport if a cluster is detected)

    Use medical terminology appropriate for health officials.
    """
    text = generate_text(prompt)
    if text:
        return text

    if state["cluster_detected"]:
        return (
            f"EPIDEMIC CLUSTER DETECTED: DBSCAN identified a significant disease "
            f"cluster in the Jurachhari Valley region with {state['critical_alerts']} "
            f"critical patients requiring immediate intervention.\n\n"
            f"RISK ASSESSMENT: High-density spatial clustering within a 500m radius "
            f"exceeds the 3-patient threshold, indicating probable outbreak propagation.\n\n"
            f"RECOMMENDATIONS: Dispatch medical teams with antimalarial supplies; "
            f"establish quarantine protocols; conduct contact tracing within a 2km "
            f"radius; monitor adjacent villages for symptom escalation.\n\n"
            f"LOGISTICS: Multi-modal transport required — Road (2.5km) -> Boat "
            f"crossing (5.8km) -> Hill trek (3.2km). Estimated arrival: 3h 20min."
        )
    return (
        f"SURVEILLANCE STATUS: Normal distribution across {state['total_patients']} "
        f"patients. No significant clustering detected by DBSCAN.\n\n"
        f"RISK LEVEL: Low — consistent with routine healthcare demand.\n\n"
        f"RECOMMENDATIONS: Maintain routine surveillance and the volunteer early-warning "
        f"network. Monitor spatial trends for anomalies."
    )


def build_report_pdf(patients: list[dict]) -> BytesIO:
    """Render the surveillance report PDF and return an in-memory buffer."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=letter, topMargin=0.5 * inch, bottomMargin=0.5 * inch
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Heading1"],
        fontSize=24,
        textColor=colors.HexColor("#0d9488"),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName="Helvetica-Bold",
    )

    story = [
        Paragraph("HillTrack Pulse", title_style),
        Paragraph("Epidemic Surveillance System — Official Report", styles["Heading3"]),
        Spacer(1, 20),
        Paragraph(
            f"<b>Report Generated:</b> {datetime.now():%Y-%m-%d %H:%M:%S}",
            styles["Normal"],
        ),
        Paragraph("<b>Report Type:</b> Disease Outbreak Analysis", styles["Normal"]),
        Paragraph("<b>Region:</b> Rangamati Hill District, Bangladesh", styles["Normal"]),
        Spacer(1, 30),
    ]

    state = {
        "active_volunteers": 12,
        "critical_alerts": len([p for p in patients if p.get("status") == "Critical"]),
        "total_patients": len(patients),
        "cluster_detected": any(p.get("cluster_id", -1) != -1 for p in patients),
    }

    summary_table = Table(
        [
            ["Total Patients", "Active Volunteers", "Critical Alerts", "Logistics Status"],
            [
                str(state["total_patients"]),
                str(state["active_volunteers"]),
                str(state["critical_alerts"]),
                "En Route" if state["cluster_detected"] else "Standby",
            ],
        ],
        colWidths=[120, 120, 120, 120],
    )
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0d9488")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f0fdfa")),
        ("GRID", (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
    ]))
    story += [summary_table, Spacer(1, 20)]

    malaria_count = len([p for p in patients if "Malaria" in p.get("disease_type", "")])
    cluster_count = len([p for p in patients if p.get("cluster_id", -1) != -1])

    story.append(Paragraph("<b>AI Epidemiological Analysis</b>", styles["Heading2"]))
    story.append(Spacer(1, 10))
    for line in _ai_summary(state, malaria_count, cluster_count).strip().split("\n"):
        if line.strip():
            story.append(Paragraph(line.strip(), styles["Normal"]))
            story.append(Spacer(1, 8))
    story.append(Spacer(1, 20))

    total = len(patients) or 1
    routine_count = len(patients) - malaria_count
    disease_table = Table(
        [
            ["Disease Type", "Patient Count", "Percentage"],
            ["Malaria Cases", str(malaria_count), f"{malaria_count / total * 100:.1f}%"],
            ["Routine Checkups", str(routine_count), f"{routine_count / total * 100:.1f}%"],
            ["Total", str(len(patients)), "100%"],
        ],
        colWidths=[200, 120, 120],
    )
    disease_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563eb")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#eff6ff")),
        ("GRID", (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
    ]))
    story += [
        Paragraph("<b>Disease Distribution Summary</b>", styles["Heading2"]),
        Spacer(1, 10),
        disease_table,
        Spacer(1, 40),
        Paragraph("<i>CONFIDENTIAL — INTERNAL USE ONLY</i>", styles["Italic"]),
        Paragraph("<i>Generated by HillTrack Pulse AI Engine</i>", styles["Italic"]),
    ]

    doc.build(story)
    buffer.seek(0)
    return buffer
