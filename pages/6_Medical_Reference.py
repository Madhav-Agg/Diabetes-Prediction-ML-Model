from src.theme import init_page

init_page("Medical Reference")

import pandas as pd
import streamlit as st

from src.components import disclaimer, page_header

page_header(
    "Reference",
    "Medical reference guide",
    "Commonly cited screening bands for education. Laboratories and guidelines differ; this page does not interpret your results.",
)

topic = st.selectbox(
    "Topic",
    [
        "Blood glucose",
        "HbA1c",
        "BMI",
        "Blood pressure",
        "Cholesterol",
        "Symptoms and risk factors",
    ],
)

if topic == "Blood glucose":
    st.markdown("### Fasting plasma glucose")
    st.dataframe(
        pd.DataFrame(
            {
                "Category": ["Typical reference", "Prediabetes (impaired fasting)", "Diabetes (if confirmed)"],
                "mg/dL": ["< 100", "100–125", "≥ 126"],
                "mmol/L": ["< 5.6", "5.6–6.9", "≥ 7.0"],
            }
        ),
        hide_index=True,
        use_container_width=True,
    )
    st.markdown(
        "A random glucose of **≥ 200 mg/dL** with classic symptoms is used in some diagnostic pathways. "
        "Fasting status, laboratory method, and repeat testing all matter."
    )

elif topic == "HbA1c":
    st.dataframe(
        pd.DataFrame(
            {
                "Category": ["Typical reference", "Prediabetes band", "Diabetes (if confirmed)"],
                "HbA1c": ["< 5.7%", "5.7–6.4%", "≥ 6.5%"],
            }
        ),
        hide_index=True,
        use_container_width=True,
    )
    st.markdown(
        "HbA1c reflects roughly two to three months of glycaemia. Haemoglobin variants, anaemia, and pregnancy can distort it."
    )

elif topic == "BMI":
    st.dataframe(
        pd.DataFrame(
            {
                "Category": ["Underweight", "Normal", "Overweight", "Obesity class I", "Class II", "Class III"],
                "BMI": ["< 18.5", "18.5–24.9", "25.0–29.9", "30.0–34.9", "35.0–39.9", "≥ 40"],
            }
        ),
        hide_index=True,
        use_container_width=True,
    )
    st.markdown("BMI does not separate muscle from fat and is a poor sole marker in athletes and many older adults.")

elif topic == "Blood pressure":
    st.dataframe(
        pd.DataFrame(
            {
                "Category": ["Normal", "Elevated", "Stage 1", "Stage 2", "Crisis — urgent care"],
                "Systolic": ["< 120", "120–129", "130–139", "≥ 140", "> 180"],
                "Diastolic": ["< 80", "< 80", "80–89", "≥ 90", "> 120"],
            }
        ),
        hide_index=True,
        use_container_width=True,
    )
    st.caption("Office categories follow widely used adult charts. Confirm with a clinician; home readings can differ.")

elif topic == "Cholesterol":
    st.dataframe(
        pd.DataFrame(
            {
                "Measure": ["Total", "LDL", "HDL", "Triglycerides"],
                "Often cited desirable (mg/dL)": ["< 200", "< 100", "≥ 60", "< 150"],
            }
        ),
        hide_index=True,
        use_container_width=True,
    )
    st.markdown("Lipid targets are individual. Risk calculators use more than a single LDL cut-off.")

else:
    left, right = st.columns(2)
    with left:
        st.markdown("**Symptoms sometimes reported**")
        st.markdown(
            "- Thirst and frequent urination\n"
            "- Fatigue\n"
            "- Blurred vision\n"
            "- Slow-healing wounds\n"
            "- Unexplained weight change"
        )
    with right:
        st.markdown("**Risk factors often discussed**")
        st.markdown(
            "- Age, family history, prior gestational diabetes\n"
            "- Adiposity and physical inactivity\n"
            "- Hypertension and dyslipidaemia\n"
            "- Smoking\n"
            "- Certain ethnic backgrounds with higher observed rates"
        )

disclaimer()
