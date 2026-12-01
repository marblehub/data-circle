"""Results page: what the selected model relies on (Issue #27).

Run from the project directory:
    uv run streamlit run app/explain.py

Layout and widgets only. The importance report is accepted only if it was
computed for the selected model run (see team_wtm.analysis.results).
"""

import plotly.express as px
import streamlit as st

from team_wtm.analysis import results

BLUE, ORANGE = "#2a78d6", "#eb6834"

st.set_page_config(page_title="Water pumps: explanation", layout="wide")


@st.cache_data
def load():
    manifest = results.manifest_path()
    table, description = results.read_importance(manifest)
    return results.model_identity(manifest), table, description


try:
    identity, table, description = load()
except (FileNotFoundError, KeyError, ValueError) as error:
    st.error(f"Could not load the model explanation: {error}")
    st.stop()

st.title("What does the model rely on?")
records = description["records_evaluated_per_fold"]
st.caption(
    f"Model run {identity.run_id} · {identity.model_label} · column set "
    f"`{identity.features}` ({identity.feature_count} columns) · grouped permutation "
    f"importance on {description['folds']} development folds "
    f"({sum(records):,} validation records, {records[0]:,} per fold) · "
    f"{description['repeats_per_group_and_fold']} shuffles per group and fold"
)

st.header("Method")
st.markdown(
    "For each development fold, the model is **fitted without that fold's "
    "records**. On those unseen records, all columns of **one group** are "
    "shuffled together, so they lose their link to the pump. The drop in score "
    "shows how much the model **relies** on that group. The labelled holdout "
    "is not used."
)

view = results.importance_view(table)
long = view.melt(
    id_vars="Column group",
    value_vars=["Macro F1 drop", "Repair recall drop"],
    var_name="Score",
    value_name="Drop",
)
errors = view.melt(
    id_vars="Column group",
    value_vars=["Macro F1 drop std", "Repair recall drop std"],
    value_name="std",
)["std"]
long["std"] = errors.to_numpy()
figure = px.bar(
    long,
    x="Drop",
    y="Column group",
    color="Score",
    error_x="std",
    barmode="group",
    orientation="h",
    category_orders={"Column group": view["Column group"].tolist()},
    color_discrete_map={"Macro F1 drop": BLUE, "Repair recall drop": ORANGE},
)
figure.update_layout(
    height=480, margin={"l": 0, "r": 0, "t": 10, "b": 0}, yaxis_title=None
)
st.plotly_chart(figure, width="stretch")
st.caption(
    "Drop = score with real values minus score with the group shuffled "
    "(mean ± std over folds). Larger means the model relies more on the group."
)
st.dataframe(
    view.style.format(
        {
            "Macro F1 drop": "{:.3f}",
            "Macro F1 drop std": "{:.3f}",
            "Repair recall drop": "{:.3f}",
            "Repair recall drop std": "{:.3f}",
        }
    ),
    hide_index=True,
    width="stretch",
)

st.header("Hypotheses H1–H6: what the evidence says")
st.caption(
    "Wording from the Sprint 1 research framework. 'Supported' means an "
    "association in the recorded data, not a cause, and not a forecast of future "
    "failures."
)
hypotheses = results.hypotheses_view()
for _, row in hypotheses.iterrows():
    with st.container(border=True):
        st.markdown(f"**{row['ID']} · {row['Status']}** · {row['Hypothesis']}")
        st.markdown(
            f"- **Evidence:** {row['Evidence']}\n- **Still open:** {row['Still open']}"
        )
        sources = ", ".join(f"`{s.strip()}`" for s in row["Sources"].split(";"))
        st.caption(f"Sources: {sources}")

st.header("Limitations")
st.markdown("\n".join(f"- {item}" for item in description["limitations"]))
