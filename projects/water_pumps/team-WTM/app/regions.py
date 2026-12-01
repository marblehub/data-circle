"""Results page: regions, pump age, and validation in unseen regions (Issue #27).

Run from the project directory:
    uv run streamlit run app/regions.py

Layout and widgets only. The tables come from team_wtm.analysis.results,
which verifies every report against the selected model's manifest.
"""

import plotly.express as px
import streamlit as st

from team_wtm.analysis import results

BLUE, ORANGE = "#2a78d6", "#eb6834"

st.set_page_config(page_title="Water pumps: regions", layout="wide")


@st.cache_data
def load():
    manifest = results.manifest_path()
    names = ["regional_groups", "age_groups", "region_age_groups"]
    names += ["region_comparison", "region_transfer"]
    tables = {name: results.read_table(name, manifest) for name in names}
    return results.model_identity(manifest), tables


try:
    identity, tables = load()
except (FileNotFoundError, KeyError, ValueError) as error:
    st.error(f"Could not load verified results: {error}")
    st.stop()

small = f"fewer than {results.MIN_REPAIRS} real repairs"

st.title("Where does the model work, and where does it struggle?")
st.caption(identity.caption())
st.info(
    "Part A uses the **main development folds**: every region also appears in "
    "training. Part B is a **separate check** where whole regions are hidden "
    "during training. Results show associations, not causes."
)

# ===========================================================================
st.header("Part A · Main development folds (regions seen in training)")
st.caption(
    identity.caption()
    + " · out-of-fold predictions · each record predicted once by a model "
    "that did not train on it"
)

# --- A1. Regions -------------------------------------------------------------
st.subheader("A1. Results by region")
regions = results.group_view(tables["regional_groups"], "region")
chart = regions.sort_values("Repair recall")
chart["Group"] = chart["Reliable"].map(
    {True: "Reliable", False: f"Too small ({small})"}
)
figure = px.bar(
    chart,
    x="Repair recall",
    y="Region",
    color="Group",
    orientation="h",
    hover_data=["Records", "Real repairs", "Missed repairs"],
    color_discrete_map={"Reliable": BLUE, f"Too small ({small})": "#c3c2b7"},
    range_x=[0, 1],
)
figure.update_layout(
    height=620, margin={"l": 0, "r": 0, "t": 10, "b": 0}, yaxis_title=None
)
st.plotly_chart(figure, width="stretch")
st.caption(
    f"Repair recall = share of real 'needs repair' pumps found. Grey regions have "
    f"{small}: their scores are too uncertain to compare."
)
st.dataframe(
    regions.style.format({"Repair recall": "{:.3f}", "Macro F1": "{:.3f}"}, na_rep="–"),
    hide_index=True,
    width="stretch",
)

# --- A2. Pump age known or unknown --------------------------------------------
st.subheader("A2. Pumps with known and unknown age")
age = results.group_view(tables["age_groups"], "age")
st.dataframe(
    age.style.format({"Repair recall": "{:.3f}", "Macro F1": "{:.3f}"}),
    hide_index=True,
    width="stretch",
)
concentration, main_regions, share = results.unknown_age_concentration(
    tables["region_age_groups"]
)
st.warning(
    f"**Age and region are mixed.** {share:.0%} of pumps with unknown age are in "
    f"{len(main_regions)} regions ({', '.join(main_regions)}). So a difference "
    "between known and unknown age may come from these regions, not from the "
    "missing age. Where every age is unknown, the effect of age cannot be checked."
)
with st.expander("Region × age table (with small-group flags)"):
    st.dataframe(
        tables["region_age_groups"].style.format(
            {
                "accuracy": "{:.3f}",
                "macro_f1": "{:.3f}",
                "repair_recall": "{:.3f}",
                "repair_precision": "{:.3f}",
            },
            na_rep="–",
        ),
        hide_index=True,
        width="stretch",
    )

# ===========================================================================
st.header("Part B · Validation in previously unseen regions")
st.caption(
    f"{identity.model_label} · column set `{identity.features}` · "
    "development records only · whole regions held out (5 region folds); "
    "the labelled holdout is not used"
)
st.error(
    "**In regions the model has never seen, it finds almost no pumps that need "
    "repair.** The main score describes regions already in the data, not new areas."
)
st.table(results.split_comparison_view(tables["region_comparison"]))

transfer = results.region_transfer_long(tables["region_transfer"])
transfer["label"] = [
    f"{region} ({count} repairs{', too small' if tiny else ''})"
    for region, count, tiny in zip(
        transfer["region"], transfer["real_repairs"], transfer["too_small"]
    )
]
figure = px.scatter(
    transfer,
    x="repair_recall",
    y="label",
    color="validation",
    symbol="validation",
    hover_data=["missed_repairs"],
    color_discrete_map={"Region seen in training": BLUE, "Region unseen": ORANGE},
    labels={"repair_recall": "Repair recall", "label": "", "validation": ""},
    range_x=[-0.02, 1],
)
figure.update_traces(marker={"size": 11})
figure.update_layout(height=680, margin={"l": 0, "r": 0, "t": 10, "b": 0})
st.plotly_chart(figure, width="stretch")
st.caption(
    "Blue: region seen in training (main folds). Orange: same region, hidden during "
    "training (region folds). Labels show real repairs per region."
)
st.markdown(
    "- **What it means for maintenance planning:** use the model in regions that "
    "are already surveyed. For a new area, collect some labelled inspections there "
    "first.\n"
    "- Possible reasons (not tested): the share of pumps needing repair differs "
    "strongly by region, and an unseen region has no learned region information."
)
