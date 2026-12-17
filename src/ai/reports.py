
from io import BytesIO
import pandas as pd


def prepare_report_dataframe(records):
    """Prepare incident records for export."""
    if not records:
        return pd.DataFrame()

    df = pd.DataFrame(records)

    preferred_columns = [
        "id",
        "created_at",
        "description",
        "category",
        "location",
        "priority",
        "status",
    ]

    available = [col for col in preferred_columns if col in df.columns]
    remaining = [col for col in df.columns if col not in available]

    return df[available + remaining]


def export_to_csv(df):
    """Generate CSV file in memory."""
    return df.to_csv(index=False).encode("utf-8-sig")


def export_to_pdf(df, title="ATHAR AI Incident Report"):
    """Generate a simple PDF report."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import landscape, A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
    )

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=25,
        leftMargin=25,
        topMargin=30,
        bottomMargin=30,
    )

    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph(title, styles["Title"]))
    elements.append(Spacer(1, 12))
    elements.append(
        Paragraph(f"Total reports: {len(df)}", styles["Normal"])
    )
    elements.append(Spacer(1, 15))

    if df.empty:
        elements.append(Paragraph("No reports available.", styles["Normal"]))
    else:
        export_df = df.head(100).fillna("")

        headers = [str(col) for col in export_df.columns]
        rows = [headers]

        for _, row in export_df.iterrows():
            rows.append([
                str(value)[:120]
                for value in row.tolist()
            ])

        table = Table(rows, repeatRows=1)

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#172554")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                colors.HexColor("#EFF6FF"),
            ]),
        ]))

        elements.append(table)

        if len(df) > 100:
            elements.append(Spacer(1, 10))
            elements.append(
                Paragraph(
                    "Note: PDF table displays the first 100 records. "
                    "Export CSV for the complete dataset.",
                    styles["Italic"],
                )
            )

    document.build(elements)

    buffer.seek(0)
    return buffer.getvalue()
