
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
)


ACCENT = colors.HexColor("#B78335")
DARK = colors.HexColor("#292824")
LIGHT = colors.HexColor("#F4F1E9")
GREY = colors.HexColor("#666666")


def build_pdf(report):
    """Generate a downloadable PDF company research report."""

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title=f"{report.company_name} - CompanyIQ Research Brief",
        author="CompanyIQ",
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontSize=23,
        leading=28,
        textColor=DARK,
        alignment=TA_LEFT,
        spaceAfter=5,
    ))

    styles.add(ParagraphStyle(
        name="SectionHeading",
        parent=styles["Heading2"],
        fontSize=14,
        leading=18,
        textColor=ACCENT,
        spaceBefore=14,
        spaceAfter=8,
    ))

    styles.add(ParagraphStyle(
        name="BodyCustom",
        parent=styles["BodyText"],
        fontSize=9,
        leading=13,
        textColor=DARK,
        spaceAfter=4,
    ))

    styles.add(ParagraphStyle(
        name="SmallCustom",
        parent=styles["BodyText"],
        fontSize=8,
        leading=11,
        textColor=GREY,
    ))

    styles.add(ParagraphStyle(
        name="TableHeaderCustom",
        parent=styles["BodyText"],
        fontSize=8,
        leading=10,
        textColor=LIGHT,
    ))

    story = []

    def para(value, style="BodyCustom"):
        return Paragraph(escape(str(value or "—")), styles[style])

    def source_links(source_ids):
        links = []

        for source_id in source_ids:
            source = source_map.get(source_id)

            if source:
                url = escape(source.url, {'"': '&quot;'})
                links.append(
                    f'<link href="{url}" color="#B78335">'
                    f'{escape(source_id)}</link>'
                )

        return " · ".join(links) if links else "No sources cited"

    source_map = {
        source.source_id: source
        for source in report.sources
    }

    # Report heading
    story.append(Paragraph(
        "COMPANY<span color='#B78335'>IQ</span>",
        styles["Heading3"]
    ))

    story.append(Paragraph(
        escape(report.company_name),
        styles["ReportTitle"]
    ))

    story.append(Paragraph(
        "Company Intelligence Brief",
        styles["SmallCustom"]
    ))

    story.append(Spacer(1, 12))

    # Company overview
    story.append(Paragraph("1. Company Overview", styles["SectionHeading"]))

    overview_fields = [
        ("Description", report.overview.description),
        ("Industry", report.overview.industry),
        ("Founded", report.overview.founded),
        ("Headquarters", report.overview.headquarters),
        ("Employee Count", report.overview.employee_count),
        ("Locations", report.overview.locations),
        ("Website", report.overview.website),
    ]

    table_data = [[
        para("Category", "TableHeaderCustom"),
        para("Company Details", "TableHeaderCustom"),
        para("Confidence", "TableHeaderCustom"),
        para("Sources", "TableHeaderCustom"),
    ]]

    for label, fact in overview_fields:
        table_data.append([
            para(label),
            para(fact.value),
            para(fact.confidence.upper()),
            Paragraph(source_links(fact.source_ids), styles["SmallCustom"]),
        ])

    overview_table = Table(
        table_data,
        colWidths=[28 * mm, 73 * mm, 24 * mm, 45 * mm],
        repeatRows=1,
        hAlign="LEFT",
    )

    overview_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), DARK),
        ("TEXTCOLOR", (0, 0), (-1, 0), LIGHT),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D8D4CC")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("BACKGROUND", (0, 1), (-1, -1), colors.white),
    ]))

    story.append(overview_table)

    # Decision-makers
    story.append(Paragraph("2. Key Decision-Makers", styles["SectionHeading"]))

    if report.decision_makers:
        for person in report.decision_makers:
            content = [
                Paragraph(f"<b>{escape(person.name)}</b>", styles["BodyCustom"]),
                para(person.designation),
                Paragraph(
                    f"Public contact: {escape(person.public_contact)}",
                    styles["SmallCustom"],
                ),
                Paragraph(
                    f"Sources: {source_links(person.source_ids)}",
                    styles["SmallCustom"],
                ),
                Spacer(1, 7),
            ]

            story.append(KeepTogether(content))
    else:
        story.append(para("No verified decision-makers found."))

    # Recent news
    story.append(Paragraph("3. Recent Company News", styles["SectionHeading"]))

    if report.recent_news:
        for news in report.recent_news:
            news_content = [
                Paragraph(f"<b>{escape(news.headline)}</b>", styles["BodyCustom"]),
                Paragraph(
                    f"Published: {escape(news.date)}",
                    styles["SmallCustom"],
                ),
                para(news.summary),
            ]

            if news.url:
                safe_url = escape(news.url, {'"': '&quot;'})
                news_content.append(Paragraph(
                    f'<link href="{safe_url}" color="#B78335">'
                    "Read full article</link>",
                    styles["SmallCustom"],
                ))

            news_content.append(Paragraph(
                f"Sources: {source_links(news.source_ids)}",
                styles["SmallCustom"],
            ))
            news_content.append(Spacer(1, 10))

            story.append(KeepTogether(news_content))
    else:
        story.append(para("No recent news found."))

    # Talking points
    story.append(Paragraph("4. Suggested Meeting Talking Points", styles["SectionHeading"]))

    for index, point in enumerate(report.talking_points, start=1):
        point_content = [
            Paragraph(
                f"<b>{index}. {escape(point.topic)}</b>",
                styles["BodyCustom"],
            ),
            Paragraph("<b>Why this matters</b>", styles["BodyCustom"]),
            para(point.rationale),
            Paragraph("<b>Suggested question</b>", styles["BodyCustom"]),
            para(point.suggested_question),
            Paragraph(
                f"Sources: {source_links(point.source_ids)}",
                styles["SmallCustom"],
            ),
            Spacer(1, 10),
        ]

        story.append(KeepTogether(point_content))

    # Source directory
    story.append(Paragraph("5. Research Sources", styles["SectionHeading"]))

    for source in report.sources:
        safe_url = escape(source.url, {'"': '&quot;'})

        story.append(Paragraph(
            f'<link href="{safe_url}" color="#B78335">'
            f'{escape(source.source_id)}: {escape(source.title)}'
            '</link>',
            styles["BodyCustom"],
        ))

        story.append(Paragraph(
            f"{escape(source.publisher)} · "
            f"{escape(source.reliability.replace('_', ' ').title())}",
            styles["SmallCustom"],
        ))

        story.append(Spacer(1, 5))

    def add_footer(canvas, document):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(GREY)

        canvas.drawString(
            18 * mm,
            10 * mm,
            "Generated by CompanyIQ | Research Intelligence",
        )

        canvas.drawRightString(
            A4[0] - 18 * mm,
            10 * mm,
            f"Page {document.page}",
        )

        canvas.restoreState()

    doc.build(
        story,
        onFirstPage=add_footer,
        onLaterPages=add_footer,
    )

    buffer.seek(0)
    return buffer.getvalue()
