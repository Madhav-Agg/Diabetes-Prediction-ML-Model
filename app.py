from src.theme import APP_NAME, APP_TAGLINE, init_page

init_page("Overview")

import streamlit as st

from src.charts import bar, donut, histogram_from_bins
from src.components import disclaimer, metric_strip, page_header
from src.data_access import (
    best_model_name,
    evaluation_table,
    load_dataset_insights,
    load_evaluation,
    missing_asset_message,
)

page_header(
    "Overview",
    APP_NAME,
    APP_TAGLINE + ". Four trained classifiers, one held-out test set, and a structured risk form.",
)

eval_data = load_evaluation()
insights = load_dataset_insights()
table = evaluation_table()

if eval_data:
    best = best_model_name()
    best_acc = eval_data[best]["accuracy"] * 100
    n_models = len(eval_data)
else:
    best = "—"
    best_acc = None
    n_models = 0

n_records = f"{insights['n']:,}" if insights else "Unavailable"

metric_strip(
    [
        ("Patients in dataset", n_records),
        ("Trained models", str(n_models) if n_models else "—"),
        ("Best model", best),
        ("Held-out accuracy", f"{best_acc:.2f}%" if best_acc is not None else "—"),
    ]
)

st.markdown('<div class="sdrp-section-rule"></div>', unsafe_allow_html=True)

c1, c2, c3 = st.columns(3)
with c1:
    st.page_link("pages/1_Diabetes_Prediction.py", label="Diabetes prediction")
with c2:
    st.page_link("pages/2_BMI_Calculator.py", label="BMI calculator")
with c3:
    st.page_link("pages/4_Model_Comparison.py", label="Compare models")

st.markdown("## Snapshot")

left, right = st.columns((1.15, 1), gap="large")

with left:
    if table.empty:
        st.warning(missing_asset_message("evaluation"))
    else:
        fig = bar(
            table["Model"],
            table["Accuracy"],
            title="Held-out accuracy",
            y_title="Accuracy (%)",
            highlight=best,
            text=[f"{v:.2f}%" for v in table["Accuracy"]],
        )
        fig.update_yaxes(range=[90, 100])
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

with right:
    if insights is None:
        st.warning(missing_asset_message("dataset"))
    else:
        fig = donut(
            ["Without diabetes", "With diabetes"],
            [insights["non_diabetic"], insights["diabetic"]],
            title="Class mix after de-duplication",
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        st.caption(
            f"{insights['diabetic']:,} of {insights['n']:,} records are labelled diabetic "
            f"({insights['rate']:.1f}%). The label is imbalanced; recall matters more than raw accuracy."
        )

if insights is not None:
    hist = insights["age_hist"]
    fig = histogram_from_bins(
        hist["centers"],
        hist["non_diabetic"],
        hist["diabetic"],
        "Without diabetes",
        "With diabetes",
        "Age distribution (binned counts)",
        "Age (years)",
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

st.markdown("## How to use this dashboard")
st.markdown(
    """
1. Open **Diabetes Prediction** and enter demographics plus clinical markers.
2. Read the class, model name, and probability together — not the probability alone.
3. Use **Model Analytics** and **Model Comparison** to see how the score was validated.
4. **Dataset Insights** shows population patterns, not your personal outlook.
"""
)

disclaimer()
