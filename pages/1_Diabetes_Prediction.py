from src.theme import init_page

init_page("Diabetes Prediction")

import streamlit as st

from src.charts import gauge
from src.components import chip, disclaimer, page_header
from src.data_access import available_models, best_model_name, load_model, load_scaler
from src.predict import encode_inputs, score
from src.recommendations import from_session

page_header(
    "Assessment",
    "Diabetes prediction",
    "Enter the same eight fields the models were trained on. Results are a statistical estimate, not a diagnosis.",
)

models = available_models()
default = best_model_name() if best_model_name() in models else models[0]

with st.form("prediction_form"):
    st.markdown("### Personal and demographic")
    d1, d2 = st.columns(2)
    with d1:
        gender = st.selectbox("Gender", ["Female", "Male", "Other"], help="Encoded as in the training data.")
        age = st.number_input("Age (years)", min_value=1, max_value=100, value=45, step=1)
    with d2:
        smoking = st.selectbox(
            "Smoking history",
            ["never", "former", "current", "not current", "ever", "No Info"],
            help="Categories from the source dataset, including 'No Info'.",
        )
        model_name = st.selectbox(
            "Model",
            models,
            index=models.index(default),
            help="All four models share the same scaler and feature order.",
        )

    st.markdown("### Health parameters")
    h1, h2 = st.columns(2)
    with h1:
        bmi = st.number_input("BMI (kg/m²)", min_value=10.0, max_value=70.0, value=26.0, step=0.1)
        hypertension = st.selectbox("Hypertension", ["No", "Yes"])
        heart = st.selectbox("Heart disease", ["No", "Yes"])
    with h2:
        hba1c = st.slider("HbA1c (%)", min_value=3.0, max_value=15.0, value=5.7, step=0.1)
        glucose = st.slider("Blood glucose (mg/dL)", min_value=50, max_value=300, value=120, step=1)

    st.caption("Use the BMI calculator if you need BMI from height and weight. Glucose interpretation depends on fasting status, which this form does not collect.")
    submitted = st.form_submit_button("Estimate risk")

if not submitted and "last_prediction" not in st.session_state:
    disclaimer()
    st.stop()

if submitted:
    errors = []
    if age < 1:
        errors.append("Age must be at least 1 year.")
    if not (10 <= bmi <= 70):
        errors.append("BMI is outside the accepted range (10–70).")
    if errors:
        for err in errors:
            st.error(err)
        st.stop()

    try:
        scaler = load_scaler()
        model = load_model(model_name)
    except FileNotFoundError as exc:
        st.error(str(exc))
        st.stop()

    frame = encode_inputs(gender, age, hypertension, heart, smoking, bmi, hba1c, glucose)
    prediction, probability = score(model, scaler, frame)

    st.session_state["last_prediction"] = {
        "gender": gender,
        "age": age,
        "hypertension": hypertension,
        "heart": heart,
        "smoking": smoking,
        "bmi": bmi,
        "hba1c": hba1c,
        "glucose": glucose,
        "model": model_name,
        "prediction": prediction,
        "probability": probability,
    }

payload = st.session_state["last_prediction"]
prediction = payload["prediction"]
probability = payload["probability"]
model_name = payload["model"]
risk_pct = None if probability is None else probability * 100

st.markdown('<div class="sdrp-section-rule"></div>', unsafe_allow_html=True)
st.markdown("## Result")

kind = "bad" if prediction == 1 else "ok"
label = "Higher modelled risk" if prediction == 1 else "Lower modelled risk"
st.markdown(
    f"{chip(label, kind)} &nbsp; Model: <strong>{model_name}</strong>",
    unsafe_allow_html=True,
)

r1, r2 = st.columns((1, 1), gap="large")
with r1:
    st.markdown(
        f'<p class="sdrp-result-class">{label}</p>',
        unsafe_allow_html=True,
    )
    if risk_pct is None:
        st.write("This model does not expose class probabilities.")
    else:
        st.metric("Estimated probability of the diabetes class", f"{risk_pct:.1f}%")
        st.caption("Probability is the model's score for class 1 on the held-out training definition of diabetes. It is not a personal lifetime risk.")
    st.page_link("pages/7_Healthcare_Recommendations.py", label="Open healthcare recommendations")

with r2:
    if risk_pct is not None:
        st.plotly_chart(
            gauge(risk_pct, "Model probability (%)"),
            use_container_width=True,
            config={"displayModeBar": False},
        )

st.markdown("### Input summary")
summary = {
    "Field": [
        "Gender",
        "Age",
        "BMI",
        "HbA1c",
        "Blood glucose",
        "Smoking history",
        "Hypertension",
        "Heart disease",
        "Model",
    ],
    "Value": [
        payload["gender"],
        f"{payload['age']} years",
        f"{payload['bmi']:.1f} kg/m²",
        f"{payload['hba1c']:.1f} %",
        f"{payload['glucose']} mg/dL",
        payload["smoking"],
        payload["hypertension"],
        payload["heart"],
        payload["model"],
    ],
}
st.dataframe(summary, hide_index=True, use_container_width=True)

st.markdown("### Guidance tied to these values")
for item in from_session(payload)[:6]:
    st.markdown(f"- {item}")

disclaimer()
