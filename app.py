from modules.data_cleaning import (
    analyze_data_quality,
    clean_dataset
)
from modules.business_recommendations import (
    generate_business_recommendations
)
from modules.analytics_engine import calculate_business_metrics
from modules.report_generator import generate_pdf_report
import base64
import io
import time
import pandas as pd
import plotly.express as px

from dash import Dash, html, dcc, dash_table
from dash.dependencies import Input, Output, State
from modules.ai_insights import ask_business_question


# ==========================================
# 1. INITIALIZE DASH APPLICATION
# ==========================================

app = Dash(__name__)

server = app.server
# ==========================================
# 2. EMPTY CHART
# ==========================================

def empty_chart(title):

    fig = px.scatter(title=title)

    fig.update_layout(
        template="plotly_white",
        annotations=[
            {
                "text": "Upload a dataset to view analysis",
                "showarrow": False,
                "xref": "paper",
                "yref": "paper",
                "x": 0.5,
                "y": 0.5
            }
        ]
    )

    return fig


# ==========================================
# 3. READ UPLOADED FILE
# ==========================================

def read_uploaded_file(contents, filename):

    content_type, content_string = contents.split(",", 1)

    decoded = base64.b64decode(content_string)

    if filename.lower().endswith(".csv"):

        df = pd.read_csv(io.StringIO(decoded.decode("utf-8-sig")))

    elif filename.lower().endswith((".xlsx", ".xls")):

        df = pd.read_excel(io.BytesIO(decoded))

    else:

        raise ValueError("Please upload a CSV or Excel file.")

    return df


# ==========================================
# 4. CREATE KPI CARD
# ==========================================

def create_card(title, component_id):

    return html.Div(

        [

            html.P(
                title,
                style={"color": "#64748b"}
            ),

            html.H2(
                id=component_id,
                children="—",
                style={"color": "#1e293b"}
            )

        ],

        style={
            "backgroundColor": "white",
            "padding": "20px",
            "borderRadius": "12px",
            "boxShadow": "0 2px 8px #ddd",
            "flex": "1",
            "minWidth": "180px"
        }

    )


# ==========================================
# 5. DASHBOARD LAYOUT
# ==========================================

