"""PumpWatch: presentation dashboard for the water pump model (Issue #27).

Run from the team-WTM folder:
    uv run streamlit run app/dashboard.py

Layout and widgets only. Every number comes from team_wtm.analysis.results
(or team_wtm.analysis.glossary), which verify each report against the selected
model's manifest. Nothing here fits a model or rescores the holdout.

Tabs: Overview · The data · Model results (incl. regions) · What the model relies
on · Summary & recommendations · Glossary. The sidebar picks a region.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from team_wtm.analysis import results
from team_wtm.analysis.glossary import CATEGORIES, glossary_terms
from team_wtm.analysis.overview import AGE_BANDS
from team_wtm.artifacts import read_json

# --- Colours: blue/orange = data series, status colours only with a label ----
BLUE, ORANGE, GREY = "#2a78d6", "#eb6834", "#c3c2b7"
TEAL, NAVY, INK, MUTED = "#0f8f7e", "#0f1f33", "#1d2939", "#667085"
CONDITION_COLORS = {
    "functional": "#0ca30c",
    "functional needs repair": "#fab219",
    "non functional": "#d03b3b",
}
STATUS_COLORS = {
    results.SUPPORTED: ("#e7f6ec", "#1b7a3d"),
    results.SUPPORTED_WITH_LIMITS: ("#fff6e0", "#946200"),
    results.PARTLY: ("#fdecea", "#b42318"),
}
SMALL = f"fewer than {results.MIN_REPAIRS} real repairs"
QUANTITY_CAVEAT = (
    "Only if <b>water quantity is known before the visit</b>: it is recorded at "
    "the same visit as the condition. Otherwise plan B applies (the same model "
    "without quantity, macro F1 0.658), which still needs its own saved model."
)
MARGIN = {"l": 0, "r": 0, "t": 30, "b": 0}

st.set_page_config(page_title="PumpWatch", page_icon="💧", layout="wide")

st.markdown(
    f"""
