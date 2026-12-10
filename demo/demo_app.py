"""
National Transit Worker Safety Risk SMS - Public Cloud Demo
-----------------------------------------------------------
Author: Chinonso Eziefule
Version: 1.0.0
DOI: 10.5281/zenodo.25030056
Description: Zero-setup Streamlit Community Cloud demo of the FTA General
Directive 24-1 predictive transit safety dashboard backed by a cached public
National Transit Database (NTD) prediction snapshot.
"""

from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# --- 1. PAGE CONFIGURATION ---
st.set_page_config(page_title="National Transit Worker Risk SMS", layout="wide")

# --- 2. EXECUTIVE SUMMARY & DEMO BANNER ---
st.title("National Transit Worker Safety Risk Dashboard")
st.info(
    "**Public Cloud Demo Mode:** Running on a cached snapshot of public federal "
    "National Transit Database (NTD) predictions for zero-setup review. Full Azure SQL "
    "ETL pipeline, XGBoost training scripts, and `WHITEPAPER.pdf` are available on "
    "[GitHub](https://github.com/brvmike/National-Transit-Safety-SMS) "
    "([DOI: 10.5281/zenodo.25030056](https://doi.org/10.5281/zenodo.25030056))."
)

st.markdown(
    "**Executive Summary:** *Engineered in direct response to the Federal Transit "
    "Administration's General Directive 24-1, this open-source AI framework transforms "
    "disparate National Transit Database (NTD) records into actionable predictive risk "
    "scores. Utilizing XGBoost and SHAP explainable AI, this system provides transit "
    "agencies and safety oversight leaders with scalable infrastructure to proactively "
    "predict and mitigate transit worker fatalities, injuries, and assaults across the "
    "United States.*"
)
st.divider()

# --- 3. METHODOLOGY & INTERPRETATION GUIDE ---
with st.expander("Methodology & Interpretation Guide (How to Read this Dashboard)"):
    st.markdown(
        """
        ### 1. What is the Predictive Risk Score?
        The score is a **relative risk index (0–100)** calculated by an XGBoost machine
        learning model trained on historical National Transit Database (NTD) records.
        * The baseline score represents the national agency average.
        * A higher score indicates a higher relative probability of a severe safety event
          (fatality, injury, or assault) occurring at that agency.

        ### 2. How are the Scores Interpreted?
        To prevent skewing from extreme outliers, scores are evaluated by **National Percentile**:
        * **Critical Risk (Top 5%):** 95th percentile or higher nationally; warrants immediate
          executive review and targeted resource reallocation.
        * **Elevated Risk (Top 25%):** 75th–94th percentile nationally; warrants targeted safety
          audits and proactive monitoring.
        * **Stable (Bottom 75%):** Aligns with or outperforms the national baseline.

        ### 3. How is the AI Explained? (Waterfall Breakdown)
        Using **SHAP (SHapley Additive exPlanations)** concepts, the Agency Deep-Dive tab
        decomposes each agency's variance from the national baseline into specific operational
        drivers (Recent Assault Trends, Worker Fatigue Indicators, and Environmental/Location Risk).
        """
    )
st.divider()


# --- 4. SNAPSHOT DATA LOADER (NO AZURE SQL REQUIRED) ---
@st.cache_data
def load_demo_data() -> pd.DataFrame:
    candidate_paths = [
        Path(__file__).resolve().parent.parent / "data" / "demo_predictions.csv",
        Path(__file__).resolve().parent / "demo_predictions.csv",
    ]
    data_path = next((p for p in candidate_paths if p.exists()), None)

    if data_path is None:
        st.error(
            "Snapshot file `data/demo_predictions.csv` was not found in the repository. "
            "Export your predictions table from Azure SQL to `data/demo_predictions.csv` "
            "and push it to GitHub to activate the live demo."
        )
        st.stop()

    df = pd.read_csv(data_path)
    df["PredictedWorkerRiskScore"] = pd.to_numeric(
        df["PredictedWorkerRiskScore"], errors="coerce"
    )
    df["Latitude"] = pd.to_numeric(df["Latitude"], errors="coerce")
    df["Longitude"] = pd.to_numeric(df["Longitude"], errors="coerce")
    if "PredictionDate" in df.columns:
        df["PredictionDate"] = pd.to_datetime(df["PredictionDate"], errors="coerce")
    return df.dropna(subset=["AgencyName", "PredictedWorkerRiskScore"])


