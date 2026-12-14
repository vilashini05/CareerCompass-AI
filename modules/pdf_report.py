from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable
)


def generate_career_report(
    user_skills,
    recommendations,
    selected_career,
    analysis,
    roadmap
):
    """
    Generate a downloadable PDF career report.
    Returns the PDF as bytes.
    """

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontSize=22,
        leading=28,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#173B66"),
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="SectionHeading",
        parent=styles["Heading2"],
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#173B66"),
        spaceBefore=14,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="ReportBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=14,
        spaceAfter=5
    ))

    styles.add(ParagraphStyle(
        name="SmallNote",
        parent=styles["BodyText"],
        fontSize=8,
        leading=11,
        textColor=colors.grey
    ))

    story = []

    # ---------------- TITLE ----------------

    story.append(Paragraph(
        "CAREERCOMPASS AI",
        styles["ReportTitle"]
    ))

    story.append(Paragraph(
        "AI-Powered Career Intelligence Report",
        styles["Heading3"]
    ))

    story.append(Paragraph(
        f"Generated on: {datetime.now().strftime('%d %B %Y, %I:%M %p')}",
        styles["SmallNote"]
    ))

    story.append(Spacer(1, 10))
    story.append(HRFlowable(
        width="100%",
        color=colors.HexColor("#B7C9DC")
    ))

    # ---------------- SKILLS ----------------

    story.append(Paragraph(
        "1. Resume Skill Analysis",
        styles["SectionHeading"]
    ))

    story.append(Paragraph(
        f"Total skills identified: {len(user_skills)}",
        styles["ReportBody"]
    ))

    if user_skills:
        skills_text = ", ".join(
            escape(skill.title()) for skill in user_skills
        )
    else:
        skills_text = "No skills identified."

    story.append(Paragraph(
        f"<b>Identified skills:</b> {skills_text}",
        styles["ReportBody"]
    ))

    # ---------------- CAREER RECOMMENDATIONS ----------------

    story.append(Paragraph(
        "2. Top Career Recommendations",
        styles["SectionHeading"]
    ))

    career_data = [
        ["Rank", "Career", "Similarity Score"]
    ]

    for index, result in enumerate(recommendations, start=1):
        career_data.append([
            str(index),
            Paragraph(
                escape(result["career"]),
                styles["ReportBody"]
            ),
            f'{result["score"]}%'
        ])

    career_table = Table(
        career_data,
        colWidths=[20 * mm, 95 * mm, 55 * mm],
        repeatRows=1
    )

    career_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#173B66")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#F1F5F9")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))

    story.append(career_table)

    story.append(Paragraph(
        "Similarity scores represent similarity between extracted "
        "resume skills and the sample career profiles. They are not "
        "job selection probabilities.",
        styles["SmallNote"]
    ))

    # ---------------- SELECTED CAREER ----------------

    story.append(Paragraph(
        "3. Selected Target Career",
        styles["SectionHeading"]
    ))

    story.append(Paragraph(
        f"<b>{escape(selected_career)}</b>",
        styles["ReportBody"]
    ))

    # ---------------- SKILL GAP ----------------

    story.append(Paragraph(
        "4. Skill Gap Analysis",
        styles["SectionHeading"]
    ))

    story.append(Paragraph(
        f"Skill coverage: {analysis['coverage']}%",
        styles["ReportBody"]
    ))

    matched_text = (
        ", ".join(escape(skill.title()) for skill in analysis["matched"])
        if analysis["matched"] else "None"
    )

    missing_text = (
        ", ".join(escape(skill.title()) for skill in analysis["missing"])
        if analysis["missing"] else "None"
    )

    story.append(Paragraph(
        f"<b>Matched skills:</b> {matched_text}",
        styles["ReportBody"]
    ))

    story.append(Paragraph(
        f"<b>Missing skills:</b> {missing_text}",
        styles["ReportBody"]
    ))

    # ---------------- LEARNING ROADMAP ----------------

    story.append(Paragraph(
        "5. Personalized Learning Roadmap",
        styles["SectionHeading"]
    ))

    if roadmap:
        for index, item in enumerate(roadmap, start=1):
            story.append(Paragraph(
                f"<b>Step {index}: Learn {escape(item['skill'].title())}</b>",
                styles["ReportBody"]
            ))

            story.append(Paragraph(
                escape(item["suggestion"]),
                styles["ReportBody"]
            ))
    else:
        story.append(Paragraph(
            "No missing skills were identified for this sample career profile.",
            styles["ReportBody"]
        ))

    # ---------------- DISCLAIMER ----------------

    story.append(Spacer(1, 12))
    story.append(HRFlowable(
        width="100%",
        color=colors.HexColor("#B7C9DC")
    ))

    story.append(Paragraph(
        "Disclaimer: This report is generated using the skills extracted "
        "from the supplied resume, sample career profiles and curated "
        "learning suggestions. It is intended as educational guidance, "
        "not a guarantee of employment or career suitability.",
        styles["SmallNote"]
    ))

    # ---------------- FOOTER ----------------

    def add_page_number(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawCentredString(
            A4[0] / 2,
            10 * mm,
            f"CareerCompass AI | Page {doc.page}"
        )
        canvas.restoreState()

    document.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    pdf_bytes = buffer.getvalue()
    buffer.close()

    return pdf_bytes