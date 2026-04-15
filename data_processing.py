import os
import pandas as pd
import numpy as np
import streamlit as st

DATA_URL = "https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv"
DATA_PATH = "data/owid-energy-data.csv"

# Aggregates to exclude when filtering for individual countries
AGGREGATES = {
    "World", "Africa", "Asia", "Europe", "North America", "South America",
    "Oceania", "European Union (27)", "High-income countries",
    "Low-income countries", "Lower-middle-income countries",
    "Upper-middle-income countries", "ASEAN (Ember)",
    "Africa (Ember)", "Asia Pacific (Ember)", "Europe (Ember)",
    "Latin America and Caribbean (Ember)", "Middle East (Ember)",
    "North America (Ember)", "OECD (Ember)", "World (Ember)",
    "Non-OECD (Ember)", "G20 (Ember)", "G7 (Ember)",
    "EU27+1 (Ember)", "BRICS (Ember)",
}

ENERGY_TYPES = ["solar", "wind", "hydro", "biofuel", "other_renewables"]

ENERGY_COLS = {
    "solar": "solar_electricity",
    "wind": "wind_electricity",
    "hydro": "hydro_electricity",
    "biofuel": "biofuel_electricity",
    "other_renewables": "other_renewable_exc_biofuel_electricity",
}

SHARE_COLS = {
    "solar": "solar_share_elec",
    "wind": "wind_share_elec",
    "hydro": "hydro_share_elec",
    "biofuel": "biofuel_share_elec",
    "other_renewables": "other_renewables_share_elec_exc_biofuel",
}


@st.cache_data(ttl=86400)
def load_data():
    if os.path.exists(DATA_PATH):
        df = pd.read_csv(DATA_PATH)
    else:
        df = pd.read_csv(DATA_URL)
    df["year"] = df["year"].astype(int)
    return df


def get_world_data(df, year_range=(2000, 2024)):
    mask = (df["country"] == "World") & (df["year"].between(*year_range))
    world = df.loc[mask].copy().sort_values("year")
    for col in list(ENERGY_COLS.values()) + list(SHARE_COLS.values()):
        if col in world.columns:
            world[col] = world[col].fillna(0)
    return world


def get_country_data(df):
    mask = (
        df["iso_code"].notna()
        & (df["iso_code"].str.len() == 3)
        & (~df["country"].isin(AGGREGATES))
    )
    return df.loc[mask].copy()


def get_top_countries(df, n=10, year=None):
    countries = get_country_data(df)
    if year is None:
        year = countries["year"].max()
    latest = countries[countries["year"] == year].copy()
    latest = latest.dropna(subset=["renewables_share_elec"])
    latest = latest[latest["renewables_share_elec"] > 0]
    top = latest.nlargest(n, "renewables_share_elec")
    return top[["country", "renewables_share_elec", "solar_share_elec",
                "wind_share_elec", "hydro_share_elec"]].reset_index(drop=True)


def get_slope_data(world_df, start_year=2000, end_year=None):
    if end_year is None:
        end_year = world_df["year"].max()
    rows = []
    for label, col in SHARE_COLS.items():
        start_val = world_df.loc[world_df["year"] == start_year, col]
        end_val = world_df.loc[world_df["year"] == end_year, col]
        start_v = start_val.values[0] if len(start_val) > 0 else 0
        end_v = end_val.values[0] if len(end_val) > 0 else 0
        nice_label = label.replace("_", " ").title()
        if nice_label == "Other Renewables":
            nice_label = "Other"
        rows.append({
            "type": nice_label,
            "start_year": start_year,
            "end_year": end_year,
            "start_share": round(start_v, 2),
            "end_share": round(end_v, 2),
        })
    return pd.DataFrame(rows)


def get_target_trajectory(world_df):
    actual = world_df[["year", "renewables_share_elec"]].dropna().copy()
    actual["series"] = "Actual"

    latest_year = int(actual["year"].max())
    latest_val = actual.loc[actual["year"] == latest_year, "renewables_share_elec"].values[0]

    # IEA Net Zero target: ~90% renewable electricity by 2050
    target_years = list(range(latest_year, 2051))
    target_values = np.linspace(latest_val, 90, len(target_years))
    target_df = pd.DataFrame({
        "year": target_years,
        "renewables_share_elec": target_values,
        "series": "IEA Net Zero Target",
    })

    # Trend extrapolation: use last 5-year CAGR
    five_ago_val = actual.loc[actual["year"] == latest_year - 5, "renewables_share_elec"]
    if len(five_ago_val) > 0:
        annual_increase = (latest_val - five_ago_val.values[0]) / 5
        trend_years = list(range(latest_year, 2051))
        trend_values = [latest_val + annual_increase * (y - latest_year) for y in trend_years]
        trend_df = pd.DataFrame({
            "year": trend_years,
            "renewables_share_elec": trend_values,
            "series": "Current Pace",
        })
    else:
        trend_df = pd.DataFrame()

    return pd.concat([actual, target_df, trend_df], ignore_index=True)


def get_kpi_metrics(world_df):
    latest_year = world_df["year"].max()
    prev_year = latest_year - 1

    latest = world_df[world_df["year"] == latest_year].iloc[0]
    prev = world_df[world_df["year"] == prev_year].iloc[0] if prev_year in world_df["year"].values else None

    total_twh = latest["renewables_electricity"]
    share_pct = latest["renewables_share_elec"]

    delta_twh = total_twh - prev["renewables_electricity"] if prev is not None else None
    delta_share = share_pct - prev["renewables_share_elec"] if prev is not None else None

    # YoY growth rate
    growth_pct = (delta_twh / prev["renewables_electricity"] * 100) if prev is not None and prev["renewables_electricity"] > 0 else None

    return {
        "latest_year": int(latest_year),
        "total_twh": round(total_twh, 1),
        "delta_twh": round(delta_twh, 1) if delta_twh is not None else None,
        "share_pct": round(share_pct, 1),
        "delta_share": round(delta_share, 1) if delta_share is not None else None,
        "growth_pct": round(growth_pct, 1) if growth_pct is not None else None,
    }


def get_leading_country(df, year=None):
    countries = get_country_data(df)
    if year is None:
        year = countries["year"].max()
    latest = countries[countries["year"] == year].dropna(subset=["renewables_share_elec"])
    if latest.empty:
        return "N/A", 0
    top = latest.nlargest(1, "renewables_share_elec").iloc[0]
    return top["country"], round(top["renewables_share_elec"], 1)
