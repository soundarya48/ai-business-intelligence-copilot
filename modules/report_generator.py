import matplotlib

# Use a non-GUI backend for Dash PDF generation
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import io
import pandas as pd

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import PageBreak, KeepTogether
from reportlab.lib.colors import HexColor
from datetime import datetime

def add_page_number(canvas, document):

    canvas.saveState()

    page_number = canvas.getPageNumber()

    canvas.setFont("Helvetica", 9)
    canvas.setFillColor(HexColor("#64748b"))

    canvas.drawString(
        40,
        25,
        "AI Business Intelligence Copilot"
    )

    canvas.drawRightString(
        550,
        25,
        f"Page {page_number}"
    )

    canvas.restoreState()

def get_pdf_styles():

    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="CoverTitle",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=25,
            leading=32,
            alignment=TA_CENTER,
            textColor=HexColor("#1e3a8a"),
            spaceAfter=20
        )
    )

    styles.add(
        ParagraphStyle(
            name="SectionHeading",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=15,
            leading=20,
            textColor=HexColor("#1e40af"),
            spaceBefore=15,
            spaceAfter=10
        )
    )

    styles.add(
        ParagraphStyle(
            name="ReportBody",
            parent=styles["BodyText"],
            fontSize=10,
            leading=15,
            spaceAfter=8
        )
    )

    return styles
  
def create_chart(df, group_column, value_column, title):

    if group_column not in df.columns:
        return None

    if value_column not in df.columns:
        return None

    chart_data = (
        df.groupby(group_column)[value_column]
        .sum()
        .sort_values(ascending=False)
    )

    if chart_data.empty:
        return None

    fig, ax = plt.subplots(figsize=(7, 3.5))

    chart_data.plot(
        kind="bar",
        ax=ax
    )

    ax.set_title(title)
    ax.set_xlabel(group_column)
    ax.set_ylabel(value_column)

    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()

    image_buffer = io.BytesIO()

    fig.savefig(
        image_buffer,
        format="png",
        dpi=120,
        bbox_inches="tight"
    )

    plt.close(fig)

    image_buffer.seek(0)

    return image_buffer