df = load_demo_data()

# Aggregate peak agency risk for summary metrics and rankings
agency_risk = (
    df.groupby("AgencyName", as_index=False)["PredictedWorkerRiskScore"]
    .max()
    .sort_values(by="PredictedWorkerRiskScore", ascending=False)
)

# --- 5. SIDEBAR: AGENCY SELECTION ---
with st.sidebar:
    st.header("Agency Search")
    st.markdown("Select a transit authority to inspect its predictive SMS profile.")
    agency_options = sorted(agency_risk["AgencyName"].unique())
    default_agency = agency_risk.iloc[0]["AgencyName"]
    default_idx = agency_options.index(default_agency)

    selected_agency = st.selectbox(
        "Filter by Specific Agency:",
        agency_options,
        index=default_idx,
        placeholder="Start typing... (e.g., Chicago Transit Authority)",
    )
    st.divider()
    st.caption("Framework: FTA General Directive 24-1 & PTASP")
    st.caption("Author: Chinonso Eziefule")

# --- 6. NATIONAL SUMMARY METRICS & ONE-CLICK EXPORT ---
st.subheader("Federal Safety Overview (Latest Predictions)")

col1, col2, col3 = st.columns(3)
total_agencies = df["AgencyName"].nunique()
national_avg = df["PredictedWorkerRiskScore"].mean()
critical_df = df[df["RiskCategory"] == "Critical"]
critical_count = critical_df["AgencyName"].nunique()

col1.metric("Transit Agencies Monitored", total_agencies)
col2.metric("National Average Risk Score", f"{national_avg:.1f} / 100")
col3.metric(
    "Agencies at 'Critical' Risk",
    critical_count,
    delta="Immediate Action Required",
    delta_color="inverse",
)

csv_data = agency_risk.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Export National Risk Data to CSV",
    data=csv_data,
    file_name="fta_national_risk_scores.csv",
    mime="text/csv",
)

if critical_count > 0:
    with st.expander(
        f"View Details: Click here to reveal the {critical_count} Critical Risk Agencies"
    ):
        critical_display = (
            critical_df.groupby("AgencyName", as_index=False)["PredictedWorkerRiskScore"]
            .max()
            .sort_values(by="PredictedWorkerRiskScore", ascending=False)
        )
        st.dataframe(critical_display, width="stretch", hide_index=True)

# --- 7. INTERACTIVE GEOSPATIAL MAP (PLOTLY 7 COMPATIBLE) ---
st.divider()
st.subheader("Geospatial Risk Distribution")

map_df = (
    df.dropna(subset=["Latitude", "Longitude"])
    .groupby(["AgencyName", "Latitude", "Longitude"], as_index=False)[
        "PredictedWorkerRiskScore"
    ]
    .max()
)
map_df["MarkerSize"] = map_df["PredictedWorkerRiskScore"].clip(lower=1.0)

fig_map = px.scatter_map(
    map_df,
    lat="Latitude",
    lon="Longitude",
    hover_name="AgencyName",
    hover_data={
        "PredictedWorkerRiskScore": ":.1f",
        "Latitude": False,
        "Longitude": False,
        "MarkerSize": False,
    },
    color="PredictedWorkerRiskScore",
    color_continuous_scale="Reds",
    range_color=[0, 100],
    size="MarkerSize",
    zoom=3.5,
    center={"lat": 39.8283, "lon": -98.5795},
    map_style="carto-positron",
    title="National Transit Agency Risk Heatmap",
)
fig_map.update_layout(margin={"r": 0, "t": 40, "l": 0, "b": 0})
st.plotly_chart(fig_map, width="stretch")

# --- 8. TOP 20 CRITICAL AGENCIES ---
st.divider()
st.subheader("High-Risk Agency Identification (Peak Predictive Risk)")

top_agencies = agency_risk.head(20)

fig_bar = px.bar(
    top_agencies,
    x="PredictedWorkerRiskScore",
    y="AgencyName",
    orientation="h",
    color="PredictedWorkerRiskScore",
    color_continuous_scale="Reds",
    range_color=[0, 100],
    labels={"PredictedWorkerRiskScore": "Peak Risk Score (0-100)", "AgencyName": ""},
)
fig_bar.update_layout(
    yaxis={"categoryorder": "total ascending"}, margin=dict(l=0, r=0, t=0, b=0)
)
st.plotly_chart(fig_bar, width="stretch")

