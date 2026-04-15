"""Generate the final PowerPoint presentation from the template with polished design."""

import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
import plotly.io as pio

from data_processing import (
    load_data, get_world_data, get_top_countries,
    get_slope_data, get_target_trajectory, get_kpi_metrics,
    get_leading_country,
)
from charts import (
    create_trend_chart, create_country_bar_chart,
    create_slope_chart, create_target_chart,
)

TEMPLATE_PATH = "files/INFO 4602 5602 - Individual Project Presentation Final Report Template - Dashboards.pptx"
OUTPUT_PATH = "output/presentation.pptx"
CHART_DIR = "output"

# Design tokens
DARK = RGBColor(0x2B, 0x2D, 0x42)
TEAL = RGBColor(0x2A, 0x9D, 0x8F)
LIGHT_GRAY = RGBColor(0x6B, 0x72, 0x80)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BG_LIGHT = RGBColor(0xF8, 0xF9, 0xFA)

TITLE_FONT = "Calibri Light"
BODY_FONT = "Calibri"


def _add_accent_bar(slide, prs):
    """Add a thin teal accent bar at the top of a content slide."""
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        left=0, top=0,
        width=prs.slide_width, height=Pt(4),
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()


def _style_title(slide, text, font_size=28):
    """Style the title placeholder with Calibri Light and dark color."""
    title_shape = slide.shapes[0]
    tf = title_shape.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.text = text
    p.font.name = TITLE_FONT
    p.font.size = Pt(font_size)
    p.font.color.rgb = DARK
    p.font.bold = True


def _set_bullets(shape, items, font_size=14, leading_bold=False):
    """Set bulleted content with consistent styling.
    items: list of (text, is_bold, color) or just strings."""
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True

    for i, item in enumerate(items):
        if isinstance(item, tuple):
            text, bold, color = item
        else:
            text = item
            bold = leading_bold and i == 0
            color = DARK

        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = text
        p.font.name = BODY_FONT
        p.font.size = Pt(font_size)
        p.font.color.rgb = color
        p.font.bold = bold
        p.space_after = Pt(8)
        p.space_before = Pt(2)


def _export_chart(fig, filename, width=1100, height=650):
    """Export a Plotly figure as PNG."""
    path = os.path.join(CHART_DIR, filename)
    pio.write_image(fig, path, width=width, height=height, scale=2)
    return path


