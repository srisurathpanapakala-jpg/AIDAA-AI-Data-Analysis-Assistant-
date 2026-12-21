from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak,
    Table,
    TableStyle,
    Image,
)

from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter

from io import BytesIO

import pandas as pd
import plotly.express as px
import tempfile


def generate_pdf(
    df,
    schema,
    insights,
    history,
    domain="general",
):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=20,
    )

    styles = getSampleStyleSheet()

    elements = []

    # =========================================================
    # COVER PAGE
    # =========================================================
    elements.append(Spacer(1, 180))

    elements.append(
        Paragraph(
            "<b><font size=28>AIDAA Analytics Report</font></b>",
            styles["Title"],
        )
    )

    elements.append(Spacer(1, 30))

    elements.append(
        Paragraph(
            "<font size=16>AI-Powered Business Intelligence Platform</font>",
            styles["BodyText"],
        )
    )

    elements.append(Spacer(1, 20))

    elements.append(
        Paragraph(
            f"<font size=12>Domain: {domain.upper()}</font>",
            styles["BodyText"],
        )
    )

    elements.append(PageBreak())

    # =========================================================
    # TITLE
    # =========================================================
    title = Paragraph(
        "<b><font size=22>AIDAA Analytics Report</font></b>",
        styles["Title"],
    )

    elements.append(title)

    elements.append(Spacer(1, 20))

    # =========================================================
    # EXECUTIVE SUMMARY
    # =========================================================
    elements.append(
        Paragraph(
            "<b><font size=16>Executive Summary</font></b>",
            styles["Heading2"],
        )
    )

    total_rows = len(df)
    total_cols = len(df.columns)

    numeric_cols = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_cols = df.select_dtypes(
        include="object"
    ).columns.tolist()

    summary = f"""
    <font size=11>
    This AI-generated analytics report contains insights from a dataset
    with <b>{total_rows:,}</b> rows and
    <b>{total_cols}</b> columns.

    The dataset belongs to the
    <b>{domain.upper()}</b> domain.

    Numeric Columns: {len(numeric_cols)} <br/>
    Categorical Columns: {len(categorical_cols)} <br/>

    The report includes:
    KPI analysis,
    AI insights,
    trends,
    anomalies,
    and business intelligence summaries.
    </font>
    """

    elements.append(
        Paragraph(summary, styles["BodyText"])
    )

    elements.append(Spacer(1, 20))

    # =========================================================
    # KPI SECTION
    # =========================================================
    elements.append(
        Paragraph(
            "<b><font size=16>Key KPIs</font></b>",
            styles["Heading2"],
        )
    )

    kpi_data = [["Metric", "Value"]]

    for col in numeric_cols[:5]:

        try:

            value = round(
                float(df[col].sum()),
                2,
            )

            kpi_data.append(
                [col, f"{value:,.2f}"]
            )

        except Exception:
            pass

    kpi_table = Table(
        kpi_data,
        colWidths=[220, 220],
    )

    kpi_table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#0f172a"),
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white,
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    1,
                    colors.grey,
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold",
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, 0),
                    10,
                ),
            ]
        )
    )

    elements.append(kpi_table)

    elements.append(Spacer(1, 25))

    # =========================================================
    # DATASET OVERVIEW
    # =========================================================
    elements.append(
        Paragraph(
            "<b><font size=16>Dataset Overview</font></b>",
            styles["Heading2"],
        )
    )

    overview = [
        ["Rows", str(total_rows)],
        ["Columns", str(total_cols)],
        [
            "Missing Values",
            str(df.isna().sum().sum()),
        ],
        [
            "Duplicate Rows",
            str(df.duplicated().sum()),
        ],
    ]

    overview_table = Table(
        overview,
        colWidths=[220, 220],
    )

    overview_table.setStyle(
        TableStyle(
            [
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    1,
                    colors.grey,
                ),
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, -1),
                    colors.whitesmoke,
                ),
            ]
        )
    )

    elements.append(overview_table)

    elements.append(Spacer(1, 25))

    # =========================================================
    # AI INSIGHTS
    # =========================================================
    elements.append(
        Paragraph(
            "<b><font size=16>AI Insights</font></b>",
            styles["Heading2"],
        )
    )

    if insights:

        insight_para = Paragraph(
            f"<font size=11>{insights}</font>",
            styles["BodyText"],
        )

        elements.append(insight_para)

    else:

        elements.append(
            Paragraph(
                "No insights generated.",
                styles["BodyText"],
            )
        )

    elements.append(Spacer(1, 25))

    # =========================================================
    # VISUAL ANALYTICS
    # =========================================================
    elements.append(
        Paragraph(
            "<b><font size=16>Visual Analytics</font></b>",
            styles["Heading2"],
        )
    )

    try:

        if categorical_cols and numeric_cols:

            chart_df = (
                df.groupby(categorical_cols[0])[numeric_cols[0]]
                .sum()
                .reset_index()
                .head(10)
            )

            fig = px.bar(
                chart_df,
                x=categorical_cols[0],
                y=numeric_cols[0],
                title=f"{numeric_cols[0]} by {categorical_cols[0]}",
            )

            tmp = tempfile.NamedTemporaryFile(
                suffix=".png",
                delete=False,
            )

            fig.write_image(
                tmp.name,
                width=900,
                height=500,
            )

            elements.append(
                Image(
                    tmp.name,
                    width=500,
                    height=280,
                )
            )

    except Exception as e:

        elements.append(
            Paragraph(
                f"Chart generation failed: {e}",
                styles["BodyText"],
            )
        )

    elements.append(Spacer(1, 25))

    # =========================================================
    # ANOMALY DETECTION
    # =========================================================
    elements.append(
        Paragraph(
            "<b><font size=16>Anomaly Detection</font></b>",
            styles["Heading2"],
        )
    )

    for col in numeric_cols[:2]:

        try:

            s = df[col].dropna()

            z = (s - s.mean()) / s.std()

            anomalies = df[z.abs() > 3]

            elements.append(
                Paragraph(
                    f"{col}: {len(anomalies)} anomalies detected.",
                    styles["BodyText"],
                )
            )

        except Exception:
            pass

    elements.append(Spacer(1, 25))

    # =========================================================
    # SCHEMA
    # =========================================================
    elements.append(
        Paragraph(
            "<b><font size=16>Dataset Schema</font></b>",
            styles["Heading2"],
        )
    )

    schema_data = [
        [
            "Column",
            "Role",
            "Missing %",
        ]
    ]

    for col, meta in schema.items():

        schema_data.append(
            [
                col,
                str(meta.get("role", "")),
                str(
                    round(
                        meta.get(
                            "missing_pct",
                            0,
                        ),
                        2,
                    )
                ),
            ]
        )

    schema_table = Table(
        schema_data,
        colWidths=[180, 140, 120],
    )

    schema_table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#0f172a"),
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white,
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    1,
                    colors.grey,
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold",
                ),
            ]
        )
    )

    elements.append(schema_table)

    elements.append(Spacer(1, 25))

    # =========================================================
    # QUERY HISTORY
    # =========================================================
    elements.append(
        Paragraph(
            "<b><font size=16>Query History</font></b>",
            styles["Heading2"],
        )
    )

    if history:

        for h in history:

            q = h.get("question", "")

            elements.append(
                Paragraph(
                    f"<b>Q:</b> {q}",
                    styles["BodyText"],
                )
            )

            elements.append(
                Spacer(1, 8)
            )

    else:

        elements.append(
            Paragraph(
                "No query history found.",
                styles["BodyText"],
            )
        )

    elements.append(Spacer(1, 25))

    # =========================================================
    # BUSINESS RECOMMENDATIONS
    # =========================================================
    elements.append(
        Paragraph(
            "<b><font size=16>Business Recommendations</font></b>",
            styles["Heading2"],
        )
    )

    recommendations = """
    • Focus marketing efforts on high-performing categories.<br/>
    • Monitor anomaly-heavy metrics regularly.<br/>
    • Improve inventory planning using forecasting.<br/>
    • Optimize operations in low-performing regions.<br/>
    • Use AI insights for strategic decision-making.
    """

    elements.append(
        Paragraph(
            recommendations,
            styles["BodyText"],
        )
    )

    elements.append(Spacer(1, 25))

    # =========================================================
    # FOOTER
    # =========================================================
    elements.append(
        Paragraph(
            """
            <font size=10 color=grey>
            Generated automatically by AIDAA —
            AI Powered Intelligent Data Analytics Platform.
            </font>
            """,
            styles["BodyText"],
        )
    )

    # =========================================================
    # BUILD PDF
    # =========================================================
    doc.build(elements)

    pdf = buffer.getvalue()

    buffer.close()

    return pdf