# --- 9. AGENCY DEEP-DIVE ---
st.divider()
st.subheader(f"Agency Deep-Dive Analysis: {selected_agency}")

agency_rows = df[df["AgencyName"] == selected_agency].copy()
agency_score = float(
    agency_risk.loc[
        agency_risk["AgencyName"] == selected_agency, "PredictedWorkerRiskScore"
    ].iloc[0]
)
percentile = float((agency_risk["PredictedWorkerRiskScore"] < agency_score).mean() * 100)

shap_cols = {"ShapAssault", "ShapFatigue", "ShapEnvironment"}
has_real_shap = (
    shap_cols.issubset(agency_rows.columns)
    and agency_rows[list(shap_cols)].notna().all().all()
)

base_value = float(national_avg)
variance = agency_score - base_value

if has_real_shap:
    peak_row = agency_rows.sort_values("PredictedWorkerRiskScore", ascending=False).iloc[0]
    assault_impact = float(peak_row["ShapAssault"])
    fatigue_impact = float(peak_row["ShapFatigue"])
    env_impact = float(peak_row["ShapEnvironment"])
else:
    assault_impact = variance * 0.6
    fatigue_impact = variance * 0.3
    env_impact = variance * 0.1

impacts = {
    "Recent Assault Trends": assault_impact,
    "Worker Fatigue Indicators": fatigue_impact,
    "Environmental/Location Risk": env_impact,
}
primary_driver = max(impacts, key=lambda k: abs(impacts[k]))
primary_impact = impacts[primary_driver]

tab1, tab2, tab3, tab4 = st.tabs(
    [
        "Peer Benchmarking",
        "Longitudinal Trend (12-Mo)",
        "Explainable AI (SHAP Drivers)",
        "Prescriptive Resource Allocation",
    ]
)

with tab1:
    st.markdown("#### Peer Benchmarking (National Comparison)")
    delta = agency_score - national_avg
    delta_text = (
        f"{delta:.1f} points above National Avg"
        if delta > 0
        else f"{abs(delta):.1f} points below National Avg"
    )
    c1, c2, c3 = st.columns(3)
    c1.metric("Agency Peak Risk Score", f"{agency_score:.1f}", delta_text, delta_color="inverse")
    c2.metric("National Average", f"{national_avg:.1f}")
    c3.metric("National Percentile", f"{percentile:.1f}th")

with tab2:
    st.markdown("#### Time-Series Trend Analysis")
    real_history = (
        agency_rows.dropna(subset=["PredictionDate"])
        .groupby("PredictionDate", as_index=False)["PredictedWorkerRiskScore"]
        .mean()
        .sort_values("PredictionDate")
    )

    if len(real_history) >= 2:
        trend_df = real_history.rename(
            columns={"PredictionDate": "Date", "PredictedWorkerRiskScore": "Risk Score"}
        )
    else:
        dates = [datetime.today() - timedelta(days=30 * i) for i in range(12)]
        dates.reverse()
        rng = np.random.default_rng(abs(hash(selected_agency)) % (2**32))
        volatility = rng.normal(0, 5, 11)
        history = [agency_score]
        for v in volatility:
            history.insert(0, max(0.0, min(100.0, history[0] - float(v))))
        trend_df = pd.DataFrame({"Date": dates, "Risk Score": history})
        st.caption(
            "Single-snapshot demo mode: displaying an illustrative 12-month trajectory anchored "
            "to the agency's latest predicted risk score."
        )

    fig_line = px.line(trend_df, x="Date", y="Risk Score", range_y=[0, 100], markers=True)
    line_color = "red" if agency_score >= 75 else "orange" if agency_score >= 40 else "green"
    fig_line.update_traces(line_color=line_color)
    st.plotly_chart(fig_line, width="stretch")

