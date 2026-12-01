"""Results page: model comparison and scores for each pump condition (Issue #27).

Run from the project directory:
    uv run streamlit run app/results.py

Layout and widgets only. The tables come from team_wtm.analysis.results,
which verifies every report against the selected model's manifest.
"""

import plotly.express as px
import streamlit as st

from team_wtm.analysis import results

BLUE, ORANGE, GREY = "#2a78d6", "#eb6834", "#8a8984"
CONDITION_COLORS = {
    "functional": "#0ca30c",
    "functional needs repair": "#fab219",
    "non functional": "#d03b3b",
}

st.set_page_config(page_title="Water pumps: results", layout="wide")


@st.cache_data
def load():
    manifest = results.manifest_path()
    return (
        results.model_identity(manifest),
        results.read_table("model_comparison", manifest),
        results.read_table("per_condition", manifest),
    )


try:
    identity, comparison, per_condition = load()
except (FileNotFoundError, KeyError, ValueError) as error:
    st.error(f"Could not load verified results: {error}")
    st.stop()

st.title("Model results")
st.caption(identity.caption())
st.info(
    "These scores describe the **recorded** pump condition in regions that are "
    "already in the data. They are associations, not causes, and do not predict "
    "when a pump will fail in the future."
)

# --- 1. Model comparison ---------------------------------------------------
st.header("1. Which model works best?")
view = results.model_comparison_view(comparison)
chart_data = view.sort_values("Macro F1")
figure = px.bar(
    chart_data,
    x="Macro F1",
    y="Model",
    error_x="Macro F1 std",
    orientation="h",
    color_discrete_sequence=[BLUE],
    range_x=[0, 0.8],
)
figure.update_layout(
    height=330, margin={"l": 0, "r": 0, "t": 10, "b": 0}, yaxis_title=None
)
st.plotly_chart(figure, width="stretch")
st.caption(
    f"Macro F1 mean ± std over {identity.folds} shared development folds "
    f"({identity.development_records:,} records); all models use the `base` columns, "
    "except the majority baseline, which uses none."
)
st.dataframe(
    view.style.format(
        {
            "Macro F1": "{:.3f}",
            "Macro F1 std": "{:.3f}",
            "Accuracy": "{:.3f}",
            "Repair recall": "{:.3f}",
            "Repair precision": "{:.3f}",
            "Missed repairs per fold": "{:.0f}",
            "False repair alarms per fold": "{:.0f}",
        }
    ),
    hide_index=True,
    width="stretch",
)
st.markdown(
    "- Every model beats the majority baseline, which never finds a pump that "
    "needs repair.\n"
    "- The selected setup uses the balanced Random Forest with more columns "
    "(`full`); section 2 shows its scores.\n"
    "- **Balanced** class weights help the models find more pumps that need repair, "
    "at the cost of more false repair alarms."
)

# --- 2. Scores for each pump condition --------------------------------------
st.header("2. How well does the selected model score each pump condition?")
st.caption(identity.caption())
conditions = results.per_condition_view(
    per_condition, identity.model, identity.features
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
    labels={"metric": "", "mean": "Score (mean ± std)", "condition": "Pump condition"},
    range_y=[0, 1],
)
figure.update_layout(height=360, margin={"l": 0, "r": 0, "t": 10, "b": 0})
st.plotly_chart(figure, width="stretch")
st.table(results.per_condition_wide(conditions))
st.markdown(
    "- **Needs repair** is the hardest condition: it is only about 7% of pumps.\n"
    "- **Recall** = share of pumps in that condition the model finds. "
    "**Precision** = share of the model's calls for that condition that are right."
)
