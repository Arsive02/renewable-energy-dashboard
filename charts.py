import plotly.graph_objects as go

# Consistent color palette
COLORS = {
    "Solar":            "#F4A261",
    "Wind":             "#457B9D",
    "Hydro":            "#1D3557",
    "Biofuel":          "#2A9D8F",
    "Other":            "#A8DADC",
}
ACCENT_RED = "#E63946"
ACCENT_GRAY = "#8D99AE"
TEXT_COLOR = "#2B2D42"
GRID_COLOR = "#E8E8E8"

ENERGY_COL_MAP = {
    "Solar":   "solar_electricity",
    "Wind":    "wind_electricity",
    "Hydro":   "hydro_electricity",
    "Biofuel": "biofuel_electricity",
    "Other":   "other_renewable_exc_biofuel_electricity",
}


def _base_layout(**overrides):
    layout = dict(
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Helvetica Neue, Helvetica, Arial, sans-serif",
                  color=TEXT_COLOR, size=13),
        margin=dict(l=60, r=30, t=50, b=40),
        hovermode="x unified",
        showlegend=False,
        xaxis=dict(showgrid=False, showline=False, zeroline=False),
        yaxis=dict(gridcolor=GRID_COLOR, gridwidth=1, showline=False,
                   zeroline=False),
    )
    layout.update(overrides)
    return layout


def create_trend_chart(world_df):
    """Line chart: global renewable electricity generation by type over time.
    Labels placed directly at the end of each line — no legend needed."""
    fig = go.Figure()
    last_year = world_df["year"].max()

    for label, col in ENERGY_COL_MAP.items():
        y_vals = world_df[col]
        fig.add_trace(go.Scatter(
            x=world_df["year"],
            y=y_vals,
            name=label,
            mode="lines",
            line=dict(color=COLORS[label], width=2.5),
            hovertemplate="%{y:.0f} TWh<extra>" + label + "</extra>",
        ))
        # Direct label at the end of each line
        last_val = y_vals.iloc[-1]
        fig.add_annotation(
            x=last_year, y=last_val,
            text=f"  {label}",
            showarrow=False,
            xanchor="left",
            font=dict(size=11, color=COLORS[label], weight="bold"),
        )

    fig.update_layout(**_base_layout(
        title=dict(text="Global Renewable Electricity Generation by Type",
                   font=dict(size=15)),
        yaxis_title="Electricity (TWh)",
        margin=dict(l=60, r=80, t=45, b=35),
    ))
    return fig


def create_country_bar_chart(top_countries_df):
    """Horizontal bar chart: top countries by renewable share.
    Values labeled on bars — no axis clutter needed."""
    df = top_countries_df.sort_values("renewables_share_elec", ascending=True)
    colors = [COLORS["Hydro"]] * len(df)
    colors[-1] = COLORS["Biofuel"]  # highlight top country

    fig = go.Figure(go.Bar(
        x=df["renewables_share_elec"],
        y=df["country"],
        orientation="h",
        marker_color=colors,
        text=[f"{v:.1f}%" for v in df["renewables_share_elec"]],
        textposition="outside",
        textfont=dict(size=11),
        hovertemplate="%{y}: %{x:.1f}%<extra></extra>",
    ))

    fig.update_layout(**_base_layout(
        title=dict(text="Top 10 Countries by Renewable Electricity Share",
                   font=dict(size=15)),
        xaxis=dict(showgrid=False, showline=False, zeroline=False,
                   showticklabels=False, range=[0, 115]),
        yaxis=dict(showgrid=False, showline=False, zeroline=False),
        margin=dict(l=110, r=50, t=45, b=35),
    ))
    return fig


def _nudge_labels(values, min_gap=0.8):
    """Spread overlapping y-values apart so labels don't collide."""
    items = sorted(enumerate(values), key=lambda t: t[1])
    nudged = [0.0] * len(values)
    for pos, (idx, val) in enumerate(items):
        if pos > 0:
            prev_val = nudged[items[pos - 1][0]]
            val = max(val, prev_val + min_gap)
        nudged[idx] = val
    return nudged