def generate_presentation():
    """Generate the full PowerPoint from template + live data."""
    df = load_data()
    world = get_world_data(df)
    kpis = get_kpi_metrics(world)
    top_countries = get_top_countries(df, n=10)
    slope = get_slope_data(world)
    trajectory = get_target_trajectory(world)
    leading_name, leading_pct = get_leading_country(df)

    # Create charts and export as PNG
    fig_trend = create_trend_chart(world)
    fig_bar = create_country_bar_chart(top_countries)
    fig_slope = create_slope_chart(slope)
    fig_target = create_target_chart(trajectory)

    os.makedirs(CHART_DIR, exist_ok=True)
    path_trend = _export_chart(fig_trend, "chart_trend.png")
    path_bar = _export_chart(fig_bar, "chart_bar.png")
    path_slope = _export_chart(fig_slope, "chart_slope.png")
    path_target = _export_chart(fig_target, "chart_target.png")

    # Load template
    prs = Presentation(TEMPLATE_PATH)
    slides = list(prs.slides)

    # ── Slide 1: Title ───────────────────────────────────────────────────
    s1 = slides[0]
    _add_accent_bar(s1, prs)

    tf = s1.shapes[0].text_frame
    tf.clear()
    p1 = tf.paragraphs[0]
    p1.text = "INFO 5602"
    p1.font.name = TITLE_FONT
    p1.font.size = Pt(36)
    p1.font.color.rgb = DARK
    p1.font.bold = True
    p2 = tf.add_paragraph()
    p2.text = "Information Visualization"
    p2.font.name = TITLE_FONT
    p2.font.size = Pt(24)
    p2.font.color.rgb = LIGHT_GRAY

    tf2 = s1.shapes[1].text_frame
    tf2.clear()
    lines = [
        ("Individual Project Presentation", False, LIGHT_GRAY, 16),
        ("Global Renewable Energy Transition", True, TEAL, 22),
        ("", False, DARK, 12),
        ("Siva", True, DARK, 18),
    ]
    for i, (text, bold, color, size) in enumerate(lines):
        p = tf2.paragraphs[0] if i == 0 else tf2.add_paragraph()
        p.text = text
        p.font.name = BODY_FONT
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.font.bold = bold

    # ── Slide 2: Table of Contents ──────────────────────────────────────
    _add_accent_bar(slides[1], prs)
    # Re-style existing title
    _style_title(slides[1], "Table of Contents", 28)
    # Re-style the TOC body with consistent font
    toc_items = [
        "Context / environment for dashboard design and development",
        "Motivation for dashboard (why this dashboard impacts the real-world)",
        "3 key research questions that my dashboard seeks to answer",
        "(Real-world) data source and discussion",
        "Presentation and discussion of individual dashboard charts",
        "Presentation and discussion of dashboard",
        "Answers to 3 key research questions and any recommendations",
        "URL / web link for online hosted dashboard (optional)",
    ]
    _set_bullets(slides[1].shapes[1], toc_items, font_size=15)

    # ── Slide 3: Context ─────────────────────────────────────────────────
    _add_accent_bar(slides[2], prs)
    _style_title(slides[2], "Context", 28)
    _set_bullets(slides[2].shapes[1], [
        "The world faces a critical challenge: transitioning from fossil fuels to renewable energy to combat climate change.",
        "Energy decisions made today shape emissions trajectories for decades \u2014 understanding current adoption patterns is essential for policy and investment.",
        "This dashboard examines global renewable energy data from Our World in Data (2000\u20132024) covering 200+ countries and territories.",
        "Designed following Storytelling with Data principles (Knaflic, 2015): high data-ink ratio, pre-attentive attributes, and a top-left to bottom-right narrative flow.",
        f"Key finding: global renewable electricity generation reached {kpis['total_twh']:,.0f} TWh in {kpis['latest_year']}, representing {kpis['share_pct']:.1f}% of all electricity.",
    ])

    # ── Slide 4: Motivation ──────────────────────────────────────────────
    _add_accent_bar(slides[3], prs)
    _style_title(slides[3], "Motivation", 28)
    _set_bullets(slides[3].shapes[1], [
        "Climate urgency: The IEA Net Zero roadmap requires renewables to supply ~90% of electricity by 2050, up from ~32% today.",
        "Investment decisions: Governments and investors need clear data on which renewable technologies are scaling fastest to allocate capital effectively.",
        "Policy benchmarking: Countries can learn from leaders \u2014 understanding why Norway, Denmark, and Austria succeed informs evidence-based policy design.",
        "Public awareness: A clear, accessible visualization bridges the gap between complex energy data and public understanding of the energy transition.",
        "This dashboard turns 130 variables across 200+ countries into an actionable story about where we are and where we need to be.",
    ])

    # ── Slide 5: Research Questions ──────────────────────────────────────
    _add_accent_bar(slides[4], prs)
    _style_title(slides[4], "Research Questions", 28)
    _set_bullets(slides[4].shapes[1], [
        ("RQ1", True, TEAL),
        "How has global renewable energy adoption changed over the past two decades (2000\u20132024)?",
        "",
        ("RQ2", True, TEAL),
        "Which countries are leading the renewable energy transition, and what types of renewables dominate their electricity mix?",
        "",
        ("RQ3", True, TEAL),
        "Is the current pace of renewable energy growth sufficient to meet global climate targets (IEA Net Zero by 2050)?",
    ], font_size=15)

    # ── Slide 6: Data Source ─────────────────────────────────────────────
    _add_accent_bar(slides[5], prs)
    _style_title(slides[5], "Data Source", 28)
    _set_bullets(slides[5].shapes[1], [
        ("Our World in Data \u2014 Energy Dataset", True, TEAL),
        "URL: https://github.com/owid/energy-data",
        "Coverage: 200+ countries and territories, 1900\u20132025, 130 variables",
        "Key variables: renewable electricity generation by type (solar, wind, hydro, biofuel), share of electricity from renewables, year-over-year growth rates",
        "Underlying sources: Energy Institute Statistical Review of World Energy, Ember Global Electricity Review, U.S. EIA",
        "License: Creative Commons BY \u2014 free for academic and commercial use with attribution",
        "Processing: Data filtered to 2000\u20132024; regional aggregates separated from individual country analysis",
    ])

    # ── Slide 7: Individual Charts ───────────────────────────────────────
    _add_accent_bar(slides[6], prs)
    _style_title(slides[6], "Individual Dashboard Charts", 28)
    # Clear placeholder text
    slides[6].shapes[1].text_frame.clear()
    # Add 4 charts in a 2x2 grid
    chart_w = Inches(4.8)
    chart_h = Inches(2.55)
    margin_left = Inches(0.4)
    margin_top = Inches(1.5)
    gap_x = Inches(0.3)
    gap_y = Inches(0.15)

    for idx, path in enumerate([path_trend, path_bar, path_slope, path_target]):
        col = idx % 2
        row = idx // 2
        left = margin_left + col * (chart_w + gap_x)
        top = margin_top + row * (chart_h + gap_y)
        slides[6].shapes.add_picture(path, left, top, chart_w, chart_h)

    # ── Slide 8: Dashboard Discussion ────────────────────────────────────
    _add_accent_bar(slides[7], prs)
    _style_title(slides[7], "Dashboard \u2014 Storytelling Structure", 28)
    _set_bullets(slides[7].shapes[1], [
        ("The dashboard reads top-left to bottom-right as a 3-act narrative:", True, DARK),
        "",
        ("Act 1 \u2014 Setup (KPIs)", True, TEAL),
        "Four key metrics establish the current state: total generation, renewable share, growth rate, and the leading country.",
        "",
        ("Act 2 \u2014 Conflict (Trend + Comparison)", True, TEAL),
        "The line chart reveals explosive solar/wind growth while the bar chart identifies which nations lead.",
        "",
        ("Act 3 \u2014 Resolution (Slope + Target)", True, TEAL),
        "The slope chart shows how the renewable mix shifted over two decades; the target chart reveals the gap between current pace and climate goals.",
        "",
        "Design: no legends (direct labels), no chart borders, consistent color palette, pre-attentive color saturation to highlight top country.",
    ], font_size=13)

    # ── Slide 9: Answers & Recommendations ───────────────────────────────
    _add_accent_bar(slides[8], prs)
    _style_title(slides[8], "Answers & Recommendations", 28)

    yr_start = world[world["year"] == 2000]
    yr_end = world[world["year"] == world["year"].max()]
    start_twh = yr_start["renewables_electricity"].values[0] if len(yr_start) > 0 else 0
    end_twh = yr_end["renewables_electricity"].values[0] if len(yr_end) > 0 else 0
    fold = end_twh / start_twh if start_twh > 0 else 0
    solar_start = yr_start["solar_electricity"].values[0] if len(yr_start) > 0 else 0
    solar_end = yr_end["solar_electricity"].values[0] if len(yr_end) > 0 else 0
    solar_fold = solar_end / solar_start if solar_start > 0 else 0

    _set_bullets(slides[8].shapes[1], [
        ("RQ1", True, TEAL),
        f"Global renewable electricity grew from {start_twh:,.0f} TWh (2000) to {end_twh:,.0f} TWh ({kpis['latest_year']}) \u2014 a {fold:.1f}x increase. Solar grew {solar_fold:.0f}x, making it the fastest-growing source.",
        "",
        ("RQ2", True, TEAL),
        f"{leading_name} leads at {leading_pct}% renewable electricity. Hydro-rich nations dominate the top 10, but solar and wind are the primary growth drivers globally.",
        "",
        ("RQ3", True, TEAL),
        f"At the current pace (~{kpis['growth_pct']:.0f}% YoY), renewables will not reach the IEA 90% target by 2050. Accelerated solar/wind deployment and grid-scale storage are needed.",
        "",
        ("Recommendations:", True, DARK),
        "(1) Accelerate solar/wind in developing nations. (2) Invest in grid-scale storage. (3) Benchmark against Denmark \u2014 90%+ renewable electricity is achievable even without large hydro.",
    ], font_size=13)

    # ── Slide 10: URL ────────────────────────────────────────────────────
    _add_accent_bar(slides[9], prs)
    _style_title(slides[9], "Dashboard Access", 28)
    _set_bullets(slides[9].shapes[1], [
        ("Run locally:", True, TEAL),
        "streamlit run app.py",
        "",
        ("Interactive features:", True, TEAL),
        "Use the sidebar year range slider to explore different time periods.",
        "",
        ("Data source:", True, TEAL),
        "https://github.com/owid/energy-data",
    ], font_size=16)

    # Save
    prs.save(OUTPUT_PATH)
    print(f"Presentation saved to {OUTPUT_PATH}")
    return OUTPUT_PATH


if __name__ == "__main__":
    generate_presentation()