app.layout = html.Div(

    [

        html.Div(

            [

                html.H1(
                    "AI Business Intelligence Copilot",
                    style={"color": "white"}
                ),

                html.P(
                    "Upload your business data and analyse performance",
                    style={"color": "#dbeafe"}
                )

            ],

            style={
                "backgroundColor": "#1e3a8a",
                "padding": "25px",
                "borderRadius": "12px"
            }

        ),

        html.Br(),

        html.H3("Upload Your Business Dataset"),

        dcc.Upload(

            id="upload-data",

            children=html.Div(
                [
                    html.H3("Drag and Drop or Select a File"),
                ]
            ),

            style={
                "width": "100%",
                "height": "120px",
                "lineHeight": "120px",
                "borderWidth": "2px",
                "borderStyle": "dashed",
                "borderRadius": "10px",
                "textAlign": "center",
                "backgroundColor": "white",
                "cursor": "pointer"
            },

            multiple=False

        ),

        html.Div(
            id="upload-status",
            style={
                "marginTop": "15px",
                "fontWeight": "bold"
            }
        ),html.Br(),
        # ==========================================
# DASHBOARD FILTERS
# ==========================================

html.H2("Dashboard Filters"),

html.Div(
    [
        html.Div(
            [
                html.Label("Select Region"),
                dcc.Dropdown(
                    id="region-filter",
                    options=[{"label": "All Regions", "value": "All"}],
                    value="All",
                    clearable=False
                )
            ],
            style={"flex": "1", "minWidth": "200px"}
        ),

        html.Div(
            [
                html.Label("Select Product"),
                dcc.Dropdown(
                    id="product-filter",
                    options=[{"label": "All Products", "value": "All"}],
                    value="All",
                    clearable=False
                )
            ],
            style={"flex": "1", "minWidth": "200px"}
        ),

        html.Div(
            [
                html.Label("Select Date Range"),
                dcc.DatePickerRange(
                    id="date-filter",
                    display_format="DD-MM-YYYY",
                    start_date=None,
                    end_date=None,
                    minimum_nights=0
                )
            ],
            style={"flex": "1", "minWidth": "250px"}
        )
    ],
    style={
        "display": "flex",
        "gap": "20px",
        "flexWrap": "wrap",
        "backgroundColor": "white",
        "padding": "20px",
        "borderRadius": "12px",
        "marginTop": "20px",
        "marginBottom": "20px"
    }
),
html.Div(
    [
        html.Div([
            html.P("Total Cost"),
            html.H2(id="total-cost")
        ], className="kpi-card"),

        html.Div([
            html.P("Total Profit"),
            html.H2(id="total-profit")
        ], className="kpi-card"),

        html.Div([
            html.P("Profit Margin"),
            html.H2(id="profit-margin")
        ], className="kpi-card")
    ],
    className="kpi-container"
),


        html.Br(),

        html.H3("Business Overview"),

        html.Div(

            [

                create_card("Total Revenue", "revenue-value"),

                create_card("Total Orders", "orders-value"),

                create_card("Total Customers", "customers-value"),

                create_card("Average Order Value", "average-value")

            ],

            style={
                "display": "flex",
                "gap": "20px",
                "flexWrap": "wrap"
            }

        ),

        # ==========================================
        # DATA QUALITY ANALYSIS SECTION
        # ==========================================

        html.H2("Data Quality Overview"),

        html.Div(
            [
                html.Div([
                    html.H4("Data Quality Score"),
                    html.H2("—", id="quality-score")
                ], className="card"),

                html.Div([
                    html.H4("Missing Values"),
                    html.H2("—", id="missing-values")
                ], className="card"),

                html.Div([
                    html.H4("Duplicate Records"),
                    html.H2("—", id="duplicate-count")
                ], className="card"),

                html.Div([
                    html.H4("Invalid Sales"),
                    html.H2("—", id="invalid-sales")
                ], className="card")
            ],
            style={
                "display": "grid",
                "gridTemplateColumns": "repeat(4, 1fr)",
                "gap": "20px",
                "marginBottom": "25px"
            }
        ),

        html.Div(
            "Upload a dataset to check data quality.",
            id="cleaning-status"
        ),

        # ==========================================
        # AI BUSINESS INTELLIGENCE COPILOT
        # ==========================================

        html.H2(
            "AI Business Intelligence Copilot",
            style={"marginTop": "35px"}
        ),

        html.P(
            "Ask questions about your uploaded business dataset."
        ),

        dcc.Input(
            id="ai-question",
            className="ai-answer-box",
            type="text",
            placeholder="Example: Which region generated the highest revenue?",
            style={
                "width": "75%",
                "padding": "14px",
                "fontSize": "16px",
                "borderRadius": "8px",
                "border": "1px solid #cccccc"
            }
        ),

        html.Button(
            "Ask Gemini AI",
            id="ai-ask-button",
            n_clicks=0,
            style={
                "padding": "14px 25px",
                "marginLeft": "10px",
                "backgroundColor": "#24438E",
                "color": "white",
                "border": "none",
                "borderRadius": "8px",
                "cursor": "pointer"
            }
        ),

        html.Div(
            id="ai-response",
            children="Your AI-generated business insights will appear here.",
            style={
                "backgroundColor": "white",
                "padding": "25px",
                "marginTop": "20px",
                "borderRadius": "10px",
                "whiteSpace": "pre-wrap",
                "lineHeight": "1.7"
            }
        ),
# ==========================================
# AI BUSINESS RECOMMENDATIONS
# ==========================================

html.Div(

    [

        html.H2("AI Business Recommendations"),

        html.P(
            "Get AI-powered strategies to improve "
            "your business performance."
        ),

        html.Button(
            "Generate Business Recommendations",
            id="recommendation-button",
            n_clicks=0,
            className="recommendation-btn"
        ),

        dcc.Loading(

            html.Div(
                id="recommendation-output",
                className="ai-answer-box"
            ),

            type="circle"

        )

    ],

    className="recommendation-section"

),


        html.Br(),

        html.H3("Revenue Analysis"),

        html.Div(

            [

                dcc.Graph(
                    id="monthly-chart",
                    figure=empty_chart("Monthly Revenue")
                ),

                dcc.Graph(
                    id="region-chart",
                    figure=empty_chart("Region-wise Revenue")
                )

            ],

            style={
                "display": "grid",
                "gridTemplateColumns": "repeat(auto-fit, minmax(350px, 1fr))",
                "gap": "20px"
            }

        ),

html.Div(
    [
        html.Div(
            [
                html.H2("Region-wise Profit Analysis"),
                dcc.Graph(id="region-profit-chart")
            ],
            className="chart-card"
        ),

        html.Div(
            [
                html.H2("Product-wise Profit Analysis"),
                dcc.Graph(id="product-profit-chart")
            ],
            className="chart-card"
        )
    ],
    className="chart-container"
),


        html.H3("Product Analysis"),

        dcc.Graph(
            id="product-chart",
            figure=empty_chart("Product-wise Revenue")
        ),

# ==========================================
# DOWNLOAD REPORT SECTION
# ==========================================

html.H2("Download Business Reports"),

html.P(
    "Download your cleaned dataset based on the selected filters."
),

html.Div(
    [
        html.Button(
            "Download Excel",
            id="download-excel-button",
            n_clicks=0,
            style={
                "backgroundColor": "#15803d",
                "color": "white",
                "padding": "12px 25px",
                "border": "none",
                "borderRadius": "8px",
                "cursor": "pointer",
                "marginRight": "15px"
            }
        ),

        html.Button(
            "Download CSV",
            id="download-csv-button",
            n_clicks=0,
            style={
                "backgroundColor": "#1d4ed8",
                "color": "white",
                "padding": "12px 25px",
                "border": "none",
                "borderRadius": "8px",
                "cursor": "pointer"
            }
        ),
        html.Button(
            "Download PDF Report",
            id="download-pdf-button",
            n_clicks=0,
            style={
                "backgroundColor": "#b91c1c",
                "color": "white",
                "padding": "12px 25px",
                "border": "none",
                "borderRadius": "8px",
                "cursor": "pointer",
                "marginLeft": "15px"
            }
        ),

        dcc.Download(id="download-pdf"),
        dcc.Download(id="download-excel"),
        dcc.Download(id="download-csv")
    ],
    style={"marginBottom": "25px"}
),

html.Br(),


        html.H3("Uploaded Data Preview"),

        dash_table.DataTable(

            id="data-table",

            page_size=10,

            style_table={
                "overflowX": "auto"
            },

            style_cell={
                "padding": "10px",
                "textAlign": "left",
                "minWidth": "100px"
            },

            style_header={
                "backgroundColor": "#1e3a8a",
                "color": "white",
                "fontWeight": "bold"
            }

        )

    ],

    style={
        "backgroundColor": "#f1f5f9",
        "padding": "30px",
        "fontFamily": "Arial",
        "minHeight": "100vh"
    }

)

