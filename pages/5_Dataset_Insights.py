from src.theme import init_page

init_page("Dataset Insights")

import pandas as pd
import streamlit as st

from src.charts import bar, donut, heatmap, histogram_from_bins
from src.components import missing, metric_strip, page_header
from src.data_access import load_dataset_insights, missing_asset_message

page_header(
    "Data",
    "Dataset insights",
    "Charts use binned counts computed once from the cleaned CSV. The raw 100,000-row table is not sent to the browser.",
)

data = load_dataset_insights()
if data is None:
    missing(missing_asset_message("dataset"))
    st.stop()

metric_strip(
    [
        ("Records", f"{data['n']:,}"),
        ("Diabetes labelled", f"{data['diabetic']:,}"),
        ("Not labelled", f"{data['non_diabetic']:,}"),
        ("Prevalence", f"{data['rate']:.1f}%"),
    ]
)

section = st.radio(
    "View",
    ["Class mix", "Age", "BMI", "Glucose & HbA1c", "Correlation"],
    horizontal=True,
)

if section == "Class mix":
    c1, c2 = st.columns((1, 1.2))
    with c1:
        fig = donut(
            ["Without diabetes", "With diabetes"],
            [data["non_diabetic"], data["diabetic"]],
            "Label distribution",
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    with c2:
        fig = bar(
            data["age_prev"]["labels"],
            data["age_prev"]["values"],
            "Diabetes prevalence by age band",
            "Prevalence (%)",
            text=[f"{v:.1f}%" for v in data["age_prev"]["values"]],
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.caption("Prevalence rising with age is a population pattern in this file, not a forecast for one person.")

elif section == "Age":
    h = data["age_hist"]
    fig = histogram_from_bins(
        h["centers"], h["non_diabetic"], h["diabetic"],
        "Without diabetes", "With diabetes", "Age (binned)", "Age (years)",
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.write(
        f"Mean age with diabetes: **{data['means']['age']['diabetic']:.1f}**; "
        f"without: **{data['means']['age']['non_diabetic']:.1f}**."
    )

elif section == "BMI":
    h = data["bmi_hist"]
    fig = histogram_from_bins(
        h["centers"], h["non_diabetic"], h["diabetic"],
        "Without diabetes", "With diabetes", "BMI (binned)", "BMI",
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    fig2 = bar(
        data["bmi_prev"]["labels"],
        data["bmi_prev"]["values"],
        "Prevalence by BMI category",
        "Prevalence (%)",
        text=[f"{v:.1f}%" for v in data["bmi_prev"]["values"]],
    )
    st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})

elif section == "Glucose & HbA1c":
    g = data["glucose_hist"]
    fig = histogram_from_bins(
        g["centers"], g["non_diabetic"], g["diabetic"],
        "Without diabetes", "With diabetes", "Blood glucose (binned)", "mg/dL",
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    a = data["hba1c_hist"]
    fig = histogram_from_bins(
        a["centers"], a["non_diabetic"], a["diabetic"],
        "Without diabetes", "With diabetes", "HbA1c (binned)", "%",
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

else:
    labels = data["corr"]["labels"]
    fig = heatmap(
        data["corr"]["z"],
        labels,
        labels,
        "Pearson correlation (numeric columns)",
        zmid=0,
        colorscale="RdBu",
        text=[[f"{v:.2f}" for v in row] for row in data["corr"]["z"]],
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    rows = []
    for col, label in [
        ("age", "Age"),
        ("bmi", "BMI"),
        ("HbA1c_level", "HbA1c"),
        ("blood_glucose_level", "Blood glucose"),
    ]:
        a = data["means"][col]
        rows.append(
            {
                "Feature": label,
                "Mean without diabetes": round(a["non_diabetic"], 2),
                "Mean with diabetes": round(a["diabetic"], 2),
                "Difference": round(a["diabetic"] - a["non_diabetic"], 2),
            }
        )
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

st.markdown(
    '<div class="sdrp-callout">These are correlations in a public training file. They are not causal effects and they are not personalised advice.</div>',
    unsafe_allow_html=True,
)
