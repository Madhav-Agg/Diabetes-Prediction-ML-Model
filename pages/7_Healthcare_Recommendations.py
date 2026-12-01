from src.theme import init_page

init_page("Healthcare Recommendations")

import streamlit as st

from src.components import disclaimer, page_header
from src.recommendations import from_session, general_guidance

page_header(
    "Education",
    "Healthcare recommendations",
    "General cardiometabolic habits drawn from public health guidance. If you just ran a prediction, the first items reflect those inputs.",
)

payload = st.session_state.get("last_prediction")

if payload:
    st.success(
        f"Using your last estimate from **{payload['model']}** "
        f"({'higher' if payload['prediction'] == 1 else 'lower'} modelled risk)."
    )
    st.page_link("pages/1_Diabetes_Prediction.py", label="Edit the prediction inputs")
    items = from_session(payload)
else:
    st.info("No prediction in this session yet. Showing general guidance only.")
    st.page_link("pages/1_Diabetes_Prediction.py", label="Run a prediction first")
    items = general_guidance()

st.markdown("### Suggested discussion points")
for item in items:
    st.markdown(f"- {item}")

st.markdown("### When to seek care promptly")
st.markdown(
    "- Severe thirst, vomiting, confusion, or difficulty breathing\n"
    "- Glucose readings that your clinician has flagged as urgent\n"
    "- Chest pain, sudden weakness, or vision loss — these are emergency symptoms"
)

disclaimer()