# ==========================================
# POPULATE FILTER OPTIONS
# ==========================================

@app.callback(
    Output("region-filter", "options"),
    Output("product-filter", "options"),
    Output("date-filter", "min_date_allowed"),
    Output("date-filter", "max_date_allowed"),

    Input("upload-data", "contents"),
    State("upload-data", "filename")
)
def populate_filter_options(contents, filename):

    if not contents:
        return (
            [{"label": "All Regions", "value": "All"}],
            [{"label": "All Products", "value": "All"}],
            None,
            None
        )

    try:
        df = read_uploaded_file(contents, filename)

        region_options = get_filter_options(
            df, "Region", "All Regions"
        )

        product_options = get_filter_options(
            df, "Product", "All Products"
        )

        min_date = None
        max_date = None

        if "Date" in df.columns:

            dates = pd.to_datetime(
                df["Date"],
                errors="coerce"
            ).dropna()

            if not dates.empty:
                min_date = dates.min().date()
                max_date = dates.max().date()

        return (
            region_options,
            product_options,
            min_date,
            max_date
        )

    except Exception as error:
        print("Filter Options Error:", error)

        return (
            [{"label": "All Regions", "value": "All"}],
            [{"label": "All Products", "value": "All"}],
            None,
            None
        )
# ==========================================
# 6. UPDATE DASHBOARD AFTER UPLOAD
# ==========================================

@app.callback(
    [
        Output("revenue-value", "children"),
        Output("orders-value", "children"),
        Output("customers-value", "children"),
        Output("average-value", "children"),

        Output("monthly-chart", "figure"),
        Output("region-chart", "figure"),
        Output("product-chart", "figure"),

        Output("data-table", "data"),
        Output("data-table", "columns"),

        Output("upload-status", "children"),
        Output("quality-score", "children"),
        Output("missing-values", "children"),
        Output("duplicate-count", "children"),
        Output("invalid-sales", "children"),
        Output("cleaning-status", "children")
    ],
    Input("upload-data", "contents"),
Input("upload-data", "filename"),
Input("region-filter", "value"),
Input("product-filter", "value"),
Input("date-filter", "start_date"),
Input("date-filter", "end_date")
)
def update_dashboard(
    contents,
    filename,
    region_filter,
    product_filter,
    start_date,
    end_date
):

    if contents is None:

        return (
            "—", "—", "—", "—",
            empty_chart("Monthly Revenue"),
            empty_chart("Region-wise Revenue"),
            empty_chart("Product-wise Revenue"),
            [], [],
            "Please upload your dataset.",
            "—", "—", "—", "—",
            "Upload a dataset to analyze data quality."
        )

    try:

        # =====================================
        # 1. READ ORIGINAL DATASET
        # =====================================

        df = read_uploaded_file(contents, filename)

        if df.empty:
            raise ValueError("The uploaded file is empty.")

        df.columns = df.columns.astype(str).str.strip()

        if "Sales" not in df.columns:
            raise ValueError(
                "Your dataset must contain a Sales column."
            )

        # =====================================
        # 2. ANALYZE ORIGINAL DATA QUALITY
        # =====================================
        # Keep original dataset
        original_df = df.copy()