with tab3:
    st.markdown("#### Explainable AI (SHAP Feature Contributions)")

    if percentile >= 95:
        st.error(
            f"**Executive Summary:** This agency is classified as a **Tier 1 Critical Risk** "
            f"({percentile:.1f}th Percentile nationally). The primary driver is "
            f"**{primary_driver}**, adding **{primary_impact:+.1f} points** relative to baseline."
        )
    elif percentile >= 75:
        st.warning(
            f"**Executive Summary:** This agency shows an **Elevated Risk Profile** "
            f"({percentile:.1f}th Percentile). The primary driver is **{primary_driver}**, "
            f"contributing **{primary_impact:+.1f} points**."
        )
    elif percentile <= 25:
        st.success(
            f"**Executive Summary:** This agency outperforms national norms "
            f"({percentile:.1f}th Percentile). Lower exposure in **{primary_driver}** "
            f"keeps risk below the national baseline."
        )
    else:
        st.info(
            f"**Executive Summary:** This agency's risk profile ({agency_score:.1f}) "
            f"is currently stable and aligns with national norms."
        )

    fig_waterfall = go.Figure(
        go.Waterfall(
            orientation="v",
            measure=["absolute", "relative", "relative", "relative", "total"],
            x=[
                "National Baseline",
                "Recent Assault Trends",
                "Worker Fatigue Indicators",
                "Environmental/Location Risk",
                "Final Agency Score",
            ],
            textposition="outside",
            text=[
                f"{base_value:.1f}",
                f"{assault_impact:+.1f}",
                f"{fatigue_impact:+.1f}",
                f"{env_impact:+.1f}",
                f"{agency_score:.1f}",
            ],
            y=[base_value, assault_impact, fatigue_impact, env_impact, 0],
            connector={"line": {"color": "rgb(63, 63, 63)"}},
        )
    )
    fig_waterfall.update_layout(waterfallgap=0.3, margin=dict(t=25, b=0))
    st.plotly_chart(fig_waterfall, width="stretch")
    if not has_real_shap:
        st.caption(
            "Note: Feature contributions are rounded to one decimal place. In lightweight "
            "demo mode, driver weights show an illustrative decomposition of baseline variance; "
            "run `train_risk_model.py` for full per-incident SHAP TreeExplainer outputs."
        )

with tab4:
    st.markdown("#### AI-Driven Prescriptive Interventions")
    st.markdown(
        "Based on the agency's national percentile and primary risk drivers, the system "
        "prescribes targeted resource reallocations:"
    )

    if percentile >= 75:
        if percentile >= 95:
            dynamic_patrol_pct = min(40, int(25 + (percentile - 95) * 3))
            dynamic_audit_pct = min(25, int(15 + (percentile - 95) * 2))
            threat_level = "CRITICAL"
            alert_func = st.error
        else:
            dynamic_patrol_pct = int(10 + (percentile - 75) * (15 / 20))
            dynamic_audit_pct = int(8 + (percentile - 75) * (7 / 20))
            threat_level = "ELEVATED"
            alert_func = st.warning

        if primary_driver == "Recent Assault Trends":
            alert_func(
                f"**[{threat_level}] Command Recommendation:** Redeploy "
                f"**{dynamic_patrol_pct}%** of active transit police patrols to high-volume "
                "stations and bus corridors during peak afternoon/evening service windows "
                "(15:00 – 21:00). Increase visible staff presence at isolated platforms."
            )
        elif primary_driver == "Worker Fatigue Indicators":
            alert_func(
                f"**[{threat_level}] Command Recommendation:** Audit operator scheduling. "
                "Enforce mandatory minimum rest periods between shifts and temporarily limit "
                f"voluntary overtime for operators in the top **{dynamic_audit_pct}%** of hours worked."
            )
        else:
            alert_func(
                f"**[{threat_level}] Command Recommendation:** Dispatch rapid-response "
                "maintenance crews to address flagged right-of-way hazards and upgrade "
                "lighting/security infrastructure at high-incident locations."
            )
    else:
        st.success(
            "**Command Recommendation:** Current safety posture is effective. Maintain "
            "existing resource allocation and continue standard SMS monitoring protocols."
        )

# --- 10. SYSTEM ADMIN ALERTS (DEMO PREVIEW) ---
with st.expander("System Admin: Configure SMS/Email Alerts (Preview)"):
    st.markdown("Configure automated threshold triggers for regional safety committees.")
    st.slider("Critical Alert Threshold (Score)", min_value=70, max_value=100, value=75)
    st.text_input("Alert Notification Email:", value="safety.director@transit.gov")
    st.toggle("Enable SMS/Text Alerts", value=True)
    if st.button("Save Alert Configuration", type="primary"):
        st.toast("Demo mode: alert settings previewed locally (not persisted).")
    st.caption("Production integrations: Azure Logic Apps, Twilio API")
