# appss.py


import streamlit as st
import pandas as pd
import time
import base64
from pathlib import Path
def get_base64_image(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

from core.data_loader import load_dataset
from core.schema_analyzer import (
    analyze_schema,
    detect_domain,
    detect_kpis,
    schema_to_context,
)
from core.preprocessor import preprocess
from nlq.pipeline import QueryPipeline
from analytics.auto_viz import render_chart, recommend_chart
from analytics.insight_engine import (
    generate_auto_insights,
    detect_anomalies,
)
from forecasting.time_series import run_prophet
from reports.report_generator import generate_pdf
st.set_page_config(
    page_title="AI Data Analysis Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────────────────────

logo_path = "assets/logo.png"

logo_base64 = ""

if Path(logo_path).exists():
    logo_base64 = get_base64_image(logo_path)

st.markdown(
f"""
<style>


/* ==========================================================
   STREAMLIT CLEANUP
========================================================== */


#MainMenu {{
    visibility:hidden;
}}

[data-testid="stToolbar"] {{
    display:none;
}}

[data-testid="stHeader"] {{
    display:none;
}}

.block-container {{
    padding-top:1rem;
    padding-left:2rem;
    padding-right:2rem;
    max-width:100%;
}}

/* ==========================================================
   GLOBAL APP
========================================================== */

.stApp {{

    background:
        radial-gradient(
            circle at top right,
            rgba(0,212,255,.12),
            transparent 35%
        ),
        radial-gradient(
            circle at bottom left,
            rgba(59,130,246,.10),
            transparent 30%
        ),
        #050B18;

    color:white;
}}

.main {{
    background:transparent;
}}

/* ==========================================================
   TYPOGRAPHY
========================================================== */

h1,h2,h3,h4,h5,h6 {{
    color:#FFFFFF !important;
}}

p,label,li {{
    color:#E5E7EB !important;
}}

.stMarkdown {{
    color:#E5E7EB !important;
}}

/* ==========================================================
   SIDEBAR
========================================================== */

[data-testid="stSidebar"] {{

    background:
        linear-gradient(
            180deg,
            #071122,
            #0A1830
        );

    border-right:
        1px solid rgba(255,255,255,.06);
}}

[data-testid="stSidebar"]  {{
    color:white !important;
}}
/* FIX FILE UPLOADER */

[data-testid="stFileUploader"] button {{

    background:#0B3A75 !important;

    color:white !important;

    border:none !important;
}}

[data-testid="stFileUploader"] span {{

    color:white !important;
}}

[data-testid="stFileUploader"] small {{

    color:#CBD5E1 !important;
}}

[data-testid="stFileUploaderDropzone"] {{

    background:
        rgba(255,255,255,.03) !important;
}}

/* ==========================================================
   WATERMARK
========================================================== */

.watermark {{
    position:fixed;
    top:50%;
    left:50%;
    transform:translate(-50%,-50%);
    opacity:0.02;
    z-index:-1;
    pointer-events:none;
}}

.watermark img {{
    width:800px;
}}

/* ==========================================================
   METRIC CARDS
========================================================== */

div[data-testid="stMetric"] {{

    background:
        rgba(255,255,255,.05);

    backdrop-filter:
        blur(20px);

    border:
        1px solid rgba(255,255,255,.08);

    border-radius:
        24px;

    padding:
        22px;

    box-shadow:
        0 10px 40px rgba(0,0,0,.25);

    transition:
        all .3s ease;
}}

div[data-testid="stMetric"]:hover {{

    transform:
        translateY(-5px);

    border:
        1px solid #00D4FF;
}}

[data-testid="stMetricLabel"] {{

    color:#CBD5E1 !important;
    font-size:15px !important;
    font-weight:600 !important;
}}

[data-testid="stMetricValue"] {{

    color:white !important;
    font-size:38px !important;
    font-weight:800 !important;
}}

/* ==========================================================
   BUTTONS
========================================================== */

.stButton > button {{

    width:100%;

    background:
        linear-gradient(
            135deg,
            #0B3A75,
            #1AA7C8
        );

    border:none;

    color:white !important;

    border-radius:14px;

    font-weight:600;

    padding:10px 18px;

    transition:all .3s ease;
}}

.stButton > button:hover {{

    transform:translateY(-2px);

    box-shadow:
        0 8px 24px rgba(35,199,217,.25);
}}

/* ==========================================================
   FILE UPLOADER
========================================================== */

[data-testid="stFileUploader"] {{

    background:
        rgba(255,255,255,.04);

    border:
        1px solid rgba(255,255,255,.08);

    border-radius:20px;

    padding:15px;
}}

[data-testid="stFileUploader"] section {{

    border:
        2px dashed rgba(35,199,217,.35);

    border-radius:18px;

    background:transparent !important;
}}

/* ==========================================================
   TABS
========================================================== */

button[data-baseweb="tab"] {{

    color:#D1D5DB !important;

    font-size:15px !important;

    font-weight:600 !important;
}}

button[data-baseweb="tab"][aria-selected="true"] {{

    color:#23C7D9 !important;
}}

/* ==========================================================
   DATAFRAME
========================================================== */

[data-testid="stDataFrame"] {{

    border-radius:20px;

    overflow:hidden;

    border:
        1px solid rgba(255,255,255,.08);
}}

/* ==========================================================
   CHAT
========================================================== */

.stChatMessage {{

    background:
        rgba(255,255,255,.04);

    border-radius:18px;

    padding:10px;
}}

/* ==========================================================
   ALERTS
========================================================== */

[data-testid="stAlert"] {{
    color:white !important;
}}

/* ==========================================================
   SCROLLBAR
========================================================== */

::-webkit-scrollbar {{
    width:8px;
}}

::-webkit-scrollbar-track {{
    background:#0A1830;
}}

::-webkit-scrollbar-thumb {{
    background:#23C7D9;
    border-radius:20px;
}}

/* ==========================================================
   HERO
========================================================== */

.hero-card {{

    background:
        linear-gradient(
            135deg,
            rgba(11,58,117,.95),
            rgba(26,167,200,.95)
        );

    border-radius:24px;

    padding:25px;

    margin-bottom:20px;

    box-shadow:
        0 10px 40px rgba(0,0,0,.30);
}}

.hero-title {{

    color:white;

    font-size:42px;

    font-weight:800;
}}

.hero-subtitle {{

    color:#E5E7EB;

    font-size:17px;
}}

/* ==========================================================
   SELECTBOX FIX
========================================================== */

div[data-baseweb="select"] > div {{
    background:#111827 !important;
    color:white !important;
    border:1px solid rgba(35,199,217,.3) !important;
}}

div[data-baseweb="select"] * {{
    color:white !important;
}}

ul[role="listbox"] {{
    background:#111827 !important;
}}

li[role="option"] {{
    background:#111827 !important;
    color:white !important;
}}

li[role="option"]:hover {{
    background:#1E293B !important;
    color:#23C7D9 !important;
}}

li[aria-selected="true"] {{
    background:#0B3A75 !important;
    color:white !important;
}}
</style>

<div class="watermark">
    <img src="data:image/png;base64,{logo_base64}">
</div>
""",
unsafe_allow_html=True,
)

# ─────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────
with st.sidebar:

    # LOGO
    st.image("assets/logo.png", width=180)

    st.markdown(
        """
        <h3 style='
        text-align:center;
        margin-bottom:0;
        '>
        AI Data Analysis Assistant
        </h3>
        """,
        unsafe_allow_html=True
        )

    st.divider()
    
    # DOMAIN SELECTION

    domain_override = st.selectbox(
        "📌 Dataset Domain",
        [
            "Auto Detect",
            "Sales",
            "HR",
            "Finance",
            "Healthcare",
            "Student",
            "Ecommerce"
        ]
    )

    # FILE UPLOADER

    uploaded = st.file_uploader(
        "📂 Upload Dataset",
        type=["csv", "xlsx", "xls"],
        help="Upload CSV or Excel datasets",
    )

    

    # LOAD DATASET
    if uploaded is not None:

        with st.spinner("🚀 Loading dataset..."):

            try:

                df = load_dataset(uploaded)

                schema = analyze_schema(df)

                df = preprocess(df, schema)

                if domain_override == "Auto Detect":
                    domain = detect_domain(schema)
                else:
                    domain = domain_override.lower()

                st.session_state["df"] = df
                st.session_state["schema"] = schema
                st.session_state["domain"] = domain
                st.session_state["pipeline"] = QueryPipeline(df)

                st.session_state["messages"] = []
                st.session_state["auto_insights"] = ""

                st.success(
                    f"✅ Loaded {df.shape[0]:,} rows × {df.shape[1]:,} columns"
                )

            except Exception as e:

                st.error(f"❌ Failed: {e}")

    # PLATFORM STATUS
    if st.session_state.get("df") is not None:

        df = st.session_state.get("df")
        schema = st.session_state.get("schema")
        domain = st.session_state.get("domain")

        st.markdown("---")

        st.markdown(
        """
        <div style="
        background:#16a34a;
        padding:12px;
        border-radius:12px;
        text-align:center;
        font-weight:bold;
        color:white;
        ">
        🟢 SYSTEM ONLINE
        </div>
        """,
        unsafe_allow_html=True,
        )

        st.markdown("### 📊 Platform Status")

        st.markdown(
        f"""
        <div style="
        background:rgba(35,199,217,0.12);
        border:1px solid rgba(35,199,217,0.30);
        padding:18px;
        border-radius:18px;
        margin-bottom:15px;
        ">

        🧠 <b>Model:</b> DeepSeek-Coder<br><br>

        📂 <b>Domain:</b> {domain.upper()}<br><br>

        📊 <b>Rows:</b> {df.shape[0]:,}<br><br>

        📈 <b>Columns:</b> {df.shape[1]}<br><br>

        ⚡ <b>GPU:</b> RTX 3050<br><br>

        🔒 <b>Mode:</b> Local AI

        </div>
        """,
        unsafe_allow_html=True,
        )

        # DATASET PROFILE

        num = sum(
            1
            for m in schema.values()
            if m["role"] == "numeric"
        )

        cat = sum(
            1
            for m in schema.values()
            if m["role"] == "categorical"
        )

        tmp = sum(
            1
            for m in schema.values()
            if m["role"] == "temporal"
        )

        st.markdown("### 📈 Dataset Profile")

        c1, c2 = st.columns(2)

        with c1:
            st.metric("Numeric", num)

        with c2:
            st.metric("Categorical", cat)

        st.metric("Temporal", tmp)

        # DATA QUALITY

        missing = int(df.isna().sum().sum())

        total_cells = max(
            1,
            df.shape[0] * df.shape[1]
        )

        quality = round(
            100 - ((missing / total_cells) * 100),
            1
        )

        st.markdown("### 🎯 Data Quality")

        st.progress(int(quality))

        st.caption(f"Quality Score: {quality}%")

        st.divider()

        # QUICK ACTIONS

        st.markdown("### ⚡ Quick Actions")

        if st.button(
            "🗑 Clear Conversation",
            use_container_width=True,
        ):

            st.session_state["messages"] = []

            pipeline = st.session_state.get("pipeline")

            if pipeline is not None:
                pipeline.history = []

            

        st.divider()

        st.caption(
            "Powered by DeepSeek-Coder + Ollama"
        )

# ─────────────────────────────────────────────────────────────
# WELCOME SCREEN
# ─────────────────────────────────────────────────────────────
if st.session_state.get("df") is None:

    st.markdown("# Welcome to AIDAA")

    st.markdown(
        """
Upload any structured dataset and interact using natural language.

Supported domains:
- Sales
- Finance
- Healthcare
- HR
- Student
- Ecommerce
- IoT
- Custom datasets
"""
    )

    st.stop()


# ─────────────────────────────────────────────────────────────
# VARIABLES
# ─────────────────────────────────────────────────────────────
df = st.session_state.get("df")
schema = st.session_state.schema
domain = st.session_state.domain
pipeline = st.session_state.pipeline


# ─────────────────────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────────────────────
tab_dashboard, tab_explore, tab_query, tab_forecast, tab_insights, tab_report = st.tabs([
    "🏠 Dashboard",
    "🔍 Data Explorer",
    "🤖 AI Copilot",
    "📈 Forecast Studio",
    "💡 Insight Center",
    "📄 Report Builder"
])

num = len(df.select_dtypes(include="number").columns)

cat = len(
    df.select_dtypes(
        include=["object","category"]
    ).columns
)

tmp = len(
    df.select_dtypes(
        include=["datetime64"]
    ).columns
)

# ─────────────────────────────────────────────────────────────
# EXPLORE TAB
# ─────────────────────────────────────────────────────────────
with tab_dashboard:

    st.markdown("""
    <div style="
    background: linear-gradient(135deg,#0B3A75,#1AA7C8);
    padding:30px;
    border-radius:20px;
    margin-bottom:20px;
    box-shadow:0 8px 32px rgba(0,0,0,0.3);
    ">

    <h1 style="
    color:white;
    margin:0;
    font-size:52px;
    font-weight:800;
    ">
    🤖 AI Data Analysis Assistant
    </h1>

    <p style="
    color:white;
    font-size:20px;
    margin-top:10px;
    ">
    Transform Data into Insights using Local LLMs
    </p>

    </div>
    """,
    unsafe_allow_html=True)
    c1,c2,c3,c4 = st.columns(4)

    with c1:
        st.metric("📊 Total Records", f"{df.shape[0]:,}")

    with c2:
        st.metric("✅ Data Quality", f"{quality}%")

    with c3:
        st.metric("🎯 Domain", domain.upper())

    with c4:
        st.metric("🤖 AI Status", "READY")

    st.divider()
    st.markdown("## 📈 Analytics Overview")

    c1, c2, c3 = st.columns(3)

    with c1:

        st.markdown(f"""
        <div style="
        background:rgba(255,255,255,.05);
        padding:22px;
        border-radius:22px;
        height:250px;
        ">

        <h3>📊 Dataset Summary</h3>

        <p><b>Total Records:</b> {df.shape[0]:,}</p>

        <p><b>Total Columns:</b> {df.shape[1]}</p>

        <p><b>Missing Values:</b> {int(df.isna().sum().sum())}</p>

        <p><b>Duplicate Rows:</b> {int(df.duplicated().sum())}</p>

        <p><b>Memory Usage:</b> {round(df.memory_usage().sum()/1024,1)} KB</p>

        </div>
        """,
        unsafe_allow_html=True)


    with c2:

        st.markdown(f"""
        <div style="
        background:rgba(255,255,255,.05);
        padding:22px;
        border-radius:22px;
        height:250px;
        ">

        <h3>📂 Dataset Profile</h3>

        <p><b>Numeric Columns:</b> {num}</p>

        <p><b>Categorical Columns:</b> {cat}</p>

        <p><b>Temporal Columns:</b> {tmp}</p>

        <p><b>Detected Domain:</b> {domain.upper()}</p>

        </div>
        """,
        unsafe_allow_html=True)

    with c3:

        st.markdown("""
        <div style="
        background:rgba(255,255,255,.05);
        padding:20px;
        border-radius:20px;
        height:220px;
        ">
        <h4>🚀 Dataset Readiness</h4>

        AI Ready<br>
        Forecast Ready<br>
        Visualization Ready<br>
        Reporting Ready

        </div>
        """,
        unsafe_allow_html=True)
    
    st.divider()
    st.markdown("""
    <div style="
    background:rgba(35,199,217,.08);
    padding:15px;
    border-radius:16px;
    text-align:center;
    margin-top:20px;
    ">

    🤖 AI Recommendation:
    Your dataset is ready for forecasting and trend analysis.

    </div>
    """,
    unsafe_allow_html=True)

    st.subheader("📈 Executive Summary")

    st.success(
    f"""
    Dataset contains {df.shape[0]:,} records and {df.shape[1]} features.

    Domain detected: {domain.upper()}

    Data quality score: {quality}%

    Ready for AI Analytics.
    """
    )
    
with tab_explore:
    st.subheader("Dataset Overview")

    st.write(f"Rows: {df.shape[0]}")
    st.write(f"Columns: {df.shape[1]}")

    st.divider()

    st.subheader("Dataset Preview")

    st.dataframe(
        df.head(20),
        use_container_width=True,
    )

    st.divider()

    st.subheader("Column Information")

    schema_df = pd.DataFrame(schema).T.astype(str)

    st.dataframe(
        schema_df,
        use_container_width=True,
    )
# ─────────────────────────────────────────────────────────────
# QUERY TAB
# ─────────────────────────────────────────────────────────────
with tab_query:

    st.markdown("""
    <div style="
    background:rgba(255,255,255,.04);
    padding:20px;
    border-radius:20px;
    border:1px solid rgba(255,255,255,.08);
    margin-bottom:20px;
    ">
    <h2>🤖 AI Copilot</h2>
    <p>
    Ask questions, generate insights, forecast trends,
    and explore your dataset using natural language.
    </p>
    </div>
    """,
    unsafe_allow_html=True)

    # -----------------------------
    # DOMAIN SUGGESTIONS
    # -----------------------------

    if domain == "sales":

        suggestions = [
            "Show monthly sales trend",
            "Top 10 products by revenue",
            "Top performing sales regions",
            "Forecast next month sales",
            "Detect sales anomalies"
        ]

    elif domain == "hr":

        suggestions = [
            "Analyze employee attrition",
            "Average employee salary",
            "Attendance trend analysis",
            "Top performing departments",
            "Generate HR insights"
        ]

    elif domain == "finance":

        suggestions = [
            "Analyze revenue and expenses",
            "Monthly profit trend",
            "Forecast future revenue",
            "Top expense categories",
            "Detect unusual transactions"
        ]

    elif domain == "student":

        suggestions = [
            "Top performing students",
            "Average marks by subject",
            "Attendance analysis",
            "Performance trend analysis",
            "Forecast future performance"
        ]

    elif domain == "healthcare":

        suggestions = [
            "Most common diseases",
            "Patient demographics",
            "Hospital admission trends",
            "Forecast patient admissions",
            "Healthcare insights"
        ]

    elif domain == "ecommerce":

        suggestions = [
            "Top selling products",
            "Revenue by category",
            "Customer purchase trends",
            "Forecast future sales",
            "Customer segmentation"
        ]

    else:

        suggestions = [
            "Summarize dataset",
            "Generate insights",
            "Detect anomalies",
            "Show trends",
            "Forecast future values"
        ]

    left, right = st.columns([4,1])

    # =================================================
    # LEFT PANEL
    # =================================================

    with left:

        st.markdown("### 🚀 Quick Questions")

        cols = st.columns(2)

        selected_query = None

        for i, suggestion in enumerate(suggestions):

            with cols[i % 2]:

                if st.button(
                    f"💡 {suggestion}",
                    key=f"query_suggestion_{i}",
                    use_container_width=True
                ):
                    selected_query = suggestion

        st.markdown("---")

        # Chat History

        for msg in st.session_state.messages:

            with st.chat_message(msg["role"]):

                if msg["role"] == "user":

                    st.write(msg["content"])

                else:

                    response = msg["response"]

                    rtype = response.get("result_type")

                    if rtype == "error":

                        st.error(response.get("error_msg"))

                    elif rtype in [
                        "scalar",
                        "narrative",
                        "converse"
                    ]:

                        st.write(
                            response.get("insight")
                            or response.get("result")
                        )

                    elif rtype in [
                        "dataframe",
                        "series"
                    ]:

                        st.dataframe(
                            response.get("result"),
                            use_container_width=True
                        )

                    elif rtype == "chart":

                        fig = render_chart(
                            response["result"],
                            df
                        )

                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )

        # Query Input

        question = st.chat_input(
            "Ask anything about your dataset..."
        )

        if selected_query:
            question = selected_query

        # Run Query

        if question:

            st.session_state.messages.append(
                {
                    "role":"user",
                    "content":question
                }
            )

            with st.chat_message("user"):

                st.write(question)

            with st.chat_message("assistant"):

                with st.spinner("Thinking..."):

                    response = pipeline.run(question)

                    rtype = response.get(
                        "result_type"
                    )

                    if rtype == "error":

                        st.error(
                            response.get("error_msg")
                        )

                    elif rtype in [
                        "scalar",
                        "narrative",
                        "converse"
                    ]:

                        st.write(
                            response.get("insight")
                            or response.get("result")
                        )

                    elif rtype in [
                        "dataframe",
                        "series"
                    ]:

                        st.dataframe(
                            response.get("result"),
                            use_container_width=True
                        )

                    elif rtype == "chart":

                        fig = render_chart(
                            response["result"],
                            df
                        )

                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )

            st.session_state.messages.append(
                {
                    "role":"assistant",
                    "response":response
                }
            )

            

    # =================================================
    # RIGHT PANEL
    # =================================================

    with right:

        st.markdown("## 🤖 Assistant")

        st.markdown(f"""
        <div style="
        background:rgba(255,255,255,.05);
        padding:20px;
        border-radius:20px;
        margin-bottom:15px;
        ">
        <h4>📊 Dataset Context</h4>

        Domain: {domain.upper()}<br>
        Rows: {df.shape[0]:,}<br>
        Columns: {df.shape[1]}<br>
        Status: Ready
        </div>
        """,
        unsafe_allow_html=True)

        st.markdown(f"""
        <div style="
        background:rgba(255,255,255,.05);
        padding:20px;
        border-radius:20px;
        ">
        <h4>⚡ Capabilities</h4>

        ✓ Data Exploration<br>
        ✓ Forecasting<br>
        ✓ Visualization<br>
        ✓ AI Insights<br>
        ✓ PDF Reports
        </div>
        """,
        unsafe_allow_html=True)