def create_slope_chart(slope_df):
    """Slope chart: renewable type share shift between two years.
    Each line is labeled directly at its endpoints — no legend."""
    fig = go.Figure()
    start_year = slope_df["start_year"].iloc[0]
    end_year = slope_df["end_year"].iloc[0]

    # Pre-compute nudged label positions to prevent overlap
    start_nudged = _nudge_labels(slope_df["start_share"].tolist())
    end_nudged = _nudge_labels(slope_df["end_share"].tolist())

    for i, (_, row) in enumerate(slope_df.iterrows()):
        color = COLORS.get(row["type"], ACCENT_GRAY)
        fig.add_trace(go.Scatter(
            x=[start_year, end_year],
            y=[row["start_share"], row["end_share"]],
            mode="lines+markers",
            name=row["type"],
            line=dict(color=color, width=3),
            marker=dict(size=8, color=color),
            hovertemplate=(
                f'{row["type"]}<br>'
                f'{start_year}: {row["start_share"]:.1f}%<br>'
                f'{end_year}: {row["end_share"]:.1f}%<extra></extra>'
            ),
        ))
        # Direct labels at each endpoint (nudged to avoid overlap)
        fig.add_annotation(
            x=start_year, y=start_nudged[i],
            text=f'{row["type"]} {row["start_share"]:.1f}%  ',
            showarrow=False, xanchor="right",
            font=dict(size=11, color=color, weight="bold"),
        )
        fig.add_annotation(
            x=end_year, y=end_nudged[i],
            text=f'  {row["end_share"]:.1f}% {row["type"]}',
            showarrow=False, xanchor="left",
            font=dict(size=11, color=color, weight="bold"),
        )

    fig.update_layout(**_base_layout(
        title=dict(
            text=f"Renewable Mix Shift: {start_year} vs {end_year}",
            font=dict(size=15)),
        xaxis=dict(
            tickvals=[start_year, end_year],
            ticktext=[str(start_year), str(end_year)],
            tickfont=dict(size=13, weight="bold"),
            showgrid=False, showline=False, zeroline=False,
            range=[start_year - 5, end_year + 5],
        ),
        yaxis=dict(
            showgrid=False, showline=False, zeroline=False,
            showticklabels=False,
        ),
        margin=dict(l=120, r=120, t=45, b=35),
    ))
    return fig


def create_target_chart(trajectory_df):
    """Line chart: actual renewables % vs IEA Net Zero target pathway.
    Three lines labeled directly — no legend."""
    fig = go.Figure()

    actual = trajectory_df[trajectory_df["series"] == "Actual"]
    target = trajectory_df[trajectory_df["series"] == "IEA Net Zero Target"]
    trend = trajectory_df[trajectory_df["series"] == "Current Pace"]

    fig.add_trace(go.Scatter(
        x=actual["year"], y=actual["renewables_share_elec"],
        name="Actual", mode="lines",
        line=dict(color=COLORS["Biofuel"], width=3),
        hovertemplate="%{x}: %{y:.1f}%<extra>Actual</extra>",
    ))

    if not trend.empty:
        fig.add_trace(go.Scatter(
            x=trend["year"], y=trend["renewables_share_elec"],
            name="Current Pace", mode="lines",
            line=dict(color=ACCENT_GRAY, width=2, dash="dot"),
            hovertemplate="%{x}: %{y:.1f}%<extra>Current Pace</extra>",
        ))
        # Label at end of trend line
        last_trend = trend.iloc[-1]
        fig.add_annotation(
            x=last_trend["year"], y=last_trend["renewables_share_elec"],
            text=f'  Current Pace ({last_trend["renewables_share_elec"]:.0f}%)',
            showarrow=False, xanchor="left",
            font=dict(size=11, color=ACCENT_GRAY),
        )

    fig.add_trace(go.Scatter(
        x=target["year"], y=target["renewables_share_elec"],
        name="IEA Net Zero Target", mode="lines",
        line=dict(color=ACCENT_RED, width=2.5, dash="dash"),
        hovertemplate="%{x}: %{y:.1f}%<extra>IEA Target</extra>",
    ))

    # Label at end of target line
    fig.add_annotation(
        x=2050, y=90,
        text="  IEA Target (90%)",
        showarrow=False, xanchor="left",
        font=dict(size=11, color=ACCENT_RED, weight="bold"),
    )

    # Label the actual line
    actual_last = actual.iloc[-1]
    fig.add_annotation(
        x=actual_last["year"], y=actual_last["renewables_share_elec"],
        text=f'Actual ({actual_last["renewables_share_elec"]:.0f}%)  ',
        showarrow=False, xanchor="right",
        font=dict(size=11, color=COLORS["Biofuel"], weight="bold"),
    )

    fig.update_layout(**_base_layout(
        title=dict(text="Actual Progress vs. Climate Target Pathway",
                   font=dict(size=15)),
        yaxis_title="Renewable Share (%)",
        yaxis=dict(gridcolor=GRID_COLOR, showline=False, zeroline=False,
                   range=[0, 100]),
        margin=dict(l=60, r=140, t=45, b=35),
    ))
    return fig
