"""
Insurance Analytics Platform - Enterprise Dashboard
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import os, sys, subprocess, time, numpy as np
from datetime import datetime

BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
_venv_py   = os.path.join(BASE_DIR, "insurance_env", "Scripts", "python.exe")
PYTHON_EXE = _venv_py if os.path.isfile(_venv_py) else sys.executable
RAW_DIR    = os.path.join(BASE_DIR, "data", "raw")
BRONZE_DIR = os.path.join(BASE_DIR, "data", "bronze")

COLORS = {
    "primary": "#0f172a", "secondary": "#3b82f6", "accent": "#10b981",
    "danger": "#ef4444", "warning": "#f59e0b",
    
}
CHART_PALETTE = ["#3b82f6","#10b981","#f59e0b","#8b5cf6","#ef4444","#06b6d4","#ec4899","#14b8a6"]

def fmt_inr(v):
    try: v = float(v)
    except: return "\u20b90"
    s = "-" if v < 0 else ""
    v = abs(v)
    if v >= 1e7:  return f"{s}\u20b9{v/1e7:,.2f} Cr"
    if v >= 1e5:  return f"{s}\u20b9{v/1e5:,.2f} L"
    if v >= 1e3:  return f"{s}\u20b9{v/1e3:,.1f} K"
    return f"{s}\u20b9{v:,.0f}"

def fmt_num(n):
    try: n = float(n)
    except: return "0"
    n = abs(n)
    if n >= 1e7: return f"{n/1e7:,.1f} Cr"
    if n >= 1e5: return f"{n/1e5:,.1f} L"
    if n >= 1e3: return f"{n/1e3:,.1f} K"
    return f"{n:,.0f}"

@st.cache_data(ttl=60, show_spinner=False)
def _load_bronze_data():
    try:
        return {
            "customers": pd.read_parquet(os.path.join(BRONZE_DIR, "bronze_customers.parquet")),
            "policies":  pd.read_parquet(os.path.join(BRONZE_DIR, "bronze_policies.parquet")),
            "claims":    pd.read_parquet(os.path.join(BRONZE_DIR, "bronze_claims.parquet")),
            "payments":  pd.read_parquet(os.path.join(BRONZE_DIR, "bronze_payments.parquet")),
        }
    except Exception:
        return None

CSS = """
<style>
#MainMenu,footer,header{visibility:hidden}
.main>div{padding-top:1.5rem}
.hero{background:linear-gradient(135deg,#0f172a 0%,#1e3a5f 100%);padding:2rem 2.5rem;border-radius:14px;color:#f1f5f9;text-align:center;margin-bottom:1.5rem;box-shadow:0 8px 30px rgba(0,0,0,.18)}
.hero h1{font-size:2rem;font-weight:700;margin:0 0 .3rem}
.hero p{font-size:.95rem;margin:0;opacity:.82}
.card{background:#fff;padding:1.5rem;border-radius:12px;border:1px solid #e2e8f0;box-shadow:0 1px 3px rgba(0,0,0,.06);margin-bottom:1.25rem}
.card h3{color:#0f172a;font-weight:600;margin:0 0 .75rem}
.card h4{color:#3b82f6;font-weight:600;margin:0 0 .5rem}
.card ul{padding-left:1.25rem}
.card li{margin-bottom:.35rem;color:#334155;line-height:1.6}

/* Force readable text inside white card blocks (covers Streamlit markdown/paragraphs) */
.card, .card *{color:#0f172a !important; opacity:1 !important}
.card p, .card .stMarkdown p, .card .stText, .card .stInfo, .card .stCaption{color:#0f172a !important; opacity:1 !important}

[data-testid="stMetric"]{background:linear-gradient(135deg,#f8fafc,#fff);padding:1rem 1.25rem;border-radius:10px;border:1px solid #e2e8f0;border-left:4px solid #3b82f6}
/* Ensure metric labels and values are dark on white background even in dark theme */
[data-testid="stMetric"] *{color:#0f172a !important}
[data-testid="stMetric"] .stMetricValue, [data-testid="stMetric"] .stMetricLabel, [data-testid="stMetric"] .stMetricDelta{color:#0f172a !important}

section[data-testid="stSidebar"]>div:first-child{background:linear-gradient(180deg,#0f172a,#1e293b);color:#f1f5f9}
section[data-testid="stSidebar"] .stMarkdown{color:#cbd5e1!important}
.js-plotly-plot,.js-plotly-plot .plotly{min-height:400px!important;width:100%!important}
[data-testid="stPlotlyChart"]{min-height:420px!important}
[data-testid="stPlotlyChart"]>div{min-height:420px!important;width:100%!important}
.badge-pass{display:inline-block;padding:3px 10px;border-radius:6px;background:#d1fae5;color:#065f46;font-weight:600;font-size:.85rem}
.badge-warn{display:inline-block;padding:3px 10px;border-radius:6px;background:#fef3c7;color:#92400e;font-weight:600;font-size:.85rem}
.badge-fail{display:inline-block;padding:3px 10px;border-radius:6px;background:#fee2e2;color:#991b1b;font-weight:600;font-size:.85rem}
</style>
"""

CFG = {"displayModeBar": False, "responsive": True}

def show_chart(fig, height=420):
    """Render Plotly figure with readable labels on any Streamlit theme.

    Enforce a white canvas and dark text for titles, axes, ticks, legends and
    trace-level labels (pie/sunburst/treemap) so they remain visible when
    Streamlit applies a dark theme.
    """
    text_color = "#0f172a"  # dark slate for maximum contrast

    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        font=dict(family="Inter, sans-serif", size=14, color=text_color),
        title=dict(font=dict(color=text_color, size=18), x=0.01),
        legend=dict(
            font=dict(color=text_color, size=13),
            title=dict(font=dict(color=text_color)),
            bgcolor="rgba(255,255,255,0.85)",
            bordercolor="rgba(15,23,42,0.15)",
            borderwidth=1,
        ),
        hoverlabel=dict(font=dict(color=text_color), bgcolor="#ffffff"),
        margin=dict(l=52, r=28, t=60, b=52),
        autosize=True,
    )

    fig.update_xaxes(
        tickfont=dict(color=text_color),
        title_font=dict(color=text_color),
        showline=True,
        linewidth=1,
        linecolor="rgba(15,23,42,0.25)",
        gridcolor="rgba(15,23,42,0.08)",
        zerolinecolor="rgba(15,23,42,0.12)",
    )
    fig.update_yaxes(
        tickfont=dict(color=text_color),
        title_font=dict(color=text_color),
        showline=True,
        linewidth=1,
        linecolor="rgba(15,23,42,0.25)",
        gridcolor="rgba(15,23,42,0.08)",
        zerolinecolor="rgba(15,23,42,0.12)",
    )

    # Best-effort trace-level styling for labels inside traces
    try:
        fig.update_traces(
            textfont=dict(color=text_color, size=13),
            insidetextfont=dict(color=text_color, size=13),
            outsidetextfont=dict(color=text_color, size=13),
            marker_line_width=0.5,
            marker_line_color="rgba(15,23,42,0.15)",
        )
    except Exception:
        pass

    # Some trace objects (pie/sunburst/treemap) need attribute-level updates
    for tr in getattr(fig, "data", []) or []:
        ttype = getattr(tr, "type", "")
        if ttype in {"pie", "sunburst", "treemap"}:
            for attr in ("textfont", "insidetextfont", "outsidetextfont"):
                try:
                    setattr(tr, attr, dict(color=text_color, size=13))
                except Exception:
                    pass

    st.plotly_chart(fig, use_container_width=True, config=CFG)

class InsuranceDashboard:
    VIEWS = [
        ("Overview",     "overview",   "Platform summary"),
        ("Data Summary", "summary",    "Dataset statistics"),
        ("Customers",    "customers",  "Customer demographics"),
        ("Claims",       "claims",     "Claims analysis"),
        ("Financial",    "financial",  "Financial performance"),
        ("Trends",       "trends",     "Time-series trends"),
        ("Data Quality", "quality",    "Quality checks"),
        ("Upload Data",  "upload",     "Upload custom data"),
    ]

    def __init__(self):
        st.set_page_config(
            page_title="Insurance Analytics Platform",
            page_icon="\U0001f4ca",
            layout="wide",
            initial_sidebar_state="expanded",
        )
        if "view" not in st.session_state:
            st.session_state["view"] = "overview"
        st.markdown(CSS, unsafe_allow_html=True)

    def run(self):
        st.markdown(
            '<div class="hero"><h1>\U0001f4ca Insurance Analytics Platform</h1>'
            '<p>Enterprise Data Engineering &amp; Business Intelligence</p></div>',
            unsafe_allow_html=True,
        )
        self._sidebar()
        if not self._data_ready():
            st.warning("No processed data found. Generate sample data to get started.")
            _, c2, _ = st.columns([1, 2, 1])
            with c2:
                if st.button("\U0001f680 Generate Sample Data", use_container_width=True, type="primary"):
                    self._generate_data()
            return
        self._route()

    def _sidebar(self):
        with st.sidebar:
            st.markdown("## \u2699\ufe0f Control Center")
            st.markdown("---")
            st.markdown("### Data Operations")
            if st.button("\U0001f504 Generate New Data", use_container_width=True, type="primary"):
                self._generate_data()
            if st.button("\u26a1 Run Pipeline", use_container_width=True):
                self._run_pipeline()
            st.markdown("---")
            st.markdown("### Navigation")
            for label, key, tip in self.VIEWS:
                kind = "primary" if st.session_state["view"] == key else "secondary"
                if st.button(label, use_container_width=True, type=kind, help=tip):
                    st.session_state["view"] = key
                    st.rerun()
            st.markdown("---")
            st.markdown("### System Health")
            self._system_health()
            if self._data_ready():
                st.markdown("---")
                st.markdown("### Quick Metrics")
                self._quick_metrics()

    def _system_health(self):
        raw_ok    = os.path.isdir(RAW_DIR)    and any(f.endswith(".json")    for f in os.listdir(RAW_DIR))
        bronze_ok = os.path.isdir(BRONZE_DIR) and any(f.endswith(".parquet") for f in os.listdir(BRONZE_DIR))
        st.success("\u2705 Raw data available")  if raw_ok    else st.warning("\u26a0\ufe0f Raw data missing")
        st.success("\u2705 Analytics ready")     if bronze_ok else st.info("\u23f3 Pipeline not run yet")

    def _quick_metrics(self):
        data = self._load()
        if not data: return
        c1, c2 = st.columns(2)
        with c1:
            st.metric("Customers", fmt_num(len(data["customers"])))
            st.metric("Claims",    fmt_num(len(data["claims"])))
        with c2:
            st.metric("Policies",  fmt_num(len(data["policies"])))
            st.metric("Payments",  fmt_num(len(data["payments"])))

    def _data_ready(self):
        return all(
            os.path.isfile(os.path.join(BRONZE_DIR, f))
            for f in ["bronze_customers.parquet","bronze_policies.parquet",
                      "bronze_claims.parquet","bronze_payments.parquet"]
        )

    def _load(self):
        data = _load_bronze_data()
        if data is None:
            st.error("Failed to load data. Try regenerating.")
        return data

    def _generate_data(self):
        with st.spinner("Generating data…"):
            try:
                r = subprocess.run(
                    [PYTHON_EXE, os.path.join(BASE_DIR, "scripts", "generate_indian_data.py")],
                    capture_output=True, text=True, cwd=BASE_DIR, timeout=120,
                )
                if r.returncode == 0:
                    st.success("\u2705 Data generated!")
                    time.sleep(0.4)
                    self._run_pipeline()
                else:
                    st.error("Generation failed.")
                    if r.stderr:
                        with st.expander("Error"): st.code(r.stderr)
            except subprocess.TimeoutExpired:
                st.error("Timed out.")
            except Exception as e:
                st.error(f"Error: {e}")

    def _run_pipeline(self):
        with st.spinner("Running bronze pipeline…"):
            try:
                r = subprocess.run(
                    [PYTHON_EXE, os.path.join(BASE_DIR, "pipelines", "pandas_bronze_layer.py")],
                    capture_output=True, text=True, cwd=BASE_DIR, timeout=120,
                )
                if r.returncode == 0:
                    st.success("\u2705 Pipeline complete!")
                    _load_bronze_data.clear()
                    st.rerun()
                else:
                    st.error("Pipeline failed.")
                    if r.stderr:
                        with st.expander("Error"): st.code(r.stderr)
            except Exception as e:
                st.error(f"Error: {e}")

    def _route(self):
        v = st.session_state.get("view", "overview")
        {
            "overview":  self._view_overview,
            "summary":   self._view_summary,
            "customers": self._view_customers,
            "claims":    self._view_claims,
            "financial": self._view_financial,
            "trends":    self._view_trends,
            "quality":   self._view_quality,
            "upload":    self._view_upload,
        }.get(v, self._view_overview)()

    # ── Overview ──────────────────────────────────────────────────────────
    def _view_overview(self):
        left, right = st.columns([5, 3], gap="large")
        with left:
            st.markdown(
                '<div class="card"><h3>\U0001f3e2 Platform Overview</h3>'
                '<p>End-to-end data engineering pipeline for insurance analytics &mdash; '
                'raw ingestion → bronze-layer → interactive BI dashboards.</p></div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                '<div class="card"><h4>\U0001f527 Architecture</h4><ul>'
                '<li><b>Data Generation</b> – Synthetic Indian regional datasets</li>'
                '<li><b>Bronze Layer</b> – Validation &amp; Parquet conversion</li>'
                '<li><b>Analytics Engine</b> – Interactive KPI dashboards</li>'
                '<li><b>Quality Assurance</b> – Automated profiling</li>'
                '</ul></div>', unsafe_allow_html=True,
            )
            st.markdown(
                '<div class="card"><h4>\U0001f4bb Tech Stack</h4><ul>'
                '<li><b>Python 3.11</b> + <b>Pandas</b></li>'
                '<li><b>Streamlit</b> – Dashboard framework</li>'
                '<li><b>Plotly</b> – Interactive charts</li>'
                '<li><b>Apache Parquet</b> – Columnar storage</li>'
                '</ul></div>', unsafe_allow_html=True,
            )
        with right:
            st.markdown('<div class="card"><h3>\U0001f4c8 Statistics</h3></div>', unsafe_allow_html=True)
            data = self._load()
            if data:
                ca, cb = st.columns(2)
                with ca:
                    st.metric("Customers", fmt_num(len(data["customers"])))
                    st.metric("Claims",    fmt_num(len(data["claims"])))
                with cb:
                    st.metric("Policies",  fmt_num(len(data["policies"])))
                    st.metric("Payments",  fmt_num(len(data["payments"])))
                st.markdown("---")
                st.info(f"**Portfolio:** {fmt_inr(data['policies']['premium_amount'].sum())}")
                st.info(f"**Avg age:** {data['customers']['age'].mean():.0f} yrs")
                st.info(f"**Top states:** {', '.join(data['customers']['state'].value_counts().head(3).index)}")
                st.markdown("---")
                for nm in ["bronze_customers","bronze_policies","bronze_claims","bronze_payments"]:
                    fp = os.path.join(BRONZE_DIR, f"{nm}.parquet")
                    if os.path.isfile(fp):
                        st.caption(f"**{nm}** — {datetime.fromtimestamp(os.path.getmtime(fp)):%Y-%m-%d %H:%M}")
            else:
                st.info("Generate data to see statistics.")

    # ── Data Summary ──────────────────────────────────────────────────────
    def _view_summary(self):
        st.header("\U0001f4ca Data Summary")
        data = self._load()
        if not data: return
        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Customers", fmt_num(len(data["customers"])))
        c2.metric("Total Premium", fmt_inr(data["policies"]["premium_amount"].sum()))
        c3.metric("Total Claims",  fmt_inr(data["claims"]["claim_amount"].sum()))
        c4.metric("Avg Claim",     fmt_inr(data["claims"]["claim_amount"].mean()))
        st.markdown("---")
        l, r = st.columns(2)
        with l:
            d = data["policies"]["policy_type"].value_counts()
            fig = px.pie(values=d.values, names=d.index, title="Policy Type Distribution",
                         color_discrete_sequence=CHART_PALETTE)
            fig.update_traces(textposition="inside", textinfo="percent+label")
            show_chart(fig)
        with r:
            s = data["customers"]["state"].value_counts().head(10)
            fig = px.bar(x=s.values, y=s.index, orientation="h",
                         title="Top 10 States by Customers",
                         color=s.values, color_continuous_scale="Blues")
            fig.update_layout(yaxis=dict(categoryorder="total ascending"), showlegend=False)
            fig.update_coloraxes(showscale=False)
            show_chart(fig)
        l, r = st.columns(2)
        with l:
            pm = data["payments"]["payment_method"].value_counts()
            fig = px.bar(x=pm.index, y=pm.values, title="Payment Methods",
                         color=pm.values, color_continuous_scale="Teal")
            fig.update_layout(showlegend=False)
            fig.update_xaxes(tickangle=35)
            fig.update_coloraxes(showscale=False)
            show_chart(fig, 380)
        with r:
            df = data["policies"].copy()
            df["policy_start_date"] = pd.to_datetime(df["policy_start_date"], errors="coerce")
            mo = df.set_index("policy_start_date").resample("ME").size()
            fig = px.area(x=mo.index, y=mo.values, title="Monthly Policy Issuance",
                          color_discrete_sequence=[COLORS["secondary"]])
            fig.update_layout(xaxis_title="Month", yaxis_title="Policies")
            show_chart(fig, 380)

    # ── Customers ─────────────────────────────────────────────────────────
    def _view_customers(self):
        st.header("\U0001f465 Customer Insights")
        data = self._load()
        if not data: return
        c = data["customers"]
        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Avg Age",        f"{c['age'].mean():.1f} yrs")
        c2.metric("Avg Income",     fmt_inr(c["annual_income"].mean()))
        c3.metric("Male %",         f"{(c['gender']=='Male').mean()*100:.1f}%")
        c4.metric("Top Occupation", c["occupation"].mode().iloc[0])
        st.markdown("---")
        l, r = st.columns(2)
        with l:
            gd = c["gender"].value_counts()
            fig = px.pie(values=gd.values, names=gd.index, title="Gender Distribution",
                         color_discrete_sequence=[COLORS["secondary"], COLORS["accent"]])
            fig.update_traces(textposition="inside", textinfo="percent+label")
            show_chart(fig, 400)
        with r:
            fig = px.histogram(c, x="age", nbins=20, title="Age Distribution",
                               color_discrete_sequence=[COLORS["primary"]])
            fig.update_layout(bargap=0.15, xaxis_title="Age", yaxis_title="Count")
            show_chart(fig, 400)
        st.markdown("---")
        st.subheader("Income Analysis")
        l, r = st.columns(2)
        with l:
            inc = c.groupby("state")["annual_income"].mean().sort_values(ascending=False).head(10)
            fig = px.bar(x=inc.index, y=inc.values, title="Avg Income by State (Top 10)",
                         color=inc.values, color_continuous_scale="Greens")
            fig.update_layout(bargap=0.3, xaxis_title="State", yaxis_title="Avg Income (\u20b9)")
            fig.update_xaxes(tickangle=40)
            fig.update_coloraxes(showscale=False)
            show_chart(fig, 400)
        with r:
            fig = px.box(c, y="annual_income", title="Income Distribution",
                         color_discrete_sequence=[COLORS["warning"]])
            fig.update_layout(yaxis_title="Annual Income (\u20b9)")
            show_chart(fig, 400)
        st.markdown("---")
        st.subheader("Occupation Insights")
        l, r = st.columns(2)
        with l:
            occ = c["occupation"].value_counts().head(8)
            fig = px.bar(x=occ.values, y=occ.index, orientation="h",
                         title="Top Occupations", color=occ.values,
                         color_continuous_scale="Purples")
            fig.update_layout(yaxis=dict(categoryorder="total ascending"),
                              bargap=0.3, showlegend=False)
            fig.update_coloraxes(showscale=False)
            show_chart(fig, 400)
        with r:
            io = c.groupby("occupation")["annual_income"].mean().sort_values(ascending=False).head(8)
            fig = px.bar(x=io.index, y=io.values, title="Avg Income by Occupation",
                         color=io.values, color_continuous_scale="Blues")
            fig.update_layout(bargap=0.3, xaxis_title="Occupation",
                              yaxis_title="Avg Income (\u20b9)")
            fig.update_xaxes(tickangle=40)
            fig.update_coloraxes(showscale=False)
            show_chart(fig, 400)

    # ── Claims ────────────────────────────────────────────────────────────
    def _view_claims(self):
        st.header("\U0001f4cb Claims Analysis")
        data = self._load()
        if not data: return
        cl = data["claims"].copy()
        total = len(cl)
        appr  = len(cl[cl["claim_status"] == "Approved"])
        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Total Claims",  fmt_num(total))
        c2.metric("Avg Claim",     fmt_inr(cl["claim_amount"].mean()))
        c3.metric("Approval Rate", f"{appr/total*100 if total else 0:.1f}%")
        c4.metric("Total Payouts", fmt_inr(cl.loc[cl["claim_status"]=="Approved","claim_amount"].sum()))
        st.markdown("---")
        l, r = st.columns(2)
        with l:
            bins   = [0,50000,100000,300000,500000,1000000,float("inf")]
            labels = ["<50K","50K-1L","1L-3L","3L-5L","5L-10L",">10L"]
            cl["range"] = pd.cut(cl["claim_amount"], bins=bins, labels=labels)
            rd = cl["range"].value_counts().reindex(labels).fillna(0)
            fig = px.bar(x=rd.index.astype(str), y=rd.values,
                         title="Claims by Amount Range",
                         color=rd.values, color_continuous_scale="Reds")
            fig.update_layout(bargap=0.35, showlegend=False)
            fig.update_coloraxes(showscale=False)
            show_chart(fig)
        with r:
            ct = cl["claim_type"].value_counts()
            fig = px.pie(values=ct.values, names=ct.index, title="Claims by Type",
                         color_discrete_sequence=CHART_PALETTE)
            fig.update_traces(textposition="inside", textinfo="percent+label")
            show_chart(fig)
        st.markdown("---")
        l, r = st.columns(2)
        with l:
            sd = cl["claim_status"].value_counts()
            fig = px.bar(x=sd.index, y=sd.values, title="Claims by Status",
                         color=sd.index,
                         color_discrete_map={"Approved":"#10b981","Pending":"#f59e0b",
                                             "Rejected":"#ef4444","Under Investigation":"#3b82f6"})
            fig.update_layout(bargap=0.3, showlegend=False)
            show_chart(fig, 400)
        with r:
            ac = cl.groupby("claim_type")["claim_amount"].mean().sort_values(ascending=False)
            fig = px.bar(x=ac.values, y=ac.index, orientation="h",
                         title="Avg Claim by Type",
                         color=ac.values, color_continuous_scale="Viridis")
            fig.update_layout(yaxis=dict(categoryorder="total ascending"),
                              bargap=0.25, showlegend=False,
                              xaxis_title="Avg Claim (\u20b9)")
            fig.update_coloraxes(showscale=False)
            show_chart(fig, 400)

    # ── Financial ─────────────────────────────────────────────────────────
    def _view_financial(self):
        st.header("\U0001f4b0 Financial Metrics")
        data = self._load()
        if not data: return
        tp   = data["policies"]["premium_amount"].sum()
        ac   = data["claims"].loc[data["claims"]["claim_status"]=="Approved","claim_amount"].sum()
        cp   = data["payments"].loc[data["payments"]["payment_status"]=="Completed","payment_amount"].sum()
        lr   = ac/tp*100 if tp else 0
        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Total Premium", fmt_inr(tp))
        c2.metric("Claims Paid",   fmt_inr(ac))
        c3.metric("Collections",   fmt_inr(cp))
        c4.metric("Loss Ratio", f"{lr:.1f}%",
                  delta="Healthy" if lr < 70 else "High",
                  delta_color="normal" if lr < 70 else "inverse")
        st.markdown("---")
        l, r = st.columns(2)
        with l:
            pbt = data["policies"].groupby("policy_type")["premium_amount"].sum().sort_values(ascending=False)
            fig = px.bar(x=pbt.index, y=pbt.values, title="Premium by Policy Type",
                         color=pbt.values, color_continuous_scale="Blues")
            fig.update_layout(bargap=0.3, xaxis_title="Policy Type",
                              yaxis_title="Premium (\u20b9)")
            fig.update_xaxes(tickangle=35)
            fig.update_coloraxes(showscale=False)
            show_chart(fig)
        with r:
            pm = data["payments"]["payment_method"].value_counts()
            fig = px.pie(values=pm.values, names=pm.index, title="Payment Method Split",
                         color_discrete_sequence=CHART_PALETTE)
            fig.update_traces(textposition="inside", textinfo="percent+label")
            show_chart(fig)
        st.markdown("---")
        st.subheader("Advanced Analysis")
        l, r = st.columns(2)
        with l:
            pol = data["policies"]; clm = data["claims"]
            fs  = pol.groupby("policy_type").agg(premium=("premium_amount","sum")).reset_index()
            cm  = clm.merge(pol[["policy_id","policy_type"]], on="policy_id", how="left")
            cs  = (cm[cm["claim_status"]=="Approved"]
                   .groupby("policy_type").agg(claims=("claim_amount","sum")).reset_index())
            fs  = fs.merge(cs, on="policy_type", how="left").fillna(0)
            fs["lr"] = np.where(fs["premium"]>0, fs["claims"]/fs["premium"]*100, 0)
            fig = px.scatter(fs, x="premium", y="claims", size="lr", color="policy_type",
                             title="Premium vs Claims (bubble=loss ratio)",
                             hover_data=["lr"], color_discrete_sequence=CHART_PALETTE)
            fig.update_layout(xaxis_title="Premium (\u20b9)", yaxis_title="Claims (\u20b9)")
            show_chart(fig)
        with r:
            df = data["payments"].copy()
            df["payment_date"] = pd.to_datetime(df["payment_date"], errors="coerce")
            mo = (df[df["payment_status"]=="Completed"]
                  .set_index("payment_date").resample("ME")["payment_amount"].sum())
            fig = px.area(x=mo.index, y=mo.values, title="Monthly Collections",
                          color_discrete_sequence=[COLORS["accent"]])
            fig.update_layout(xaxis_title="Month", yaxis_title="Collections (\u20b9)")
            fig.update_xaxes(tickangle=35)
            show_chart(fig)

    # ── Trends ────────────────────────────────────────────────────────────
    def _view_trends(self):
        st.header("\U0001f4c8 Trends & Time-Series")
        data = self._load()
        if not data: return
        pol = data["policies"].copy()
        pol["policy_start_date"] = pd.to_datetime(pol["policy_start_date"], errors="coerce")
        pol_mo = pol.set_index("policy_start_date").resample("ME").size()
        clm = data["claims"].copy()
        clm["claim_date"] = pd.to_datetime(clm["claim_date"], errors="coerce")
        clm_mo = clm.set_index("claim_date").resample("ME").size()
        pay = data["payments"].copy()
        pay["payment_date"] = pd.to_datetime(pay["payment_date"], errors="coerce")
        pay_mo = (pay[pay["payment_status"]=="Completed"]
                  .set_index("payment_date").resample("ME")["payment_amount"].sum())

        st.subheader("Policy Issuance")
        l, r = st.columns(2)
        with l:
            fig = px.line(x=pol_mo.index, y=pol_mo.values, title="Monthly New Policies",
                          markers=True, color_discrete_sequence=[COLORS["secondary"]])
            fig.update_layout(xaxis_title="Month", yaxis_title="Policies")
            show_chart(fig, 380)
        with r:
            ptm = (pol.groupby([pol["policy_start_date"].dt.to_period("M"),"policy_type"])
                   .size().unstack(fill_value=0))
            # Ensure index is datetime-like for plotting; handle PeriodIndex robustly
            if isinstance(ptm.index, pd.PeriodIndex):
                ptm.index = ptm.index.to_timestamp()
            elif not isinstance(ptm.index, pd.DatetimeIndex):
                try:
                    ptm.index = pd.to_datetime(ptm.index, errors="coerce")
                except Exception:
                    # best-effort fallback; if conversion fails, leave index unchanged
                    pass
            fig = px.area(ptm, title="Policies by Type Over Time",
                          color_discrete_sequence=CHART_PALETTE)
            fig.update_layout(xaxis_title="Month", yaxis_title="Count")
            show_chart(fig, 380)

        st.markdown("---")
        st.subheader("Claims Trend")
        l, r = st.columns(2)
        with l:
            fig = px.bar(x=clm_mo.index, y=clm_mo.values, title="Monthly Claims Filed",
                         color_discrete_sequence=[COLORS["danger"]])
            fig.update_layout(xaxis_title="Month", yaxis_title="Claims Filed")
            show_chart(fig, 380)
        with r:
            ca = clm.set_index("claim_date").resample("ME")["claim_amount"].mean()
            fig = px.line(x=ca.index, y=ca.values, title="Avg Claim Amount Per Month",
                          markers=True, color_discrete_sequence=[COLORS["warning"]])
            fig.update_layout(xaxis_title="Month", yaxis_title="Avg Claim (\u20b9)")
            show_chart(fig, 380)

        st.markdown("---")
        st.subheader("Payment Collections")
        fig = px.area(x=pay_mo.index, y=pay_mo.values,
                      title="Monthly Collections (Completed)",
                      color_discrete_sequence=[COLORS["accent"]])
        fig.update_layout(xaxis_title="Month", yaxis_title="Collections (\u20b9)")
        show_chart(fig, 400)

    # ── Data Quality ──────────────────────────────────────────────────────
    def _view_quality(self):
        st.header("\U0001f50d Data Quality Report")
        data = self._load()
        if not data: return
        for name, df in data.items():
            with st.expander(f"\U0001f4c4 **{name.title()}** — {len(df):,} rows, {len(df.columns)} cols", expanded=True):
                tc = df.shape[0]*df.shape[1]
                nc = int(df.isnull().sum().sum())
                comp = (tc-nc)/tc*100 if tc else 100
                c1,c2,c3,c4 = st.columns(4)
                c1.metric("Rows",         f"{len(df):,}")
                c2.metric("Columns",      len(df.columns))
                c3.metric("Completeness", f"{comp:.1f}%")
                c4.metric("Duplicates",   f"{df.duplicated().sum():,}")
                nulls = df.isnull().sum(); nulls = nulls[nulls>0]
                if len(nulls):
                    st.markdown("**Columns with nulls:**")
                    for col, cnt in nulls.items():
                        pct = cnt/len(df)*100
                        badge = "badge-warn" if pct<10 else "badge-fail"
                        st.markdown(f'`{col}` — {cnt:,} nulls <span class="{badge}">{pct:.1f}%</span>', unsafe_allow_html=True)
                else:
                    st.markdown('<span class="badge-pass">No null values \u2714</span>', unsafe_allow_html=True)
                st.markdown("**Column types:**")
                st.dataframe(df.dtypes.astype(str).value_counts().rename("count").to_frame().T, use_container_width=True)
                num_cols = df.select_dtypes(include="number").columns.tolist()
                if num_cols:
                    st.markdown("**Numeric summary:**")
                    st.dataframe(df[num_cols].describe().round(2), use_container_width=True)

    # ── Upload ────────────────────────────────────────────────────────────
    def _view_upload(self):
        st.header("\U0001f4e4 Upload Your Data")
        st.markdown("Upload **CSV, JSON, Excel, or TXT** to analyse with the same pipeline.")
        schemas = {
            0: ("customers", ["customer_id","first_name","last_name","age","gender","state","city","annual_income","occupation"]),
            1: ("policies",  ["policy_id","customer_id","policy_type","premium_amount","sum_assured","policy_status"]),
            2: ("claims",    ["claim_id","policy_id","claim_type","claim_amount","claim_status","claim_date"]),
            3: ("payments",  ["payment_id","policy_id","payment_amount","payment_method","payment_status","payment_date"]),
        }
        for idx, tab in enumerate(st.tabs(["Customers","Policies","Claims","Payments"])):
            with tab:
                name, cols = schemas[idx]
                self._upload_tab(name, cols)

    def _upload_tab(self, name, required_cols):
        st.info("Accepted: **CSV, JSON, Excel (.xlsx), TXT**")
        up = st.file_uploader(f"Choose {name} file", type=["csv","json","xlsx","txt"], key=f"up_{name}")
        if not up: return
        try:
            ext = up.name.rsplit(".",1)[-1].lower()
            if ext == "csv":
                df = pd.read_csv(up)
            elif ext == "txt":
                up.seek(0)
                df = pd.read_csv(up, sep="\t")
                if len(df.columns) <= 1:
                    up.seek(0); df = pd.read_csv(up, sep=",")
            elif ext == "json":
                df = pd.read_json(up)
            else:
                df = pd.read_excel(up)
            st.success(f"Loaded **{len(df):,}** rows, **{len(df.columns)}** columns")
            st.dataframe(df.head(10), use_container_width=True)
            missing = [c for c in required_cols if c not in df.columns]
            if missing: st.warning(f"Missing columns: {', '.join(missing)}")
            else:       st.success("\u2705 All required columns present.")
            if st.button(f"Save {name.title()}", key=f"save_{name}", use_container_width=True, type="primary"):
                self._process_upload(df, name)
        except Exception as e:
            st.error(f"Error reading file: {e}")

    def _process_upload(self, df, name):
        with st.spinner(f"Saving {name}…"):
            try:
                df["ingestion_timestamp"] = datetime.now()
                df["source_file"]         = f"uploaded_{name}"
                ud = os.path.join(BASE_DIR, "data", "uploads")
                os.makedirs(ud, exist_ok=True)
                df.to_csv(    os.path.join(ud, f"uploaded_{name}.csv"),     index=False)
                df.to_parquet(os.path.join(ud, f"uploaded_{name}.parquet"), index=False)
                st.success(f"\u2705 Saved to data/uploads/ ({len(df):,} rows)")
                st.info("Uploaded data is stored separately — main pipeline data is unchanged.")
            except Exception as e:
                st.error(f"Error: {e}")


def main():
    InsuranceDashboard().run()

if __name__ == "__main__":
    main()