# Analyze original data quality
        quality_report = analyze_data_quality(original_df)

        quality_score = quality_report["completeness"]

        missing_values = quality_report["missing_cells"]

        duplicate_count = quality_report["duplicate_rows"]

        invalid_sales = (
            quality_report["invalid_sales"]
            + quality_report["negative_sales"]
        )

        # =====================================
        # 3. CLEAN DATASET
        # =====================================

        # Clean the dataset
        cleaned_df, cleaning_report = clean_dataset(original_df)

        # Use cleaned dataset for dashboard analysis
        df = cleaned_df.copy()

        df = df.dropna(subset=["Sales"])

# Convert financial data
        df["Sales"] = pd.to_numeric(
           df["Sales"], errors="coerce"
        )

        df = df.dropna(subset=["Sales"])

# Prepare date column
        if "Date" in df.columns:

           df["Date"] = pd.to_datetime(
                df["Date"],
                errors="coerce"
        )

        df = df.dropna(subset=["Date"])

# Apply selected filters
        df = apply_dashboard_filters(
           df,region_filter,product_filter,start_date,end_date)

        if df.empty:
            raise ValueError(
                 "No records found for the selected filters."
           )

       # Generate Month after filtering
        if "Date" in df.columns:
          df["Month"] = df["Date"].dt.to_period("M").astype(str)
        # Validate dates and generate Month from Date
        if "Date" in df.columns:
            df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    # Remove records with invalid dates
            df = df.dropna(subset=["Date"])

    # Generate month in chronological format
            df["Month"] = df["Date"].dt.to_period("M").astype(str)

        if df.empty:
            raise ValueError(
                "No valid numeric sales values found."
            )

        # =====================================
        # 4. MONTHLY REVENUE
        # =====================================

        if "Month" in df.columns:

            monthly = df.groupby(
                "Month", as_index=False
            )["Sales"].sum()

            monthly_fig = px.bar(
                monthly,
                x="Month",
                y="Sales",
                title="Monthly Revenue",
                text_auto=True
            )

        elif "Date" in df.columns:

            df["Date"] = pd.to_datetime(
                df["Date"], errors="coerce"
            )

            df = df.dropna(subset=["Date"])

            if df.empty:
                raise ValueError(
                    "No valid dates found in the Date column."
                )

            df["Month"] = (
                df["Date"].dt.to_period("M").astype(str)
            )

            monthly = df.groupby(
                "Month", as_index=False
            )["Sales"].sum()

            monthly_fig = px.line(
                monthly,
                x="Month",
                y="Sales",
                title="Monthly Revenue",
                markers=True
            )

        else:

            monthly_fig = empty_chart(
                "Add a Month or Date column for monthly analysis"
            )

        # =====================================
        # 5. CALCULATE KPIs
        # =====================================

        total_revenue = df["Sales"].sum()

        if "Order_ID" in df.columns:
            total_orders = df["Order_ID"].nunique()
        else:
            total_orders = len(df)

        # Count customers from the same filtered, valid records used
        # for revenue and order calculations. This keeps KPI values
        # consistent when rows contain missing or invalid Sales values.
        if "Customer" in df.columns:
            total_customers = df["Customer"].dropna().nunique()

        elif "Customer_ID" in df.columns:
            total_customers = df["Customer_ID"].dropna().nunique()

        else:
            total_customers = 0

        average_order = (
            total_revenue / total_orders
            if total_orders else 0
        )

        # =====================================
        # 6. REGION ANALYSIS
        # =====================================

        if "Region" in df.columns:

            region = df.groupby(
                "Region", as_index=False
            )["Sales"].sum()

            region_fig = px.pie(
                region,
                names="Region",
                values="Sales",
                title="Region-wise Revenue",
                hole=0.4
            )

        else:

            region_fig = empty_chart(
                "Region column not available"
            )

        # =====================================
        # 7. PRODUCT ANALYSIS
        # =====================================

        if "Product" in df.columns:

            product = df.groupby(
                "Product", as_index=False
            )["Sales"].sum()

            product_fig = px.bar(
                product,
                x="Product",
                y="Sales",
                title="Product-wise Revenue",
                text_auto=True
            )

        else:

            product_fig = empty_chart(
                "Product column not available"
            )

        # =====================================
        # 8. APPLY CHART THEME
        # =====================================

        for fig in [
            monthly_fig,
            region_fig,
            product_fig
        ]:

            fig.update_layout(
                template="plotly_white"
            )

        # =====================================
        # 9. DATA PREVIEW
        # =====================================

        preview = df.head(10).copy()

        preview = preview.astype(object).where(
            pd.notna(preview), None
        )

        table_data = preview.to_dict("records")

        table_columns = [
            {"name": column, "id": column}
            for column in preview.columns
        ]

        # =====================================
        # 10. CLEANING SUMMARY
        # =====================================

        cleaning_status = (
            f"Original rows: {cleaning_report['original_rows']} | "
            f"Final rows: {len(df)} | "
            f"Duplicates removed: "
            f"{cleaning_report['duplicates_removed']} | "
            f"Invalid dates detected: "
            f"{quality_report['invalid_dates']}"
        )

        # =====================================
        # 11. UPLOAD STATUS
        # =====================================

        status = (
            f"Successfully uploaded {filename}. "
            f"{len(df)} valid records loaded."
        )

        # =====================================
        # 12. RETURN ALL 15 OUTPUTS
        # =====================================

        return (

            f"₹{total_revenue:,.2f}",

            f"{total_orders:,}",

            str(total_customers),

            f"₹{average_order:,.2f}",

            monthly_fig,

            region_fig,

            product_fig,

            table_data,

            table_columns,

            status,

            f"{quality_score}%",

            str(missing_values),

            str(duplicate_count),

            str(invalid_sales),

            cleaning_status

        )

    except Exception as error:

        return (

            "—", "—", "—", "—",

            empty_chart("Monthly Revenue"),
            empty_chart("Region-wise Revenue"),
            empty_chart("Product-wise Revenue"),

            [], [],

            f"Upload error: {str(error)}",

            "—", "—", "—", "—",

            "Data quality analysis unavailable."

        )

