from src.theme import APP_NAME, init_page

init_page("About")

import streamlit as st

from src.components import disclaimer, page_header
from src.data_access import evaluation_table

page_header(
    "Project",
    "About this project",
    f"{APP_NAME} is an educational dashboard around a tabular diabetes classification task.",
)

st.markdown("## What it does")
st.markdown(
    """
    - Scores eight routine fields with four classical models trained offline.
    - Shows held-out accuracy, confusion matrices, ROC and precision–recall curves from saved metrics.
    - Summarises the public training table without shipping 100k points into the browser.
    - Offers a BMI calculator and a short medical reference — both educational.
    """
)

st.markdown("## Models")
table = evaluation_table()
if table.empty:
    st.warning("Evaluation metrics are not loaded. Run `python train.py`.")
else:
    st.dataframe(
        table.style.format(
            {"Accuracy": "{:.2f}", "Precision": "{:.2f}", "Recall": "{:.2f}", "F1": "{:.2f}", "ROC-AUC": "{:.2f}", "CV": "{:.2f}"}
        ),
        hide_index=True,
        use_container_width=True,
    )

st.markdown("## Stack")
st.markdown("Python, Streamlit, scikit-learn, XGBoost, Plotly, pandas. Training lives in `train.py` and never runs inside the web app.")

st.markdown("## Run locally")
st.code(
    "pip install -r requirements.txt\n"
    "python scripts/build_app_assets.py\n"
    "streamlit run app.py",
    language="bash",
)

st.markdown("## Deploy on Streamlit Community Cloud")
st.markdown(
    """
    1. Push this repository, including `dataset/diabetes_prediction_dataset.csv`, `model/*.pkl`, and `model/evaluation_summary.json`.
    2. Set the main file to `app.py`.
    3. Use Python 3.11 (`runtime.txt`).
    4. Do not point the app at machine-specific paths; all files are resolved from the repo root.
    """
)

st.markdown("## Author")
st.markdown("Madhav Aggarwal. Open source, educational use.")

disclaimer()
