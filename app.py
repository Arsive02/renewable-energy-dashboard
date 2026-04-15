import streamlit as st
from data_processing import (
    load_data, get_world_data, get_top_countries,
    get_slope_data, get_target_trajectory, get_kpi_metrics,
    get_leading_country,
)
from charts import (
    create_trend_chart, create_country_bar_chart,
    create_slope_chart, create_target_chart,
)

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Global Renewable Energy Transition",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* tighter top padding */
    .block-container { padding-top: 1.5rem; padding-bottom: 1rem; }

    /* KPI card styling */
    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E8E8E8;
        border-top: 3px solid #2A9D8F;
        border-radius: 8px;
        padding: 16px 20px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    }
    div[data-testid="stMetric"] label {
        font-size: 0.85rem !important;
        color: #6B7280 !important;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        font-size: 1.8rem !important;
        font-weight: 700 !important;
        color: #2B2D42 !important;
    }

    /* Custom KPI card for leading country */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E8E8E8;
        border-top: 3px solid #2A9D8F;
        border-radius: 8px;
        padding: 16px 20px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
        text-align: left;
    }
    .kpi-card .kpi-label {
        font-size: 0.85rem;
        color: #6B7280;
        margin-bottom: 4px;
    }
    .kpi-card .kpi-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #2B2D42;
        line-height: 1.2;
    }
    .kpi-card .kpi-sub {
        font-size: 0.9rem;
        color: #2A9D8F;
        margin-top: 2px;
    }
</style>
""", unsafe_allow_html=True)


# ── Data loading ─────────────────────────────────────────────────────────────
df = load_data()

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("Filters")
    year_range = st.slider(
        "Year Range", min_value=2000, max_value=2024,
        value=(2000, 2024), step=1,
    )

# ── Prepare data ─────────────────────────────────────────────────────────────
world_df = get_world_data(df, year_range)
kpis = get_kpi_metrics(world_df)
top_countries = get_top_countries(df, n=10, year=year_range[1])
slope_data = get_slope_data(world_df, start_year=year_range[0], end_year=year_range[1])
trajectory_data = get_target_trajectory(world_df)
leading_name, leading_pct = get_leading_country(df, year=year_range[1])


# ── Header ───────────────────────────────────────────────────────────────────
st.title("Global Renewable Energy Transition")
st.caption(
    f"Source: Our World in Data — Energy Dataset ({year_range[0]}–{year_range[1]})  |  "
    "github.com/owid/energy-data  |  License: CC BY"
)

# ── Act 1: KPI Cards ────────────────────────────────────────────────────────
k1, k2, k3, k4 = st.columns(4)

with k1:
    st.metric(
        label=f"Total Renewable Generation ({kpis['latest_year']})",
        value=f"{kpis['total_twh']:,.0f} TWh",
        delta=f"{kpis['delta_twh']:+,.0f} TWh YoY" if kpis["delta_twh"] else None,
    )
with k2:
    st.metric(
        label=f"Renewable Share of Electricity ({kpis['latest_year']})",
        value=f"{kpis['share_pct']:.1f}%",
        delta=f"{kpis['delta_share']:+.1f} pp YoY" if kpis["delta_share"] else None,
    )
with k3:
    st.metric(
        label=f"Year-over-Year Growth ({kpis['latest_year']})",
        value=f"{kpis['growth_pct']:+.1f}%" if kpis["growth_pct"] else "N/A",
    )
with k4:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Leading Country ({kpis['latest_year']})</div>
        <div class="kpi-value">{leading_name}</div>
        <div class="kpi-sub">{leading_pct}% renewable electricity</div>
    </div>
    """, unsafe_allow_html=True)


st.markdown("<div style='height: 12px'></div>", unsafe_allow_html=True)

# ── Act 2: Trend + Country Comparison ───────────────────────────────────────
col_left, col_right = st.columns([1.2, 1])

with col_left:
    fig_trend = create_trend_chart(world_df)
    st.plotly_chart(fig_trend, width="stretch")

with col_right:
    fig_bar = create_country_bar_chart(top_countries)
    st.plotly_chart(fig_bar, width="stretch")


st.markdown("<div style='height: 8px'></div>", unsafe_allow_html=True)

# ── Act 3: Slope Chart + Target Trajectory ──────────────────────────────────
col_left2, col_right2 = st.columns(2)

with col_left2:
    fig_slope = create_slope_chart(slope_data)
    st.plotly_chart(fig_slope, width="stretch")

with col_right2:
    fig_target = create_target_chart(trajectory_data)
    st.plotly_chart(fig_target, width="stretch")


# ── Download Presentation ────────────────────────────────────────────────────
st.markdown("---")
import os
pptx_path = "output/presentation.pptx"
if os.path.exists(pptx_path):
    with open(pptx_path, "rb") as f:
        st.download_button(
            label="Download Presentation (PPTX)",
            data=f,
            file_name="Renewable_Energy_Dashboard_Presentation.pptx",
            mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        )

# ── Footer ───────────────────────────────────────────────────────────────────
st.caption(
    "**Data Citation:** Hannah Ritchie, Pablo Rosado and Max Roser (2023) — "
    "\"Energy\" *Our World in Data.* https://github.com/owid/energy-data  \n"
    "Dashboard designed following *Storytelling with Data* principles "
    "(Knaflic, 2015) — maximizing signal, minimizing noise."
)