<style>
[data-testid="stSidebar"] {{ background: {NAVY}; }}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] *,
[data-testid="stSidebar"] h2 {{ color: #e6edf5; }}
[data-testid="stSidebar"] code {{ background: rgba(255,255,255,0.14);
  color: #e6edf5 !important; }}
.side-label {{ color: #3fd0b5 !important; font-size: 0.78rem; font-weight: 700;
  letter-spacing: 0.08em; margin: 1.2rem 0 0.3rem; }}
.side-card {{ background: rgba(255,255,255,0.06); border-radius: 10px;
  padding: 0.7rem 0.9rem; font-size: 0.85rem; line-height: 1.5; }}
.hero-title {{ font-size: 2.6rem; font-weight: 800; color: {INK}; margin: 0; }}
.badge {{ display: inline-block; background: {TEAL}; color: white; font-size: 0.72rem;
  font-weight: 700; letter-spacing: 0.06em; padding: 0.3rem 0.8rem;
  border-radius: 999px; margin-left: 0.7rem; vertical-align: middle; }}
.hero-sub {{ color: {MUTED}; font-size: 0.95rem; margin: 0.2rem 0 0.8rem; }}
.kpi {{ background: #f6f8fb; border: 1px solid #e4e7ec; border-radius: 12px;
  padding: 0.9rem 1rem; height: 100%; }}
.kpi-value {{ font-size: 1.9rem; font-weight: 800; color: {INK}; }}
.kpi-label {{ font-size: 0.85rem; color: {MUTED}; }}
.kpi-note {{ font-size: 0.75rem; color: {MUTED}; margin-top: 0.2rem; }}
.box {{ border-radius: 10px; padding: 0.8rem 1rem; margin-bottom: 0.7rem;
  border-left: 5px solid; font-size: 0.92rem; }}
.box-green {{ background: #e7f6ec; border-color: #1b7a3d; color: #14532d; }}
.box-red {{ background: #fdecea; border-color: #b42318; color: #7a1a12; }}
.box-yellow {{ background: #fff6e0; border-color: #d99a00; color: #6b4700; }}
.box-blue {{ background: #eaf2fd; border-color: {BLUE}; color: #173b6b; }}
.term {{ background: #f6f8fb; border: 1px solid #e4e7ec; border-radius: 12px;
  padding: 1rem 1.1rem; margin-bottom: 0.9rem; min-height: 11rem; }}
.term h4 {{ margin: 0 0 0.2rem; font-size: 1.02rem; color: {INK}; }}
.term .cat {{ font-size: 0.7rem; color: {TEAL}; font-weight: 700;
  letter-spacing: 0.05em; text-transform: uppercase; }}
.term p {{ margin: 0.4rem 0 0; font-size: 0.9rem; color: #344054; }}
.term .ours {{ color: {INK}; background: white; border-radius: 8px;
  padding: 0.4rem 0.6rem; margin-top: 0.6rem; font-size: 0.85rem; }}
.pill {{ display: inline-block; font-size: 0.75rem; font-weight: 700;
  padding: 0.15rem 0.6rem; border-radius: 999px; margin-right: 0.4rem; }}
.question {{ background: {NAVY}; color: white; border-radius: 14px;
  padding: 1.1rem 1.4rem; font-size: 1.15rem; margin: 0.3rem 0 1rem; }}
.message {{ background: #f6f8fb; border-radius: 12px; padding: 1.1rem 1.2rem;
  height: 100%; border: 1px solid #e4e7ec; }}
.message-number {{ font-size: 2.8rem; font-weight: 800; line-height: 1.1; }}
.message-title {{ font-size: 1.05rem; font-weight: 700; color: {INK};
  margin-top: 0.3rem; }}
.message p {{ font-size: 0.9rem; color: #344054; margin: 0.4rem 0 0; }}
.rank {{ display: flex; justify-content: space-between; background: #f6f8fb;
  border-left: 5px solid {ORANGE}; border-radius: 8px; padding: 0.55rem 0.9rem;
  margin-bottom: 0.45rem; color: {INK}; }}
.rank span {{ color: {MUTED}; font-size: 0.85rem; }}
.step {{ background: #f6f8fb; border: 1px solid #e4e7ec; border-radius: 12px;
  padding: 0.9rem 1.1rem; height: 100%; min-height: 9.5rem; }}
.step h4 {{ margin: 0.2rem 0; color: {INK}; font-size: 1rem; }}
.step p {{ font-size: 0.88rem; color: #344054; margin: 0; }}
.step .cat {{ font-size: 0.7rem; color: {TEAL}; font-weight: 700;
  letter-spacing: 0.05em; text-transform: uppercase; }}
.question-sub {{ font-size: 0.95rem; opacity: 0.9; }}
.hyp {{ background: #f6f8fb; border: 1px solid #e4e7ec; border-radius: 10px;
  padding: 0.6rem 0.7rem; height: 100%; min-height: 8.2rem; font-size: 0.85rem;
  color: {INK}; }}
.grid {{ display: grid; gap: 1rem; grid-auto-rows: 1fr; align-items: stretch;
  margin-bottom: 0.9rem; }}
.grid > div {{ height: auto !important; min-height: 0 !important;
  margin-bottom: 0 !important; }}
.caption {{ font-size: 0.8rem; color: {MUTED}; font-style: italic; }}
</style>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Data: read once, verified, shared by all tabs
# ---------------------------------------------------------------------------


@st.cache_data
def load():
    manifest = results.manifest_path()
    names = [
        "model_comparison",
        "per_condition",
        "quantity",
        "regional_groups",
        "age_groups",
        "region_age_groups",
        "region_comparison",
        "region_transfer",
        "feature_groups",
    ]
    tables = {name: results.read_table(name, manifest) for name in names}
    holdout = results.read_report("holdout", manifest)
    importance, description = results.read_importance(manifest)
    return {
        "identity": results.model_identity(manifest),
        "settings": read_json(manifest),
        "tables": tables,
        "holdout": holdout,
        "importance": importance,
        "description": description,
        "glossary": glossary_terms(manifest),
        "overview": results.read_overview(),
        "column_sets": results.column_set_scores(manifest),
    }


try:
    data = load()
except (FileNotFoundError, KeyError, ValueError) as error:
    st.error(f"Could not load verified results: {error}")
    st.stop()

identity = data["identity"]
tables = data["tables"]
scores = data["holdout"]["scores"]
regions = results.group_view(tables["regional_groups"], "region")
transfer = tables["region_transfer"].set_index("region")
seen, unseen = tables["region_comparison"].iloc[0], tables["region_comparison"].iloc[1]
baseline = tables["model_comparison"].set_index("model").loc["majority_baseline"]
map_regions, groups, overview_summary = data["overview"]


# ---------------------------------------------------------------------------
# Small building blocks
# ---------------------------------------------------------------------------


def kpi(column, value, label, note=""):
    column.markdown(
        f'<div class="kpi"><div class="kpi-value">{value}</div>'
        f'<div class="kpi-label">{label}</div><div class="kpi-note">{note}</div></div>',
        unsafe_allow_html=True,
    )


# Download button on every chart: PNG at 300 dpi (plotly draws at 96 dpi,
# so scale = 300 / 96).
PLOT_CONFIG = {
    "toImageButtonOptions": {
        "format": "png",
        "scale": 300 / 96,
        "filename": "pumpwatch",
    }
}


def plot(figure, **kwargs):
    """Show a plotly chart; its download button saves a 300 dpi PNG."""
    st.plotly_chart(figure, config=PLOT_CONFIG, **kwargs)


def box(text, colour):
    st.markdown(f'<div class="box box-{colour}">{text}</div>', unsafe_allow_html=True)


def card_grid(cards, columns):
    """A row of cards that are always the same height (CSS grid)."""
    st.markdown(
        f'<div class="grid" style="grid-template-columns:repeat({columns},1fr)">'
        + "".join(cards)
        + "</div>",
        unsafe_allow_html=True,
    )


def caption(text):
    text = text.replace("`", "")
    st.markdown(f'<div class="caption">{text}</div>', unsafe_allow_html=True)


def gauge(value, title, colour):
    figure = go.Figure(
        go.Indicator(
            mode="gauge",
            value=value * 100,
            title={"text": title, "font": {"size": 14, "color": MUTED}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": MUTED},
                "bar": {"color": colour, "thickness": 0.3},
                "bgcolor": "#f2f4f7",
                "borderwidth": 0,
            },
        )
    )
    figure.add_annotation(
        x=0.5,
        y=0.02,
        xref="paper",
        yref="paper",
        xanchor="center",
        yanchor="bottom",
        text=f"{value:.1%}" if value else "0%",
        showarrow=False,
        font={"size": 40, "color": colour},
    )
    figure.update_layout(height=230, margin={"l": 35, "r": 35, "t": 50, "b": 0})
    return figure


def explainer(title, text):
    with st.expander(f"💡 {title}"):
        st.markdown(text)


def compare_cards(row, reference, specs, same_text):
    """KPI cards for one setup, each with its difference to a reference setup."""
    columns = st.columns(len(specs))
    for column, (key, label, fmt, better) in zip(columns, specs):
        value, base = row[key], reference[key]
        diff = value - base
        if abs(diff) < 1e-12:
            note = same_text
        else:
            good = (diff > 0) == (better == "higher")
            size = f"{abs(diff) * 100:.0f} pts" if "%" in fmt else fmt.format(abs(diff))
            note = (
                f"{'▲' if diff > 0 else '▼'} {size} · {'better' if good else 'worse'}"
            )
        kpi(column, fmt.format(value), label, note)


def tanzania_map(table, colour, size, hover, scale, label, range_color=None):
    """Regions as bubbles on a map of Tanzania (needs internet for the outlines)."""
    figure = px.scatter_geo(
        table,
        lat="latitude",
        lon="longitude",
        size=size,
        color=colour,
        hover_name="region",
        hover_data=hover,
        text="region",
        color_continuous_scale=scale,
        range_color=range_color,
        size_max=38,
        labels={colour: label},
    )
    figure.update_traces(
        textposition="top center",
        textfont={"size": 10, "color": INK},
        marker={"line": {"width": 1, "color": "white"}},
    )
    figure.update_geos(
        fitbounds="locations",
        resolution=50,
        showcountries=True,
        countrycolor="#98a2b3",
        showland=True,
        landcolor="#f6f8fb",
        showocean=True,
        oceancolor="#eaf2fd",
        showlakes=True,
        lakecolor="#eaf2fd",
        projection_type="mercator",
    )
    figure.update_layout(height=560, margin={"l": 0, "r": 0, "t": 10, "b": 0})
    return figure


# ---------------------------------------------------------------------------
# Sidebar: model card and region spotlight
# ---------------------------------------------------------------------------

with st.sidebar:
    st.markdown("## 💧 PumpWatch")
    st.markdown(
        '<div class="side-label">🎯 REGION SPOTLIGHT</div>', unsafe_allow_html=True
    )
    st.markdown(
        "Pick a region to see how well the model finds its repairs "
        "(Model results → Regions)."
    )
    region_names = regions.sort_values("Region")["Region"].tolist()
    default = region_names.index("Mbeya") if "Mbeya" in region_names else 0
    region = st.selectbox(
        "Region", region_names, index=default, label_visibility="collapsed"
    )
    picked = regions.set_index("Region").loc[region]
    st.markdown(
        f'<div class="side-card"><b>{region}</b><br>'
        f"{picked['Records']:,} pumps · {picked['Real repairs']} need repair<br>"
        f"{'✅ enough data' if picked['Reliable'] else '⚠️ too small to judge'}</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="side-label">🧾 MODEL ID CARD</div>', unsafe_allow_html=True
    )
    st.markdown(
        f'<div class="side-card">{identity.model_label}<br>'
        f"Column set <b>{identity.features}</b> ({identity.feature_count} columns)<br>"
        f"Run <code>{identity.run_id}</code><br>"
        f"{identity.development_records:,} development · "
        f"{identity.holdout_records:,} holdout pumps</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="side-label">⚠️ READ WITH CARE</div>', unsafe_allow_html=True
    )
    st.markdown(
        '<div class="side-card">The model predicts the condition <b>recorded at a '
        "survey visit</b>, using patterns (associations) it learned from past "
        "records. It does not show causes and does not forecast future "
        "failures.</div>",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------

st.markdown(
    '<div class="hero-title">💧 PumpWatch <span class="badge">MAINTENANCE TRIAGE'
    "</span></div>"
    f'<div class="hero-sub">{identity.model_label} · macro F1 {scores["macro_f1"]:.2f} '
    f"on {identity.holdout_records:,} unseen pumps · "
    f"{identity.development_records + identity.holdout_records:,} Tanzanian "
    "waterpoints · pick a region in the sidebar</div>",
    unsafe_allow_html=True,
)

(
    tab_home,
    tab_data,
    tab_results,
    tab_why,
    tab_summary,
    tab_terms,
) = st.tabs(
    [
        "🏠 Overview",
        "📂 The data",
        "📊 Model results",
        "🔍 What the model relies on",
        "📝 Summary & recommendations",
        "📚 Glossary",
    ]
)


# ---------------------------------------------------------------------------
# Tab 0: overview (the story in one screen)
# ---------------------------------------------------------------------------

with tab_home:
    # --- 1. Problem and goal
    st.markdown("### 🚰 Problem")
    card_grid(
        [
            (
                '<div class="step"><span class="cat">Why it matters</span>'
                "<h4>Many water pumps fail</h4><p>Reliable access to clean water "
                "depends on finding pumps that are failing, need repair or no longer "
                "work. Checking every pump costs time and money.</p></div>"
            ),
            (
                '<div class="step"><span class="cat">What we predict</span>'
                "<h4>Three recorded conditions</h4><p><b>functional</b> · "
                "<b>functional needs repair</b> · <b>non functional</b>, as recorded "
                "at a survey visit. This is a supervised multiclass classification "
                "problem.</p></div>"
            ),
        ],
        2,
    )

    st.markdown("### 🎯 Goal")
    card_grid(
        [
            f'<div class="hyp"><span class="pill" style="background:#eaf2fd;'
            f'color:#173b6b">{number}</span><br>{text}</div>'
            for number, text in [
                (
                    "1",
                    "Explore and assess the quality of the Tanzanian water-point data.",
                ),
                ("2", "Identify factors associated with pump functionality."),
                ("3", "Develop and compare machine-learning classification models."),
                (
                    "4",
                    "Communicate findings that may support maintenance prioritisation.",
                ),
            ]
        ],
        4,
    )

    # --- 2. Research questions
    st.markdown("### ❓ Research questions")
    st.markdown(
        '<div class="question">❓ <b>Main question:</b> which location, '
        "construction, water-supply and management characteristics are "
        "associated with recorded waterpoint condition?<br>"
        '<span class="question-sub">🤖 <b>Modelling question:</b> how well can '
        "these characteristics distinguish the three states on records held out "
        "from training?</span></div>",
        unsafe_allow_html=True,
    )
    with st.expander("Initial research questions (project README)"):
        st.markdown(
            "- Are older pumps more likely to require repair or become "
            "non-functional?\n"
            "- Does pump or extraction type influence functionality?\n"
            "- Are particular regions or basins associated with higher failure "
            "rates?\n"
            "- How are water quantity and water quality related to pump status?\n"
            "- Does management structure show an association with pump "
            "functionality?\n"
            "- Does installer or funder information provide useful predictive "
            "information?\n"
            "- Which features are most useful for distinguishing pumps that need "
            "repair from fully functional pumps?\n"
            "- Can geographical and predictive information help identify areas "
            "where maintenance attention may be most valuable?"
        )

    # --- 3. Hypotheses (wording only; results are in the Summary tab)
    st.markdown("### 🧪 Hypotheses")
    card_grid(
        [
            f'<div class="hyp"><span class="pill" style="background:#eaf2fd;'
            f'color:#173b6b">{row["ID"]}</span><br>{row["Hypothesis"]}</div>'
            for _, row in results.hypotheses_view().iterrows()
        ],
        3,
    )
    caption("Wording from the Sprint 1 research framework")

    # --- 4. Data
    st.markdown("### 📂 Data")
    counts = overview_summary["conditions"]
    total = overview_summary["records"]
    card_grid(
        [
            (
                '<div class="step"><span class="cat">Source</span>'
                "<h4>Taarifa and the Tanzanian Ministry of Water</h4><p>Via the "
                "DrivenData competition 'Pump it Up: Data Mining the Water Table'. "
                "Records from 2002 to 2013.</p></div>"
            ),
            (
                '<div class="step"><span class="cat">Size</span>'
                f"<h4>{total:,} labelled waterpoints</h4><p>40 columns: location, "
                "pump technology, water source, quantity and quality, management, "
                "payment, population and construction year.</p></div>"
            ),
            '<div class="step"><span class="cat">Target</span>'
            "<h4>Recorded condition</h4><p>"
            + " · ".join(
                f"{name}: {count / total:.0%}" for name, count in counts.items()
            )
            + "</p></div>",
            (
                '<div class="step"><span class="cat">Data quality</span>'
                "<h4>Gaps to keep in mind</h4><p>Construction year is unknown for 35% "
                "of pumps, and for every pump in Dodoma, Kagera, Mbeya and Tabora. "
                "Some coordinates are placeholders.</p></div>"
            ),
        ],
        4,
    )

    # --- 5. Modelling approach
    st.markdown("### 🤖 Modelling approach")
    card_grid(
        [
            f'<div class="step"><span class="cat">Step {i}</span>'
            f"<h4>{title}</h4><p>{text}</p></div>"
            for i, (title, text) in enumerate(
                [
                    (
                        "Keep a fair test aside",
                        (
                            f"{identity.holdout_records:,} pumps (20%) are held out and "
                            "scored only once, at the very end."
                        ),
                    ),
                    (
                        "Train and test in 5 folds",
                        (
                            f"{identity.development_records:,} development pumps in 5 "
                            "folds; identical records stay in the same fold. Cleaning "
                            "and encoding are learned on each fold's training part only."
                        ),
                    ),
                    (
                        "Compare 5 models",
                        (
                            "Majority baseline, Logistic Regression and Random Forest, "
                            "each with and without balanced class weights. Main score: "
                            "macro F1, plus repair recall and precision."
                        ),
                    ),
                    (
                        "Test which columns help",
                        (
                            "Add column groups step by step (age, missing-value flags, "
                            "location), check water quantity, and compare one column "
                            "with all columns (H6)."
                        ),
                    ),
                    (
                        "Choose and score once",
                        (
                            f"{identity.model_label} on 22 columns chosen; then the "
                            "holdout is scored once."
                        ),
                    ),
                    (
                        "Check and explain",
                        (
                            "Validate in regions the model has never seen, and measure "
                            "which column groups it relies on (permutation importance)."
                        ),
                    ),
                ],
                start=1,
            )
        ],
        3,
    )

    # --- 6. Results in short
    st.markdown("### Three key messages")
    m1, m2, m3 = st.columns(3)
    for column, number, title, text, colour in [
        (
            m1,
            f"{scores['macro_f1']:.2f}",
            "The model works overall",
            (
                f"Macro F1 on {identity.holdout_records:,} unseen pumps, against "
                f"{baseline['macro_f1_mean']:.3f} for always guessing 'functional'."
            ),
            BLUE,
        ),
        (
            m2,
            f"{scores['repair_recall']:.0%}",
            "Half of the repairs are found",
            (
                f"It finds {scores['repair_recall']:.0%} of pumps that need repair; "
                f"{scores['repair_precision']:.0%} of its repair calls are right."
            ),
            "#d99a00",
        ),
        (
            m3,
            f"{unseen['repair_recall_mean']:.0%}",
            "New regions: almost none",
            (
                "Share of repairs found in a region the model has never seen "
                f"(vs {seen['repair_recall_mean']:.0%} in known regions)."
            ),
            "#b42318",
        ),
    ]:
        column.markdown(
            f'<div class="message" style="border-top:6px solid {colour}">'
            f'<div class="message-number" style="color:{colour}">{number}</div>'
            f'<div class="message-title">{title}</div><p>{text}</p></div>',
            unsafe_allow_html=True,
        )

    st.write("")
    left, right = st.columns([3, 2])
    with left:
        st.markdown("### What the model relies on most")
        top = (
            results.importance_view(data["importance"])
            .sort_values("Repair recall drop", ascending=False)
            .head(4)
        )
        for _, row in top.iterrows():
            st.markdown(
                f'<div class="rank"><b>{row["Column group"]}</b>'
                f"<span>repairs found drop {row['Repair recall drop']:.2f} · "
                f"macro F1 drop {row['Macro F1 drop']:.2f}</span></div>",
                unsafe_allow_html=True,
            )
        caption(
            "Ordered by the drop in repairs found (repair recall) when the group "
            "is shuffled · grouped permutation importance · association, not cause"
        )
    with right:
        st.markdown("### How to use it")
        box(
            "✅ <b>Use it to decide which pumps to check first</b>, in regions the "
            "model already knows.",
            "green",
        )
        box(f"⚠️ {QUANTITY_CAVEAT}", "yellow")
        box(
            "❌ <b>Do not use it</b> for new regions, automatic repair orders, or "
            "forecasting failures.",
            "red",
        )

    st.markdown("### How we got here")
    steps = [
        (
            "Sprint 1",
            "Explore the data",
            (
                f"{overview_summary['records']:,} pumps, 40 columns. Data quality, "
                "missing values, maps and six hypotheses (H1–H6)."
            ),
        ),
        (
            "Sprint 2",
            "Build and choose a model",
            (
                "Five models on the same 5 folds. Balanced Random Forest chosen; "
                "holdout scored once. Checks in unseen regions."
            ),
        ),
        (
            "Sprint 3",
            "Explain the results",
            (
                "What the model relies on, where it struggles, evidence for H1–H6, "
                "and what it means for maintenance."
            ),
        ),
    ]
    card_grid(
        [
            f'<div class="step"><span class="cat">{sprint}</span>'
            f"<h4>{title}</h4><p>{text}</p></div>"
            for sprint, title, text in steps
        ],
        3,
    )
    caption(
        "Tabs: The data · Model results (incl. regions) · What the model relies "
        "on · Summary & recommendations · Glossary (every technical term)"
    )


# ---------------------------------------------------------------------------
# Tab 0b: the data
# ---------------------------------------------------------------------------

with tab_data:
    explainer(
        "What is this tab showing?",
        "The **recorded** data before any model: how many pumps there are, where "
        "they are, and how their condition differs between groups. These are "
        f"descriptive counts of all {overview_summary['records']:,} labelled pumps "
        "(development and holdout together). They show associations, not causes.",
    )
    counts = overview_summary["conditions"]
    total = overview_summary["records"]
    first, second = st.columns([1, 3])
    kpi(first, f"{total:,}", "Labelled waterpoints", f"{len(map_regions)} regions")
    with second:
        target = pd.DataFrame(
            {"condition": list(counts), "pumps": list(counts.values())}
        )
        target["label"] = [f"{n:,} ({n / total:.1%})" for n in target["pumps"]]
        figure = px.bar(
            target,
            x="pumps",
            y="condition",
            orientation="h",
            text="label",
            color="condition",
            color_discrete_map=CONDITION_COLORS,
            labels={"pumps": "Number of waterpoints", "condition": ""},
            category_orders={"condition": list(counts)},
        )
        figure.update_traces(textposition="outside", cliponaxis=False)
        figure.update_layout(
            height=210,
            margin={"l": 0, "r": 80, "t": 10, "b": 0},
            showlegend=False,
        )
        plot(figure, width="stretch")

    left, right = st.columns([3, 2])
    with left:
        st.markdown("#### Where the pumps are")
        choice = st.radio(
            "Colour regions by",
            ["Share not working", "Share that need repair", "Number of pumps"],
            horizontal=True,
        )
        places = map_regions.copy()
        places["Share not working"] = places["non functional"] / places["pumps"]
        places["Share that need repair"] = (
            places["functional needs repair"] / places["pumps"]
        )
        places["Number of pumps"] = places["pumps"]
        plot(
            tanzania_map(
                places,
                colour=choice,
                size="pumps",
                hover={
                    "pumps": ":,",
                    "Share not working": ":.0%",
                    "Share that need repair": ":.0%",
                    "latitude": False,
                    "longitude": False,
                    choice: False if choice == "Number of pumps" else ":.0%",
                },
                scale="Oranges" if choice != "Number of pumps" else "Blues",
                label=choice,
            ),
            width="stretch",
        )
        caption(
            "One bubble per region (centre = median of usable coordinates); size = "
            "number of pumps."
        )
    with right:
        st.markdown("#### Pump condition by group")
        variable = st.selectbox("Group by", groups["variable"].unique().tolist())
        part = groups[groups["variable"].eq(variable)].copy()
        part["not_working"] = part["non functional"] / part["pumps"]
        if variable == "Pump age":
            order = [label for _, _, label in AGE_BANDS] + ["unknown"]
        else:
            order = part.sort_values("pumps", ascending=False)["value"].tolist()
        shares = part.melt(
            id_vars=["value", "pumps"],
            value_vars=["functional", "functional needs repair", "non functional"],
            var_name="condition",
            value_name="count",
        )
        shares["share"] = shares["count"] / shares["pumps"]
        figure = px.bar(
            shares,
            x="share",
            y="value",
            color="condition",
            orientation="h",
            barmode="group",
            hover_data={"count": ":,", "pumps": ":,", "share": ":.0%"},
            color_discrete_map=CONDITION_COLORS,
            labels={"share": "Share of pumps", "value": "", "condition": ""},
            category_orders={"value": order},
            range_x=[0, 1],
        )
        figure.update_layout(
            height=460,
            margin=MARGIN,
            legend={"orientation": "h", "y": -0.15},
            xaxis_tickformat=".0%",
        )
        plot(figure, width="stretch")
        hypothesis = {
            "Water quantity": "H3",
            "Extraction type": "H4",
            "Pump age": "H1",
            "Management group": "H5",
        }
        known = part[~part["value"].isin(["unknown", "other"]) & part["pumps"].ge(500)]
        worst = known.loc[known["not_working"].idxmax()]
        best_group = known.loc[known["not_working"].idxmin()]
        box(
            f"<b>Key point ({hypothesis.get(variable, '')}):</b> "
            f"{worst['not_working']:.0%} of '{worst['value']}' pumps are not working, "
            f"against {best_group['not_working']:.0%} of '{best_group['value']}' "
            "(groups with at least 500 pumps, without 'unknown' and 'other'). An "
            "association, not a cause.",
            "blue",
        )


# ---------------------------------------------------------------------------
# Tab 1: model results
# ---------------------------------------------------------------------------

with tab_results:
    explainer(
        "What is this tab showing?",
        "**1. Compare setups:** pick another model or column set and see how it "
        "scores against the final model (5 development folds).\n\n"
        "**2. The final model:** its scores on the **holdout**, pumps kept aside "
        "and scored once, after the model was chosen.\n\n"
        "**3. Which columns make the model better:** the same model trained with "
        "different columns.\n\n"
        "**4. Regions:** where the model works and where it struggles, including "
        "regions it has never seen.\n\n"
        "**5. Technical specifications** (at the bottom). See the Glossary tab "
        "for any term.",
    )

    st.markdown("### 🧩 Compare setups")
    caption(
        "Mean over 5 development folds · the holdout is not used · ▲/▼ = "
        "difference to the reference"
    )
    models_view = results.model_comparison_view(tables["model_comparison"])
    model_rows = models_view.set_index("Model")
    column_sets = data["column_sets"].set_index("label")
    pick_left, pick_right = st.columns(2)
    model_choice = pick_left.selectbox(
        "Pick a model (all use the 13 base columns)",
        model_rows.index.tolist(),
        index=model_rows.index.tolist().index(identity.model_label),
    )
    column_set = pick_right.selectbox(
        f"Pick a column set ({identity.model_label})",
        column_sets.index.tolist(),
        index=0,
    )

    st.markdown(f"#### Model: {model_choice}")
    caption(
        f"13 base columns · compared with {identity.model_label} on the same columns"
    )
    compare_cards(
        model_rows.loc[model_choice],
        model_rows.loc[identity.model_label],
        [
            ("Macro F1", "Macro F1", "{:.3f}", "higher"),
            ("Accuracy", "Accuracy", "{:.0%}", "higher"),
            ("Repair recall", "Repairs found (recall)", "{:.0%}", "higher"),
            ("Repair precision", "Repair calls right", "{:.0%}", "higher"),
            ("False repair alarms per fold", "False alarms / fold", "{:,.0f}", "lower"),
        ],
        "selected model",
    )

    chosen_set, final_set = column_sets.loc[column_set], column_sets.iloc[0]
    st.markdown(f"#### Column set: {column_set}")
    caption(
        f"{chosen_set['n_columns']} columns: {chosen_set['contents']} · compared "
        "with all 22 columns (the final model)"
    )
    compare_cards(
        chosen_set,
        final_set,
        [
            ("macro_f1_mean", "Macro F1", "{:.3f}", "higher"),
            ("repair_recall_mean", "Repairs found (recall)", "{:.0%}", "higher"),
            ("repair_precision_mean", "Repair calls right", "{:.0%}", "higher"),
            ("missed_repairs_mean", "Missed repairs / fold", "{:,.0f}", "lower"),
            ("false_repair_alarms_mean", "False alarms / fold", "{:,.0f}", "lower"),
        ],
        "final model",
    )
    with st.expander("All column sets side by side"):
        st.dataframe(
            data["column_sets"][
                [
                    "label",
                    "n_columns",
                    "macro_f1_mean",
                    "repair_recall_mean",
                    "repair_precision_mean",
                    "missed_repairs_mean",
                    "false_repair_alarms_mean",
                ]
            ]
            .rename(
                columns={
                    "label": "Column set",
                    "n_columns": "Columns",
                    "macro_f1_mean": "Macro F1",
                    "repair_recall_mean": "Repair recall",
                    "repair_precision_mean": "Repair precision",
                    "missed_repairs_mean": "Missed repairs / fold",
                    "false_repair_alarms_mean": "False alarms / fold",
                }
            )
            .style.format(
                {
                    "Macro F1": "{:.3f}",
                    "Repair recall": "{:.3f}",
                    "Repair precision": "{:.3f}",
                    "Missed repairs / fold": "{:,.0f}",
                    "False alarms / fold": "{:,.0f}",
                }
            ),
            hide_index=True,
            width="stretch",
        )
    box(
        "Not every model was tested with every column set: all 5 models use the "
        "13 base columns, and the column sets were tested with the final model "
        "type only.",
        "yellow",
    )

    st.divider()
    st.markdown(f"### The final model: {identity.model_label}, all 22 columns")
    caption(f"Holdout: {identity.holdout_records:,} pumps kept aside, scored once")
    k1, k2, k3, k4 = st.columns(4)
    kpi(
        k1,
        f"{scores['macro_f1']:.3f}",
        "Macro F1",
        f"main score · baseline {baseline['macro_f1_mean']:.3f}",
    )
    kpi(k2, f"{scores['accuracy']:.0%}", "Accuracy", "all pumps, holdout")
    kpi(
        k3,
        f"{scores['repair_recall']:.0%}",
        "Repairs found (recall)",
        f"of {scores['repair_support']} real repairs",
    )
    kpi(
        k4,
        f"{scores['missed_repairs']}",
        "Missed repairs",
        f"+ {scores['false_repair_alarms']} false repair alarms",
    )
    st.write("")

    left, right = st.columns([2, 3])
    with left:
        st.markdown("#### Share of real repairs found")
        caption("Holdout pumps that really need repair, found by the model")
        plot(
            gauge(scores["repair_recall"], "repair recall (holdout)", TEAL),
            width="stretch",
        )
        box(
            f"About <b>half</b> of the pumps that need repair are found. When the "
            f"model says 'needs repair', it is right <b>{scores['repair_precision']:.0%}"
            "</b> of the time.",
            "blue",
        )
    with right:
        st.markdown("#### Scores for each pump condition")
        caption(f"{identity.caption()} · mean ± std over folds")
        conditions = results.per_condition_view(
            tables["per_condition"], identity.model, identity.features
        )
        conditions["metric"] = conditions["metric"].map(
            {"precision": "Precision", "recall": "Recall", "f1": "F1"}
        )
        figure = px.bar(
            conditions,
            x="metric",
            y="mean",
            error_y="std",
            color="condition",
            barmode="group",
            color_discrete_map=CONDITION_COLORS,
            labels={"metric": "", "mean": "Score", "condition": ""},
            range_y=[0, 1],
        )
        figure.update_layout(height=360, margin=MARGIN, legend={"orientation": "h"})
        plot(figure, width="stretch")

    st.divider()
    left, right = st.columns(2)
    with left:
        st.markdown("#### Which model works best?")
        caption(f"Macro F1 over {identity.folds} development folds, 13 base columns")
        view = results.model_comparison_view(tables["model_comparison"])
        figure = px.bar(
            view.sort_values("Macro F1"),
            x="Macro F1",
            y="Model",
            error_x="Macro F1 std",
            orientation="h",
            text="Macro F1",
            color_discrete_sequence=[BLUE],
            range_x=[0, 0.8],
        )
        figure.update_traces(texttemplate="%{text:.3f}", textposition="inside")
        figure.update_layout(height=320, margin=MARGIN, yaxis_title=None)
        plot(figure, width="stretch")
    with right:
        st.markdown("#### Where the model is right and wrong")
        caption(f"Confusion matrix · {identity.holdout_records:,} holdout pumps")
        labels = ["functional", "needs repair", "non functional"]
        figure = px.imshow(
            scores["confusion_matrix"],
            x=labels,
            y=labels,
            text_auto=True,
            color_continuous_scale="Blues",
            labels={"x": "Predicted", "y": "Real", "color": "Pumps"},
        )
        figure.update_layout(height=320, margin=MARGIN, coloraxis_showscale=False)
        plot(figure, width="stretch")
        matrix = scores["confusion_matrix"]
        correct = sum(matrix[i][i] for i in range(3))
        box(
            "<b>How to read it:</b> rows = real condition, columns = what the model "
            f"predicted. The diagonal is correct ({correct:,} pumps). Of "
            f"{sum(matrix[1]):,} pumps that really need repair, {matrix[1][1]:,} "
            f"were found, {matrix[1][0]:,} were called functional and "
            f"{matrix[1][2]:,} non functional.",
            "blue",
        )
    with st.expander("Full model comparison table"):
        st.dataframe(view.round(3), hide_index=True, width="stretch")


# ---------------------------------------------------------------------------
# Model results, part 3: which columns make the model better?
# ---------------------------------------------------------------------------

with tab_results:
    st.divider()
    st.markdown("### Which columns make the model better?")
    explainer(
        "How was this tested?",
        "The **same model** (balanced Random Forest) was trained again with "
        "different column sets, on the **same 5 development folds**. Only the "
        "columns change, so any difference in score comes from the columns. "
        "The holdout is not used.",
    )
    ladder = results.ladder_view(tables["feature_groups"])
    left, right = st.columns([3, 2])
    with left:
        st.markdown("#### Adding columns step by step")
        caption(
            f"{identity.model_label} · macro F1 mean ± std over "
            f"{identity.folds} development folds"
        )
        figure = px.line(
            ladder,
            x="Step",
            y="Macro F1",
            error_y="Macro F1 std",
            markers=True,
            text="Macro F1",
            color_discrete_sequence=[BLUE],
            range_y=[0.58, 0.72],
        )
        figure.update_traces(
            texttemplate="%{text:.3f}",
            textposition="middle right",
            marker={"size": 12},
            line={"width": 2},
        )
        figure.update_xaxes(range=[-0.3, 3.5])
        gains = ladder.dropna(subset=["Gain"])
        for _, row in gains.iterrows():
            figure.add_annotation(
                x=row["Step"],
                y=row["Macro F1"] + row["Macro F1 std"] + 0.006,
                text=f"+{row['Gain']:.3f}",
                showarrow=False,
                font={"color": TEAL, "size": 13},
            )
        figure.update_layout(height=380, margin=MARGIN, xaxis_title=None)
        plot(figure, width="stretch")
    with right:
        st.markdown("#### What changed")
        first, last = ladder.iloc[0], ladder.iloc[-1]
        box(
            f"📍 <b>Location adds the most</b>: +{ladder['Gain'].max():.3f} macro F1, "
            "more than age and missing-value flags together.",
            "blue",
        )
        box(
            f"🔔 <b>False repair alarms almost halve</b>: "
            f"{first['False repair alarms per fold']:,.0f} → "
            f"{last['False repair alarms per fold']:,.0f} per fold. Repair "
            f"precision rises {first['Repair precision']:.0%} → "
            f"{last['Repair precision']:.0%}.",
            "green",
        )
        box(
            "⚖️ <b>Trade-off:</b> adding location makes repair recall fall "
            f"slightly ({ladder['Repair recall'].iloc[-2]:.2f} → "
            f"{last['Repair recall']:.2f}): the model finds a few fewer repairs, "
            "but its repair calls are much more often right.",
            "yellow",
        )
    with st.expander("Ladder table"):
        st.dataframe(
            ladder.style.format(
                {
                    "Macro F1": "{:.3f}",
                    "Macro F1 std": "{:.3f}",
                    "Repair recall": "{:.3f}",
                    "Repair precision": "{:.3f}",
                    "False repair alarms per fold": "{:,.0f}",
                    "Gain": "{:+.3f}",
                },
                na_rep="–",
            ),
            hide_index=True,
            width="stretch",
        )

# ---------------------------------------------------------------------------
# Model results, part 4: regions
# ---------------------------------------------------------------------------

with tab_results:
    st.divider()
    st.markdown("### 🗺️ Regions: where does the model work?")
    explainer(
        "What is this part showing?",
        "How repair detection changes by **region**. *Seen* = the region was in "
        "training (main folds). *Unseen* = the whole region was hidden during "
        "training (region folds), like using the model in a new area. Regions with "
        f"{SMALL} are grey: their scores are too uncertain to compare.",
    )
    st.markdown(f"### 🎯 Spotlight: {region}")
    row = transfer.loc[region]
    g1, g2, g3 = st.columns(3)
    with g1:
        plot(
            gauge(row["repair_recall_main"], "region seen in training", BLUE),
            width="stretch",
        )
    with g2:
        plot(
            gauge(row["repair_recall_unseen"], "region unseen", ORANGE),
            width="stretch",
        )
    with g3:
        st.write("")
        kpi(
            st,
            f"{int(row['repair_records'])}",
            "Pumps that need repair",
            f"of {int(row['records']):,} pumps",
        )
        st.write("")
        kpi(
            st,
            f"{int(row['missed_repairs_main'])} → {int(row['missed_repairs_unseen'])}",
            "Missed repairs",
            "seen → unseen",
        )
    if row["too_small"]:
        box(f"⚠️ <b>{region}</b> has {SMALL}. Do not compare its score.", "yellow")

    st.divider()
    left, right = st.columns([3, 2])
    with left:
        st.markdown("#### How your region compares")
        caption("Repair recall in seen regions (main folds) · selected region in dark")
        chart = regions.sort_values("Repair recall").copy()
        chart["Group"] = [
            "Selected" if r == region else ("Reliable" if ok else "Too small")
            for r, ok in zip(chart["Region"], chart["Reliable"])
        ]
        figure = px.bar(
            chart,
            x="Repair recall",
            y="Region",
            color="Group",
            orientation="h",
            hover_data={"Records": ":,", "Real repairs": True, "Missed repairs": True},
            labels={"Records": "Pumps"},
            color_discrete_map={"Selected": NAVY, "Reliable": BLUE, "Too small": GREY},
            category_orders={"Region": chart["Region"].tolist()[::-1]},
            range_x=[0, 1],
        )
        figure.update_layout(
            height=600, margin=MARGIN, yaxis_title=None, legend_title=None
        )
        plot(figure, width="stretch")
    with right:
        st.markdown("#### Seen vs unseen regions")
        caption("Mean over 5 folds · development pumps only")
        st.table(results.split_comparison_view(tables["region_comparison"]))
        box(
            "🚨 <b>In a region the model has never seen, it finds almost no repairs</b> "
            f"(recall {seen['repair_recall_mean']:.2f} → "
            f"{unseen['repair_recall_mean']:.2f}). Use it only where it was trained.",
            "red",
        )
        st.markdown("#### Known vs unknown pump age")
        st.dataframe(
            results.group_view(tables["age_groups"], "age")[
                ["Age", "Records", "Real repairs", "Repair recall"]
            ]
            .rename(columns={"Age": "Pump age", "Records": "Pumps"})
            .round(3),
            hide_index=True,
            width="stretch",
        )
        _, main_regions, share = results.unknown_age_concentration(
            tables["region_age_groups"]
        )
        box(
            f"⚠️ <b>Age and region are mixed.</b> {share:.0%} of unknown ages are in "
            f"{len(main_regions)} regions ({', '.join(main_regions)}), so we cannot "
            "separate an age effect from a region effect.",
            "yellow",
        )

    st.markdown("#### Where most repairs are missed")
    caption("Seen regions with enough data · missed repairs over 5 folds")
    missed = regions[regions["Reliable"]].nlargest(8, "Missed repairs")
    figure = px.bar(
        missed.sort_values("Missed repairs"),
        x="Missed repairs",
        y="Region",
        orientation="h",
        text="Missed repairs",
        hover_data=["Real repairs", "Repair recall"],
        color_discrete_sequence=[ORANGE],
    )
    figure.update_layout(height=360, margin=MARGIN, yaxis_title=None)
    plot(figure, width="stretch")
    box(
        "Regions with many pumps that need repair also have the most missed "
        "repairs. These are where the model's misses matter most in numbers.",
        "blue",
    )

    st.markdown("#### Map: repairs found in each region")
    view_choice = st.radio(
        "Show",
        ["Region seen in training", "Region unseen"],
        horizontal=True,
        key="map_view",
    )
    column = (
        "repair_recall_main"
        if view_choice == "Region seen in training"
        else "repair_recall_unseen"
    )
    recall_map = tables["region_transfer"].merge(
        map_regions[["region", "latitude", "longitude"]], on="region"
    )
    recall_map["Repair recall"] = recall_map[column]
    plot(
        tanzania_map(
            recall_map,
            colour="Repair recall",
            size="repair_records",
            hover={
                "repair_records": True,
                "Repair recall": ":.0%",
                "latitude": False,
                "longitude": False,
            },
            scale="Blues",
            label="Repair recall",
            range_color=[0, 0.7],
        ),
        width="stretch",
    )
    caption(
        "Bubble size = pumps that really need repair · colour = share of them "
        "found · same colour scale for both views, so they can be compared"
    )

    st.markdown("#### Every region, seen vs unseen")
    long = results.region_transfer_long(tables["region_transfer"])
    figure = px.scatter(
        long,
        x="repair_recall",
        y="region",
        color="validation",
        symbol="validation",
        hover_data=["real_repairs", "missed_repairs"],
        color_discrete_map={"Region seen in training": BLUE, "Region unseen": ORANGE},
        labels={"repair_recall": "Repair recall", "region": "", "validation": ""},
        range_x=[-0.02, 1],
    )
    figure.update_traces(marker={"size": 11})
    figure.update_layout(height=620, margin=MARGIN, legend={"orientation": "h"})
    plot(figure, width="stretch")
    all_regions = tables["region_transfer"]
    near_zero = all_regions[all_regions["repair_recall_unseen"] <= 0.02]
    keep = all_regions[all_regions["repair_recall_unseen"] > 0.02].sort_values(
        "repair_recall_unseen", ascending=False
    )
    kept = ", ".join(
        f"{r} ({v:.0%})" for r, v in zip(keep["region"], keep["repair_recall_unseen"])
    )
    box(
        "<b>Key finding:</b> each row is one region; the gap between the blue dot "
        "and the orange square is what the model loses when that region is new. "
        f"In <b>{len(near_zero)} of {len(all_regions)}</b> regions, repair recall "
        f"drops to 0–2% once the region is unseen. Only {kept} keep some.",
        "blue",
    )


with tab_results:
    left, right = st.columns(2)
    with left:
        st.markdown("#### One column alone vs all together (H6)")
        caption("Same model and folds · macro F1 mean over 5 folds")
        single = results.read_single_columns()
        figure = px.bar(
            single,
            x="Macro F1",
            y="Columns",
            orientation="h",
            error_x="Macro F1 std",
            text="Macro F1",
            hover_data={"Repair recall": ":.3f"},
            color_discrete_sequence=[BLUE],
            range_x=[0, 0.8],
        )
        figure.update_traces(
            texttemplate="%{text:.3f}",
            textposition="inside",
            insidetextanchor="start",
        )
        figure.update_layout(height=260, margin=MARGIN, yaxis_title=None)
        plot(figure, width="stretch")
        box(
            "No single column comes close: the model needs the columns "
            "<b>together</b>. (Waterpoint type alone says 'needs repair' very "
            f"often, so it finds {single['Repair recall'].iloc[0]:.0%} of repairs "
            "but gets most other pumps wrong.)",
            "blue",
        )
    with right:
        st.markdown("#### With and without water quantity (H3)")
        caption("Balanced Random Forest · macro F1 mean over 5 folds")
        quantity = tables["quantity"]
        quantity = quantity[quantity["model"].eq(identity.model)].set_index("features")
        with_q = quantity.loc["full"]
        without_q = quantity.loc["full_no_quantity"]
        q1, q2 = st.columns(2)
        kpi(q1, f"{with_q['macro_f1_mean']:.3f}", "With quantity", "all 22 columns")
        kpi(
            q2,
            f"{without_q['macro_f1_mean']:.3f}",
            "Without quantity",
            f"{without_q['macro_f1_mean'] - with_q['macro_f1_mean']:+.3f}",
        )
        st.write("")
        box(
            "⚠️ Quantity helps, but it is recorded <b>at the same visit</b> as the "
            "pump condition. A dry pump may be recorded as dry <i>because</i> it "
            "broke, so part of this gain may not be available before a visit.",
            "yellow",
        )


# Model results, last item: technical specifications (collapsed)
with tab_results:
    st.divider()
    settings = data["settings"]
    model_settings = settings["settings"]["model_settings"]
    with st.expander("📄 Technical specifications"):
        box(
            f"<b>Model:</b> {identity.model_label}, "
            f"{model_settings['n_estimators']} trees, "
            f"seed {model_settings['random_state']}<br>"
            f"<b>Columns:</b> {identity.feature_count} "
            f"(column set '{identity.features}')<br>"
            f"<b>Development:</b> {identity.development_records:,} pumps, "
            f"{identity.folds} folds<br>"
            f"<b>Holdout:</b> {identity.holdout_records:,} pumps, scored once<br>"
            f"<b>Saved model:</b> refitted on all {settings['fit_rows']:,} labelled "
            "pumps after the holdout score<br>"
            f"<b>Run ID:</b> <code>{identity.run_id}</code><br>"
            f"<b>scikit-learn:</b> {settings['versions']['scikit_learn']}<br><br>"
            f"<b>Holdout scores:</b> macro F1 {scores['macro_f1']:.3f} · accuracy "
            f"{scores['accuracy']:.1%} · repair recall {scores['repair_recall']:.1%} · "
            f"repair precision {scores['repair_precision']:.1%}<br>"
            f"<b>Development:</b> macro F1 {seen['macro_f1_mean']:.3f} ± "
            f"{seen['macro_f1_std']:.3f}",
            "blue",
        )


with tab_why:
    description = data["description"]
    per_fold = description["records_evaluated_per_fold"]
    explainer(
        "What is grouped permutation importance and why does it matter?",
        "It shows **which information the model relies on**.\n\n"
        "- For each of the 5 folds, the model is trained **without** that fold.\n"
        "- On that fold, all columns of **one group** (for example all location "
        "columns) are **shuffled together**, so they become random.\n"
        "- The **drop in score** shows how much the model needed that group.\n"
        "- Groups are shuffled together because related columns (region and "
        "coordinates) share information.\n\n"
        "It explains the **model**, not the real world: a big drop is not a cause "
        "of pump failure.",
    )
    left, right = st.columns([3, 2])
    with left:
        st.markdown("#### What the model relies on")
        caption(
            f"{description['folds']} development folds · {sum(per_fold):,} test pumps · "
            f"{description['repeats_per_group_and_fold']} shuffles per group and fold"
        )
        imp = results.importance_view(data["importance"])
        long = imp.melt(
            id_vars="Column group",
            value_vars=["Macro F1 drop", "Repair recall drop"],
            var_name="Score",
            value_name="Drop",
        )
        long["std"] = imp.melt(
            id_vars="Column group",
            value_vars=["Macro F1 drop std", "Repair recall drop std"],
        )["value"].to_numpy()
        figure = px.bar(
            long,
            x="Drop",
            y="Column group",
            color="Score",
            error_x="std",
            barmode="group",
            orientation="h",
            category_orders={"Column group": imp["Column group"].tolist()},
            color_discrete_map={"Macro F1 drop": BLUE, "Repair recall drop": ORANGE},
        )
        figure.update_layout(
            height=470,
            margin=MARGIN,
            yaxis_title=None,
            legend={"orientation": "h", "title": None},
        )
        plot(figure, width="stretch")
    with right:
        st.markdown("#### How to read this")
        box("🔵 <b>Blue bars:</b> drop in the overall score (macro F1).", "blue")
        box(
            "🟠 <b>Orange bars:</b> drop in repairs found (repair recall). Location "
            "matters most here.",
            "yellow",
        )
        box(
            "📏 <b>Longer bar</b> = the model relies more on that group. Near 0 = "
            "the model hardly uses it.",
            "green",
        )

    st.divider()
    st.markdown("### Hypotheses H1–H6: what the evidence says")
    caption(
        "Wording from the Sprint 1 research framework · supported = association, "
        "not cause"
    )
    big_cards = []
    for _, row in results.hypotheses_view().iterrows():
        background, text = STATUS_COLORS[row["Status"]]
        big_cards.append(
            f'<div class="term"><span class="pill" style="background:{background};'
            f'color:{text}">{row["ID"]} · {row["Status"]}</span>'
            f"<h4 style='margin-top:0.5rem'>{row['Hypothesis']}</h4>"
            f"<p><b>Evidence:</b> {row['Evidence']}</p>"
            f"<p><b>Still open:</b> {row['Still open']}</p></div>"
        )
    card_grid(big_cards, 2)


# ---------------------------------------------------------------------------
# Tab 4: summary, limitations and recommendations
# ---------------------------------------------------------------------------

with tab_summary:
    explainer(
        "What is this tab showing?",
        "**Summary:** the main results in short. **Limitations:** what the results "
        "cannot show. **Recommendations:** what they could mean for planning pump "
        "visits. Recommendations are suggestions for discussion, based on "
        "associations in the recorded data, not tested interventions.",
    )
    _, main_regions, share = results.unknown_age_concentration(
        tables["region_age_groups"]
    )
    importance_top = results.importance_view(data["importance"]).iloc[0]

    # --- Summary
    st.markdown("### 📌 Summary")
    card_grid(
        [
            f'<div class="message" style="border-top:6px solid {colour}">'
            f'<div class="message-number" style="color:{colour}">{number}</div>'
            f'<div class="message-title">{title}</div><p>{text}</p></div>'
            for number, title, text, colour in [
                (
                    f"{scores['macro_f1']:.2f}",
                    "The model works overall",
                    (
                        f"Macro F1 on {identity.holdout_records:,} holdout pumps, "
                        f"against {baseline['macro_f1_mean']:.3f} for the baseline."
                    ),
                    BLUE,
                ),
                (
                    f"{scores['repair_recall']:.0%}",
                    "Half of the repairs are found",
                    (
                        f"{scores['missed_repairs']} of {scores['repair_support']} "
                        f"missed; {scores['repair_precision']:.0%} of repair calls right."
                    ),
                    "#d99a00",
                ),
                (
                    f"{unseen['repair_recall_mean']:.0%}",
                    "New regions: almost none",
                    (
                        "Repair recall in regions the model has never seen, against "
                        f"{seen['repair_recall_mean']:.0%} in known regions."
                    ),
                    "#b42318",
                ),
                (
                    "#1",
                    importance_top["Column group"],
                    (
                        "The column group the model relies on most "
                        f"(macro F1 drop {importance_top['Macro F1 drop']:.2f})."
                    ),
                    TEAL,
                ),
            ]
        ],
        4,
    )
    st.markdown("#### Hypotheses: what we found")
    status_cards = []
    for _, row in results.hypotheses_view().iterrows():
        background, text = STATUS_COLORS[row["Status"]]
        status_cards.append(
            f'<div class="hyp"><span class="pill" style="background:{background};'
            f'color:{text}">{row["ID"]} · {row["Status"]}</span><br>'
            f"{row['Hypothesis']}</div>"
        )
    card_grid(status_cards, 3)
    caption("Evidence for each one: tab 'What the model relies on'")

    # --- Limitations
    st.markdown("### ⚠️ Limitations")
    box(
        "<ul style='margin:0'>"
        "<li>Labels are <b>one recorded visit</b> per pump (2002–2013), not its "
        "history; results may not describe pumps today.</li>"
        "<li>About <b>half of the repairs are missed</b>, and most repair calls "
        "are wrong.</li>"
        "<li>The model <b>does not transfer to new regions</b>.</li>"
        f"<li><b>Age is unknown for whole regions</b> ({share:.0%} of unknown ages "
        f"in {len(main_regions)} regions), so age and region cannot be separated."
        "</li>"
        "<li><b>Water quantity is recorded at the same visit</b> as the condition, "
        "so it may not be known in advance (possible leakage, not proven).</li>"
        "<li>The folds keep identical records apart, but not nearby pumps: part of "
        "the location gain may come from neighbours looking alike.</li>"
        "<li>Default settings, <b>no tuning</b>; Gradient Boosting was planned but "
        "not tested. Importance is for one model type only.</li>"
        "<li>All results are <b>associations</b>, not causes and not forecasts of "
        "failures.</li></ul>",
        "yellow",
    )
    box(
        "❌ <b>Not intended for:</b> new regions, automatic repair orders, or "
        "forecasting when a pump will fail.",
        "red",
    )

    # --- Recommendations
    st.markdown("### ✅ Recommendations")
    low = regions[regions["Reliable"]].nsmallest(3, "Repair recall")["Region"]
    st.table(
        pd.DataFrame(
            [
                {
                    "Recommendation": "🔎 Use it to rank, not to decide",
                    "Why": "Many repair predictions are wrong",
                    "Evidence": f"precision {scores['repair_precision']:.0%}",
                },
                {
                    "Recommendation": "🗓️ Keep regular visits",
                    "Why": "About half of real repairs are missed",
                    "Evidence": f"{scores['missed_repairs']} of "
                    f"{scores['repair_support']} missed",
                },
                {
                    "Recommendation": "📍 Only use it in known regions",
                    "Why": "New regions: almost no repairs found",
                    "Evidence": f"recall {unseen['repair_recall_mean']:.2f} unseen",
                },
                {
                    "Recommendation": "⚠️ Watch low-recall regions",
                    "Why": "A good overall score can hide weak repair detection",
                    "Evidence": ", ".join(low),
                },
                {
                    "Recommendation": "📝 Record age and water before failures",
                    "Why": "Age is missing by region; quantity is recorded at the visit",
                    "Evidence": f"{share:.0%} of unknown ages in "
                    f"{len(main_regions)} regions",
                },
            ]
        ).set_index("Recommendation")
    )
    box(
        "✅ <b>Good use:</b> choose which pumps to <b>check first</b> in regions the "
        "model already knows.",
        "green",
    )
    box(f"⚠️ {QUANTITY_CAVEAT}", "yellow")
    box(
        "🔁 <b>Alternative:</b> if false repair alarms are judged more costly than "
        "missed repairs, plain Random Forest on the same columns has almost the "
        "same macro F1 (0.678) with fewer false alarms.",
        "blue",
    )


# ---------------------------------------------------------------------------
# Tab 6: glossary
# ---------------------------------------------------------------------------

with tab_terms:
    st.markdown("### 📚 Plain-English glossary")
    caption("Every example uses our own verified results")
    search, chooser = st.columns([2, 3])
    query = search.text_input("Search", placeholder="e.g. recall, holdout, F1")
    chosen = chooser.pills(
        "Category", CATEGORIES, selection_mode="multi", default=CATEGORIES
    )
    terms = [
        t
        for t in data["glossary"]
        if t["category"] in (chosen or CATEGORIES)
        and query.lower() in (t["term"] + t["meaning"]).lower()
    ]
    if not terms:
        st.info("No term found. Try another word.")
    card_grid(
        [
            f'<div class="term"><span class="cat">{term["category"]}</span>'
            f"<h4>{term['term']}</h4><p>{term['meaning']}</p>"
            f'<div class="ours">📌 <b>In our project:</b> {term["example"]}</div>'
            "</div>"
            for term in terms
        ],
        2,
    )
