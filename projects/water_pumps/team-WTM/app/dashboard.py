"""PumpWatch: presentation dashboard for the water pump model (Issue #27).

Run from the team-WTM folder:
    uv run streamlit run app/dashboard.py

Layout and widgets only. Every number comes from team_wtm.analysis.results
(or team_wtm.analysis.glossary), which verify each report against the selected
model's manifest. Nothing here fits a model or rescores the holdout.

Tabs: Model results · Regions · Why this result? · Maintenance view ·
About this model · Glossary. The sidebar picks a region for the spotlight.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from team_wtm.analysis import results
from team_wtm.analysis.glossary import CATEGORIES, glossary_terms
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


# ---------------------------------------------------------------------------
# Small building blocks
# ---------------------------------------------------------------------------


def kpi(column, value, label, note=""):
    column.markdown(
        f'<div class="kpi"><div class="kpi-value">{value}</div>'
        f'<div class="kpi-label">{label}</div><div class="kpi-note">{note}</div></div>',
        unsafe_allow_html=True,
    )


def box(text, colour):
    st.markdown(f'<div class="box box-{colour}">{text}</div>', unsafe_allow_html=True)


def caption(text):
    text = text.replace("`", "")
    st.markdown(f'<div class="caption">{text}</div>', unsafe_allow_html=True)


def gauge(value, title, colour):
    figure = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=value * 100,
            number={"suffix": "%", "font": {"size": 44, "color": colour}},
            title={"text": title, "font": {"size": 14, "color": MUTED}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": MUTED},
                "bar": {"color": colour, "thickness": 0.3},
                "bgcolor": "#f2f4f7",
                "borderwidth": 0,
            },
        )
    )
    figure.update_layout(height=230, margin={"l": 35, "r": 35, "t": 50, "b": 0})
    return figure


def explainer(title, text):
    with st.expander(f"💡 {title}"):
        st.markdown(text)


# ---------------------------------------------------------------------------
# Sidebar: model card and region spotlight
# ---------------------------------------------------------------------------

with st.sidebar:
    st.markdown("## 💧 PumpWatch")
    st.markdown(
        '<div class="side-label">🎯 REGION SPOTLIGHT</div>', unsafe_allow_html=True
    )
    st.markdown("Pick a region to see how well the model finds its repairs.")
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
        '<div class="side-card">Results describe the <b>recorded</b> condition. '
        "They are associations, not causes, and not forecasts of failures.</div>",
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

tab_results, tab_regions, tab_why, tab_maint, tab_about, tab_terms = st.tabs(
    [
        "📊 Model results",
        "🗺️ Regions",
        "🔍 Why this result?",
        "🔧 Maintenance view",
        "ℹ️ About this model",
        "📚 Glossary",
    ]
)


# ---------------------------------------------------------------------------
# Tab 1: model results
# ---------------------------------------------------------------------------

with tab_results:
    explainer(
        "What is this tab showing?",
        "How well the selected model classifies the three pump conditions. The top "
        "row uses the **holdout**: pumps kept aside and scored once, after the model "
        "was chosen. The comparison below uses the **5 development folds**. See the "
        "Glossary tab for any term.",
    )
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
        st.plotly_chart(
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
        st.plotly_chart(figure, width="stretch")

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
        st.plotly_chart(figure, width="stretch")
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
        st.plotly_chart(figure, width="stretch")
    with st.expander("Full model comparison table"):
        st.dataframe(view.round(3), hide_index=True, width="stretch")


# ---------------------------------------------------------------------------
# Tab 2: regions
# ---------------------------------------------------------------------------

with tab_regions:
    explainer(
        "What is this tab showing?",
        "How repair detection changes by **region**. *Seen* = the region was in "
        "training (main folds). *Unseen* = the whole region was hidden during "
        "training (region folds), like using the model in a new area. Regions with "
        f"{SMALL} are grey: their scores are too uncertain to compare.",
    )
    st.markdown(f"### 🎯 Spotlight: {region}")
    row = transfer.loc[region]
    g1, g2, g3 = st.columns(3)
    with g1:
        st.plotly_chart(
            gauge(row["repair_recall_main"], "region seen in training", BLUE),
            width="stretch",
        )
    with g2:
        st.plotly_chart(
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
            hover_data=["Records", "Real repairs", "Missed repairs"],
            color_discrete_map={"Selected": NAVY, "Reliable": BLUE, "Too small": GREY},
            category_orders={"Region": chart["Region"].tolist()[::-1]},
            range_x=[0, 1],
        )
        figure.update_layout(
            height=600, margin=MARGIN, yaxis_title=None, legend_title=None
        )
        st.plotly_chart(figure, width="stretch")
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
            ].round(3),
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
    st.plotly_chart(figure, width="stretch")


# ---------------------------------------------------------------------------
# Tab 3: why this result?
# ---------------------------------------------------------------------------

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
        st.plotly_chart(figure, width="stretch")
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
        st.markdown("#### Top groups")
        top = imp[["Column group", "Macro F1 drop", "Repair recall drop"]].head(5)
        st.table(top.set_index("Column group").style.format("{:.3f}"))

    st.divider()
    st.markdown("### Hypotheses H1–H6: what the evidence says")
    caption(
        "Wording from the Sprint 1 research framework · supported = association, "
        "not cause"
    )
    cards = results.hypotheses_view()
    for i in range(0, len(cards), 2):
        columns = st.columns(2)
        for column, (_, row) in zip(columns, cards.iloc[i : i + 2].iterrows()):
            background, text = STATUS_COLORS[row["Status"]]
            column.markdown(
                f'<div class="term"><span class="pill" style="background:{background};'
                f'color:{text}">{row["ID"]} · {row["Status"]}</span>'
                f"<h4 style='margin-top:0.5rem'>{row['Hypothesis']}</h4>"
                f"<p><b>Evidence:</b> {row['Evidence']}</p>"
                f"<p><b>Still open:</b> {row['Still open']}</p></div>",
                unsafe_allow_html=True,
            )


# ---------------------------------------------------------------------------
# Tab 4: maintenance view
# ---------------------------------------------------------------------------

with tab_maint:
    explainer(
        "What is this tab showing?",
        "What the results could mean for planning pump visits. These are "
        "**suggestions for discussion**, based on associations in the recorded "
        "data, not tested interventions.",
    )
    _, main_regions, share = results.unknown_age_concentration(
        tables["region_age_groups"]
    )
    low = regions[regions["Reliable"]].nsmallest(3, "Repair recall")["Region"]
    left, right = st.columns([3, 2])
    with left:
        st.markdown("#### Recommendations")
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
    with right:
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
        st.plotly_chart(figure, width="stretch")
    box(
        "✅ <b>Good use:</b> choose which pumps to <b>check first</b> in regions the "
        "model already knows.",
        "green",
    )
    box(
        "❌ <b>Not for:</b> sending repair orders without a check, new regions, or "
        "predicting when a pump will fail.",
        "red",
    )


# ---------------------------------------------------------------------------
# Tab 5: about this model
# ---------------------------------------------------------------------------

with tab_about:
    settings = data["settings"]
    model_settings = settings["settings"]["model_settings"]
    explainer(
        "What is this model and how was it built?",
        f"A **{identity.model_label}** trained in Sprint 2 on Tanzanian waterpoint "
        "records (Taarifa / Ministry of Water, via the DrivenData competition 'Pump "
        "it Up'). Five models were compared on the same folds; this one was chosen "
        "because it finds more pumps that need repair. The holdout was scored "
        "once, after the choice.",
    )
    left, right = st.columns(2)
    with left:
        st.markdown("#### 📄 Technical specifications")
        box(
            f"<b>Model:</b> {identity.model_label}, "
            f"{model_settings['n_estimators']} trees, "
            f"seed {model_settings['random_state']}<br>"
            f"<b>Columns:</b> {identity.feature_count} "
            f"(column set '{identity.features}')<br>"
            f"<b>Development:</b> {identity.development_records:,} pumps, "
            f"{identity.folds} folds<br>"
            f"<b>Holdout:</b> {identity.holdout_records:,} pumps, scored once<br>"
            f"<b>Run ID:</b> <code>{identity.run_id}</code><br>"
            f"<b>scikit-learn:</b> {settings['versions']['scikit_learn']}<br><br>"
            f"<b>Holdout scores:</b> macro F1 {scores['macro_f1']:.3f} · accuracy "
            f"{scores['accuracy']:.1%} · repair recall {scores['repair_recall']:.1%} · "
            f"repair precision {scores['repair_precision']:.1%}<br>"
            f"<b>Development:</b> macro F1 {seen['macro_f1_mean']:.3f} ± "
            f"{seen['macro_f1_std']:.3f}",
            "blue",
        )
    with right:
        st.markdown("#### ⚖️ Usage guidelines")
        box(
            "✅ <b>Intended use:</b> ranking which pumps to inspect first, in regions "
            "already in the data; understanding which information the model uses.",
            "green",
        )
        box(
            "❌ <b>Not intended for:</b> new regions, automatic repair orders, or "
            "forecasting when a pump will fail.",
            "red",
        )
        box(
            "⚠️ <b>Limitations:</b> labels are one recorded visit (2002–2013); about "
            "half of repairs are missed; age is unknown for whole regions; water "
            "quantity is recorded at the same visit; results are associations.",
            "yellow",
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
    for i in range(0, len(terms), 2):
        columns = st.columns(2)
        for column, term in zip(columns, terms[i : i + 2]):
            column.markdown(
                f'<div class="term"><span class="cat">{term["category"]}</span>'
                f"<h4>{term['term']}</h4><p>{term['meaning']}</p>"
                f'<div class="ours">📌 <b>In our project:</b> {term["example"]}</div>'
                "</div>",
                unsafe_allow_html=True,
            )