# 
# ─────────────────────────────────────────────────────────────
# FORECAST TAB
# ─────────────────────────────────────────────────────────────
with tab_forecast:

    st.subheader("📈 Forecast Studio")

    # ----------------------------------
    # Detect Date Columns
    # ----------------------------------

    date_cols = []

    for col in df.columns:

        try:

            parsed = pd.to_datetime(
                df[col],
                errors="coerce"
            )

            valid_ratio = parsed.notna().mean()

            # At least 70% valid dates
            if valid_ratio > 0.70:

                date_cols.append(col)

        except:
            pass

    # Remove obvious non-date columns

    invalid_date_cols = [
        "row id",
        "postal code",
        "sales",
        "profit",
        "quantity",
        "discount",
    ]

    date_cols = [
        c for c in date_cols
        if c.lower() not in invalid_date_cols
    ]

    # ----------------------------------
    # Numeric Columns
    # ----------------------------------

    num_cols = [
        c for c, m in schema.items()
        if m["role"] == "numeric"
    ]

    if not date_cols:

        st.warning(
            "⚠ No valid date columns detected in dataset."
        )

    elif not num_cols:

        st.warning(
            "⚠ No numeric columns available for forecasting."
        )

    else:

        c1, c2, c3 = st.columns(3)

        with c1:

            date_col = st.selectbox(
                "📅 Date Column",
                date_cols
            )

        with c2:

            value_col = st.selectbox(
                "📊 Value Column",
                num_cols
            )

        with c3:

            periods = st.slider(
                "🔮 Forecast Horizon",
                min_value=7,
                max_value=365,
                value=30
            )

        agg_freq = st.radio(
            "Aggregation Level",
            [
                "D",
                "W",
                "M"
            ],
            horizontal=True
        )

        st.markdown("---")

        if st.button(
            "🚀 Generate Forecast",
            type="primary",
            use_container_width=True
        ):

            with st.spinner(
                "Training Prophet model..."
            ):

                try:

                    fig, forecast_df = run_prophet(
                        df.copy(),
                        date_col,
                        value_col,
                        periods,
                        agg_freq
                    )

                    st.success(
                        "Forecast generated successfully."
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                    st.markdown(
                        "### Forecast Results"
                    )

                    st.dataframe(
                        forecast_df.tail(periods),
                        use_container_width=True
                    )

                except Exception as e:

                    st.error(
                        f"Forecast failed: {e}"
                    )


# ─────────────────────────────────────────────────────────────
# INSIGHTS TAB
# ─────────────────────────────────────────────────────────────
with tab_insights:

    st.subheader("AI Insights")

    if not st.session_state.auto_insights:

        if st.button("Generate Insights", type="primary"):

            with st.spinner("Generating insights..."):

                st.session_state.auto_insights = generate_auto_insights(
                    df,
                    schema)

    if st.session_state.auto_insights:

        st.markdown(st.session_state.auto_insights)

        st.divider()

        st.subheader("Anomaly Detection")

        num_cols = [
            c for c, m in schema.items()
            if m["role"] == "numeric"
        ]

        if num_cols:

            sel_col = st.selectbox(
                "Select column",
                num_cols,
            )

            anomalies = detect_anomalies(df, sel_col)

            if anomalies.empty:
                st.success("No significant outliers detected")
            else:
                st.warning(f"Detected {len(anomalies)} anomalies")
                st.dataframe(anomalies, use_container_width=True)


# ─────────────────────────────────────────────────────────────
# REPORT TAB
# ─────────────────────────────────────────────────────────────
with tab_report:

    st.subheader("PDF Report")

    if st.button("Generate PDF", type="primary"):

        with st.spinner("Generating report..."):

            try:

                history = [
                    {
                        "question": m["content"],
                        "answer": str(
                            m.get("response", {})
                            .get("insight", "")[:300]
                        ),
                    }
                    for m in st.session_state.messages
                    if m["role"] == "user"
                ]

                pdf_bytes = generate_pdf(
                        df,
                        schema,
                        st.session_state.auto_insights,
                        st.session_state.messages,
                        domain,
)

                st.download_button(
                    "Download Report",
                    pdf_bytes,
                    file_name="aidaa_report.pdf",
                    mime="application/pdf",
                )

            except Exception as e:

                st.error(f"Report generation failed: {e}")