# ==========================================
# FILTER OPTION GENERATOR
# ==========================================

def get_filter_options(df, column, all_label):

    if column not in df.columns:
        return [{"label": all_label, "value": "All"}]

    values = (
        df[column]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    return (
        [{"label": all_label, "value": "All"}]
        +
        [
            {"label": value, "value": value}
            for value in sorted(values)
        ]
    )


# ==========================================
# APPLY DASHBOARD FILTERS
# ==========================================

def apply_dashboard_filters(
    df,
    region,
    product,
    start_date,
    end_date
):

    data = df.copy()

    if region and region != "All" and "Region" in data.columns:
        data = data[
            data["Region"].astype(str) == str(region)
        ]

    if product and product != "All" and "Product" in data.columns:
        data = data[
            data["Product"].astype(str) == str(product)
        ]

    if "Date" in data.columns:

        data["Date"] = pd.to_datetime(
            data["Date"],
            errors="coerce"
        )

        if start_date:
            data = data[
                data["Date"] >= pd.to_datetime(start_date)
            ]

        if end_date:
            end = (
                pd.to_datetime(end_date)
                + pd.Timedelta(days=1)
            )

            data = data[
                data["Date"] < end
            ]

    return data

# ==========================================
# PREPARE CLEANED EXPORT DATA
# ==========================================

def prepare_export_data(
    contents,
    filename,
    region,
    product,
    start_date,
    end_date
):

    df = read_uploaded_file(contents, filename)

    cleaned_df, cleaning_report = clean_dataset(df)

    # Convert financial columns
    for col in ["Sales", "Cost"]:
        if col in cleaned_df.columns:

            cleaned_df[col] = pd.to_numeric(
                cleaned_df[col].astype(str)
                .str.replace(",", "", regex=False)
                .str.replace("₹", "", regex=False)
                .str.strip(),
                errors="coerce"
            )

    # Remove records without valid sales
    if "Sales" in cleaned_df.columns:
        cleaned_df = cleaned_df.dropna(subset=["Sales"])

    # Validate dates
    if "Date" in cleaned_df.columns:
        cleaned_df["Date"] = pd.to_datetime(
            cleaned_df["Date"],
            errors="coerce"
        )

        cleaned_df = cleaned_df.dropna(subset=["Date"])

    # Apply selected dashboard filters
    filtered_df = apply_dashboard_filters(
        cleaned_df,
        region,
        product,
        start_date,
        end_date
    )

    if filtered_df.empty:
        raise ValueError("No records available for export.")

    # Calculate accurate profit when Cost exists
    if "Sales" in filtered_df.columns and "Cost" in filtered_df.columns:
        filtered_df["Profit"] = (
            filtered_df["Sales"] - filtered_df["Cost"]
        )

    return filtered_df

# ==========================================
# 7. GEMINI AI QUESTION-ANSWER CALLBACK
# ==========================================


@app.callback(
    Output("ai-response", "children"),
    Input("ai-ask-button", "n_clicks"),
    State("ai-question", "value"),
    State("upload-data", "contents"),
    State("upload-data", "filename"),
    prevent_initial_call=True
)

def answer_business_question(n_clicks, question, contents, filename):

    if not contents:
        return "Please upload a dataset first."

    if not question:
        return "Please enter a question."

    try:
        # 1. Read original dataset
        df = read_uploaded_file(contents, filename)

        # 2. Calculate original dataset statistics BEFORE cleaning
        original_rows = len(df)
        original_duplicates = int(df.duplicated().sum())

        # 3. Clean the dataset
        cleaned_df, cleaning_report = clean_dataset(df)

        # 4. Remove missing or invalid Sales
        cleaned_df = cleaned_df.dropna(subset=["Sales"])

        # 5. Validate dates
        if "Date" in cleaned_df.columns:
            cleaned_df["Date"] = pd.to_datetime(
                cleaned_df["Date"],
                errors="coerce"
            )
            cleaned_df = cleaned_df.dropna(subset=["Date"])

        # 6. Calculate final statistics
        final_records = len(cleaned_df)
        remaining_duplicates = int(cleaned_df.duplicated().sum())

        # 7. Handle duplicate questions using Python
        question_lower = question.lower()

        if "duplicate" in question_lower:
            return f"""
DATA QUALITY REPORT

Original Records: {original_rows}

Duplicate Records Found: {original_duplicates}

Duplicate Records Removed: {cleaning_report['duplicates_removed']}

Final Valid Records: {final_records}

Remaining Duplicates: {remaining_duplicates}
"""

        # 8. Send cleaned data to Gemini for other business questions
        answer = ask_business_question(cleaned_df, question)

        return (
            f"Final Valid Records: {final_records}\n\n"
            f"{answer}"
        )

    except Exception as error:
        return f"Gemini AI Error: {str(error)}"

# ==========================================
# 8. AI BUSINESS RECOMMENDATIONS CALLBACK
# ==========================================


@app.callback(
    Output("recommendation-output", "children"),
    Input("recommendation-button", "n_clicks"),
    State("upload-data", "contents"),
    State("upload-data", "filename"),
    prevent_initial_call=True
)
def generate_recommendations_callback(n_clicks, contents, filename):

    if not contents:
        return "Please upload a dataset first."

    try:
        df = read_uploaded_file(contents, filename)

        cleaned_df, cleaning_report = clean_dataset(df)

        if "Sales" in cleaned_df.columns:
            cleaned_df = cleaned_df.dropna(subset=["Sales"])

        if "Date" in cleaned_df.columns:
            cleaned_df["Date"] = pd.to_datetime(
                cleaned_df["Date"], errors="coerce"
            )
            cleaned_df = cleaned_df.dropna(subset=["Date"])

        if cleaned_df.empty:
            return "No valid records available for recommendations."

        # Retry temporarily unavailable Gemini requests
        for attempt in range(3):
            try:
                recommendations = generate_business_recommendations(
                    cleaned_df
                )
                return recommendations

            except Exception as error:
                error_message = str(error)

                temporary_errors = [
                    "503", "429", "500", "502", "504"
                ]

                is_temporary = any(
                    code in error_message
                    for code in temporary_errors
                )

                if is_temporary and attempt < 2:
                    time.sleep(2 ** (attempt + 1))
                    continue

                if is_temporary:
                    return (
                        "Gemini is temporarily busy. "
                        "Your dataset is ready, but AI recommendations "
                        "are currently unavailable. Please try again later."
                    )

                raise error

    except Exception as error:
        return f"Recommendation Error: {str(error)}"


@app.callback(
    Output("total-cost", "children"),
    Output("total-profit", "children"),
    Output("profit-margin", "children"),

    Input("upload-data", "contents"),
    State("upload-data", "filename"),

    Input("region-filter", "value"),
    Input("product-filter", "value"),
    Input("date-filter", "start_date"),
    Input("date-filter", "end_date")
)
def update_profit_metrics(
    contents,
    filename,
    region_filter,
    product_filter,
    start_date,
    end_date
):

    if not contents:
        return "₹0", "₹0", "0%"

    try:
        # Read dataset
        df = read_uploaded_file(contents, filename)

        # Clean dataset
        cleaned_df, cleaning_report = clean_dataset(df)

        # Convert Sales and Cost into numeric values
        for col in ["Sales", "Cost"]:
            if col in cleaned_df.columns:
                cleaned_df[col] = pd.to_numeric(
                    cleaned_df[col].astype(str)
                    .str.replace(",", "", regex=False)
                    .str.replace("₹", "", regex=False)
                    .str.strip(),
                    errors="coerce"
                )

        # Remove invalid financial records
        cleaned_df = cleaned_df.dropna(
            subset=["Sales", "Cost"]
        )

        # Validate dates
        if "Date" in cleaned_df.columns:
            cleaned_df["Date"] = pd.to_datetime(
                cleaned_df["Date"],
                errors="coerce"
            )
            cleaned_df = cleaned_df.dropna(
                subset=["Date"]
            )

        # Apply dashboard filters
        filtered_df = apply_dashboard_filters(
            cleaned_df,
            region_filter,
            product_filter,
            start_date,
            end_date
        )

        if filtered_df.empty:
            return "₹0", "₹0", "0%"

        # Calculate filtered metrics
        metrics = calculate_business_metrics(filtered_df)

        return (
            f"₹{metrics['total_cost']:,.2f}",
            f"₹{metrics['total_profit']:,.2f}",
            f"{metrics['profit_margin']:.2f}%"
        )

    except Exception as error:
        print("Profit Metrics Error:", error)
        return "Error", "Error", "Error"


# ==========================================
# FILTERED PROFIT CHARTS
# ==========================================

@app.callback(
    Output("region-profit-chart", "figure"),
    Output("product-profit-chart", "figure"),

    Input("upload-data", "contents"),
    Input("region-filter", "value"),
    Input("product-filter", "value"),
    Input("date-filter", "start_date"),
    Input("date-filter", "end_date"),

    State("upload-data", "filename")
)
def update_profit_charts(
    contents,
    region_filter,
    product_filter,
    start_date,
    end_date,
    filename
):

    empty_fig = empty_chart("Upload data to view profit analysis")

    if not contents:
        return empty_fig, empty_fig

    try:
        # 1. Read dataset
        df = read_uploaded_file(contents, filename)

        # 2. Clean dataset
        cleaned_df, cleaning_report = clean_dataset(df)

        # 3. Convert Sales and Cost into numeric values
        for col in ["Sales", "Cost"]:

            if col not in cleaned_df.columns:
                raise ValueError(f"{col} column is missing.")

            cleaned_df[col] = pd.to_numeric(
                cleaned_df[col].astype(str)
                .str.replace(",", "", regex=False)
                .str.replace("₹", "", regex=False)
                .str.strip(),
                errors="coerce"
            )

        # 4. Remove invalid financial records
        cleaned_df = cleaned_df.dropna(
            subset=["Sales", "Cost"]
        )

        # 5. Validate dates
        if "Date" in cleaned_df.columns:

            cleaned_df["Date"] = pd.to_datetime(
                cleaned_df["Date"],
                errors="coerce"
            )

            cleaned_df = cleaned_df.dropna(
                subset=["Date"]
            )

        # 6. Apply dashboard filters
        filtered_df = apply_dashboard_filters(
            cleaned_df,
            region_filter,
            product_filter,
            start_date,
            end_date
        )

        if filtered_df.empty:
            return (
                empty_chart("No profit data for selected filters"),
                empty_chart("No profit data for selected filters")
            )

        # 7. Calculate profit
        filtered_df["Profit"] = (
            filtered_df["Sales"] - filtered_df["Cost"]
        )

        # =====================================
        # 8. REGION-WISE PROFIT
        # =====================================

        if "Region" in filtered_df.columns:

            region_data = (
                filtered_df.groupby(
                    "Region",
                    as_index=False
                )["Profit"]
                .sum()
                .sort_values("Profit", ascending=False)
            )

            region_fig = px.bar(
                region_data,
                x="Region",
                y="Profit",
                title="Region-wise Profit Analysis",
                text_auto=".2s",
                color="Profit"
            )

            region_fig.update_layout(
                template="plotly_white",
                xaxis_title="Region",
                yaxis_title="Total Profit"
            )

        else:
            region_fig = empty_chart("Region column not available")

        # =====================================
        # 9. PRODUCT-WISE PROFIT
        # =====================================

        if "Product" in filtered_df.columns:

            product_data = (
                filtered_df.groupby(
                    "Product",
                    as_index=False
                )["Profit"]
                .sum()
                .sort_values("Profit", ascending=False)
            )

            product_fig = px.bar(
                product_data,
                x="Product",
                y="Profit",
                title="Product-wise Profit Analysis",
                text_auto=".2s",
                color="Profit"
            )

            product_fig.update_layout(
                template="plotly_white",
                xaxis_title="Product",
                yaxis_title="Total Profit"
            )

        else:
            product_fig = empty_chart("Product column not available")

        return region_fig, product_fig

    except Exception as error:

        print("Profit Chart Error:", error)

        error_fig = empty_chart(
            f"Unable to generate profit chart: {error}"
        )

        return error_fig, error_fig

# ==========================================
# DOWNLOAD EXCEL REPORT
# ==========================================

@app.callback(
    Output("download-excel", "data"),

    Input("download-excel-button", "n_clicks"),

    State("upload-data", "contents"),
    State("upload-data", "filename"),

    State("region-filter", "value"),
    State("product-filter", "value"),
    State("date-filter", "start_date"),
    State("date-filter", "end_date"),

    prevent_initial_call=True
)
def download_excel_report(
    n_clicks,
    contents,
    filename,
    region,
    product,
    start_date,
    end_date
):

    if not contents:
        return None

    try:
        export_df = prepare_export_data(
            contents,
            filename,
            region,
            product,
            start_date,
            end_date
        )

        return dcc.send_data_frame(
            export_df.to_excel,
            "Business_Analytics_Report.xlsx",
            sheet_name="Cleaned_Data",
            index=False
        )

    except Exception as error:
        print("Excel Export Error:", error)
        return None

# ==========================================
# DOWNLOAD CSV REPORT
# ==========================================

@app.callback(
    Output("download-csv", "data"),

    Input("download-csv-button", "n_clicks"),

    State("upload-data", "contents"),
    State("upload-data", "filename"),

    State("region-filter", "value"),
    State("product-filter", "value"),
    State("date-filter", "start_date"),
    State("date-filter", "end_date"),

    prevent_initial_call=True
)
def download_csv_report(
    n_clicks,
    contents,
    filename,
    region,
    product,
    start_date,
    end_date
):

    if not contents:
        return None

    try:
        # Prepare filtered and cleaned dataset
        export_df = prepare_export_data(
            contents,
            filename,
            region,
            product,
            start_date,
            end_date
        )

        # Convert dataframe into CSV text
        csv_data = export_df.to_csv(
            index=False,
            encoding="utf-8-sig"
        )

        # Send CSV file to browser
        return dcc.send_string(
            csv_data,
            filename="Business_Analytics_Report.csv",
            type="text/csv"
        )

    except Exception as error:
        print("CSV Export Error:", error)
        raise

# ==========================================
# DOWNLOAD PDF BUSINESS REPORT
# ==========================================

@app.callback(
    Output("download-pdf", "data"),

    Input("download-pdf-button", "n_clicks"),

    State("upload-data", "contents"),
    State("upload-data", "filename"),

    State("region-filter", "value"),
    State("product-filter", "value"),
    State("date-filter", "start_date"),
    State("date-filter", "end_date"),

    prevent_initial_call=True
)
def download_pdf_report(
    n_clicks,
    contents,
    filename,
    region,
    product,
    start_date,
    end_date
):

    if not contents:
        return None

    try:
        # Read original dataset for quality analysis
        original_df = read_uploaded_file(
            contents,
            filename
        )

        quality_report = analyze_data_quality(
            original_df
        )

        # Prepare filtered and cleaned dataset
        export_df = prepare_export_data(
            contents,
            filename,
            region,
            product,
            start_date,
            end_date
        )

        # Generate AI recommendations
        try:
            recommendations = generate_business_recommendations(
                export_df
            )

        except Exception as ai_error:
            print("PDF Recommendation Error:", ai_error)

            recommendations = (
                "AI recommendations are temporarily unavailable. "
                "Business metrics and charts were calculated using Python."
            )

        # Generate PDF
        pdf_data = generate_pdf_report(
            export_df,
            quality_report,
            recommendations
        )

        return dcc.send_bytes(
            pdf_data,
            "Business_Analytics_Report.pdf"
        )

    except Exception as error:
        print("PDF Export Error:", error)
        raise

# ==========================================
# 9. RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(debug=True)