def generate_pdf_report(df, quality_report, recommendations=""):

    from xml.sax.saxutils import escape

    df = df.copy()

    # 1. Clean financial columns
    for col in ["Sales", "Cost"]:
        if col not in df.columns:
            raise ValueError(f"Required column '{col}' is missing.")

        df[col] = pd.to_numeric(
            df[col].astype(str)
            .str.replace(",", "", regex=False)
            .str.replace("₹", "", regex=False)
            .str.strip(),
            errors="coerce"
        )

    df = df.dropna(subset=["Sales", "Cost"])

    if df.empty:
        raise ValueError("No valid financial records available.")

    df["Profit"] = df["Sales"] - df["Cost"]

    # 2. Calculate KPIs
    total_revenue = df["Sales"].sum()
    total_cost = df["Cost"].sum()
    total_profit = df["Profit"].sum()

    profit_margin = (
        total_profit / total_revenue * 100
        if total_revenue > 0 else 0
    )

    total_orders = (
        df["Order_ID"].nunique()
        if "Order_ID" in df.columns else len(df)
    )

    if "Customer" in df.columns:
        total_customers = df["Customer"].nunique()
    elif "Customer_ID" in df.columns:
        total_customers = df["Customer_ID"].nunique()
    else:
        total_customers = 0

    average_order = (
        total_revenue / total_orders
        if total_orders else 0
    )

    # 3. Find top-performing categories
    best_region = "N/A"
    best_product = "N/A"

    if "Region" in df.columns:
        region_sales = df.groupby("Region")["Sales"].sum()
        if not region_sales.empty:
            best_region = str(region_sales.idxmax())

    if "Product" in df.columns:
        product_sales = df.groupby("Product")["Sales"].sum()
        if not product_sales.empty:
            best_product = str(product_sales.idxmax())

    # 4. Create PDF document
    pdf_buffer = io.BytesIO()

    document = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=45,
        bottomMargin=45
    )

    styles = get_pdf_styles()
    story = []

    # ==================================
    # PAGE 1: COVER PAGE
    # ==================================

    story.append(Spacer(1, 100))

    story.append(
        Paragraph(
            "AI BUSINESS INTELLIGENCE",
            styles["CoverTitle"]
        )
    )

    story.append(
        Paragraph(
            "AND DATA ANALYTICS COPILOT",
            styles["CoverTitle"]
        )
    )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "BUSINESS PERFORMANCE REPORT",
            styles["SectionHeading"]
        )
    )

    story.append(Spacer(1, 35))

    story.append(
        Paragraph(
            "A comprehensive analysis of business revenue, "
            "profitability, product performance and data quality.",
            styles["ReportBody"]
        )
    )

    story.append(Spacer(1, 45))

    story.append(
        Paragraph(
            f"<b>Report Generated:</b> "
            f"{datetime.now().strftime('%d %B %Y, %I:%M %p')}",
            styles["ReportBody"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Records Analyzed:</b> {len(df):,}",
            styles["ReportBody"]
        )
    )

    story.append(Spacer(1, 100))

    story.append(
        Paragraph(
            "Generated by AI Business Intelligence and "
            "Data Analytics Copilot",
            styles["ReportBody"]
        )
    )

    story.append(PageBreak())

    # ==================================
    # PAGE 2: EXECUTIVE SUMMARY
    # ==================================

    story.append(
        Paragraph("1. Executive Summary", styles["SectionHeading"])
    )

    summary = (
        f"The analyzed dataset contains <b>{len(df):,}</b> valid "
        f"financial records, generating total revenue of "
        f"<b>Rs. {total_revenue:,.2f}</b> and total profit of "
        f"<b>Rs. {total_profit:,.2f}</b>. "
        f"The overall profit margin is <b>{profit_margin:.2f}%</b>. "
        f"The highest revenue region is <b>{escape(best_region)}</b>, "
        f"while the top-performing product is "
        f"<b>{escape(best_product)}</b>."
    )

    story.append(Paragraph(summary, styles["ReportBody"]))
    story.append(Spacer(1, 15))

    story.append(
        Paragraph("Key Business Performance Indicators",
                  styles["SectionHeading"])
    )

    kpi_data = [
        ["Business Metric", "Calculated Value"],
        ["Total Revenue", f"Rs. {total_revenue:,.2f}"],
        ["Total Cost", f"Rs. {total_cost:,.2f}"],
        ["Total Profit", f"Rs. {total_profit:,.2f}"],
        ["Profit Margin", f"{profit_margin:.2f}%"],
        ["Total Orders", f"{total_orders:,}"],
        ["Total Customers", f"{total_customers:,}"],
        ["Average Order Value", f"Rs. {average_order:,.2f}"]
    ]

    kpi_table = Table(
        kpi_data,
        colWidths=[250, 260],
        repeatRows=1
    )

    kpi_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HexColor("#1e3a8a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, HexColor("#eff6ff")]),
        ("PADDING", (0, 0), (-1, -1), 9)
    ]))

    story.append(kpi_table)

    story.append(PageBreak())

    # ==================================
    # PAGE 3: REVENUE ANALYSIS
    # ==================================

    story.append(
        Paragraph("2. Revenue Analysis", styles["SectionHeading"])
    )

    region_chart = create_chart(
        df, "Region", "Sales", "Revenue by Region"
    )

    if region_chart:
        story.append(
            Image(region_chart, width=6.2 * inch, height=3 * inch)
        )

    product_chart = create_chart(
        df, "Product", "Sales", "Revenue by Product"
    )

    if product_chart:
        story.append(
            Image(product_chart, width=6.2 * inch, height=3 * inch)
        )

    # Monthly analysis
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

        monthly_df = df.dropna(subset=["Date"]).copy()

        if not monthly_df.empty:
            monthly_df["Month"] = (
                monthly_df["Date"].dt.to_period("M").astype(str)
            )

            monthly_chart = create_chart(
                monthly_df,
                "Month",
                "Sales",
                "Monthly Revenue Trend"
            )

            if monthly_chart:
                story.append(
                    Paragraph(
                        "Monthly Revenue Trend",
                        styles["SectionHeading"]
                    )
                )
                story.append(
                    Image(
                        monthly_chart,
                        width=6.2 * inch,
                        height=3 * inch
                    )
                )

    story.append(PageBreak())

    # ==================================
    # PAGE 4: PROFIT ANALYSIS
    # ==================================

    story.append(
        Paragraph("3. Profitability Analysis",
                  styles["SectionHeading"])
    )

    profit_region_chart = create_chart(
        df, "Region", "Profit", "Profit by Region"
    )

    if profit_region_chart:
        story.append(
            Image(
                profit_region_chart,
                width=6.2 * inch,
                height=3 * inch
            )
        )

    profit_product_chart = create_chart(
        df, "Product", "Profit", "Profit by Product"
    )

    if profit_product_chart:
        story.append(
            Image(
                profit_product_chart,
                width=6.2 * inch,
                height=3 * inch
            )
        )

    story.append(PageBreak())

    # ==================================
    # PAGE 5: DATA QUALITY
    # ==================================

    story.append(
        Paragraph("4. Data Quality Overview",
                  styles["SectionHeading"])
    )

    quality_data = [
        ["Quality Metric", "Result"],
        [
            "Data Quality Score",
            f"{quality_report.get('completeness', 'N/A')}%"
        ],
        [
            "Missing Values",
            str(quality_report.get("missing_cells", "N/A"))
        ],
        [
            "Duplicate Records",
            str(quality_report.get("duplicate_rows", "N/A"))
        ],
        [
            "Invalid Sales",
            str(quality_report.get("invalid_sales", "N/A"))
        ],
        [
            "Invalid Dates",
            str(quality_report.get("invalid_dates", "N/A"))
        ]
    ]

    quality_table = Table(
        quality_data,
        colWidths=[250, 260],
        repeatRows=1
    )

    quality_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HexColor("#1e3a8a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, HexColor("#eff6ff")]),
        ("PADDING", (0, 0), (-1, -1), 9)
    ]))

    story.append(quality_table)

    # ==================================
    # AI BUSINESS RECOMMENDATIONS
    # ==================================

    story.append(
        Paragraph("5. AI Business Recommendations",
                  styles["SectionHeading"])
    )

    if recommendations:
        for line in str(recommendations).splitlines():
            if line.strip():
                story.append(
                    Paragraph(
                        escape(line.strip()),
                        styles["ReportBody"]
                    )
                )
    else:
        story.append(
            Paragraph(
                "AI recommendations were not available for this report.",
                styles["ReportBody"]
            )
        )

    # ==================================
    # BUILD PDF WITH FOOTER
    # ==================================

    document.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    pdf_buffer.seek(0)

    return pdf_buffer.getvalue()
