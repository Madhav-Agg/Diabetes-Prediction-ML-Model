from src.theme import init_page

init_page("BMI Calculator")

import streamlit as st

from src.charts import gauge
from src.components import chip, disclaimer, page_header
from src.recommendations import bmi_band, personalized

page_header(
    "Tools",
    "BMI calculator",
    "BMI is a screening ratio, not a direct measure of fat or health. Athletes, older adults, and pregnancy all limit its meaning.",
)

with st.form("bmi_form"):
    u1, u2 = st.columns(2)
    with u1:
        height_unit = st.selectbox("Height unit", ["Centimetres", "Feet and inches"])
        if height_unit == "Centimetres":
            height_cm = st.number_input("Height (cm)", min_value=50.0, max_value=250.0, value=170.0, step=0.5)
        else:
            height_ft = st.number_input("Height (feet)", min_value=1, max_value=8, value=5, step=1)
            height_in = st.number_input("Height (inches)", min_value=0, max_value=11, value=7, step=1)
            height_cm = (height_ft * 30.48) + (height_in * 2.54)
    with u2:
        weight_unit = st.selectbox("Weight unit", ["Kilograms", "Pounds"])
        if weight_unit == "Kilograms":
            weight_kg = st.number_input("Weight (kg)", min_value=20.0, max_value=300.0, value=70.0, step=0.1)
        else:
            weight_lbs = st.number_input("Weight (lb)", min_value=45.0, max_value=660.0, value=154.0, step=0.5)
            weight_kg = weight_lbs * 0.453592
    submitted = st.form_submit_button("Calculate BMI")

if not submitted:
    st.markdown(
        """
        **Formula:** weight (kg) ÷ height (m)².

        | Category | BMI |
        | --- | --- |
        | Underweight | < 18.5 |
        | Normal | 18.5–24.9 |
        | Overweight | 25.0–29.9 |
        | Obesity | ≥ 30.0 |
        """
    )
    disclaimer()
    st.stop()

if height_cm <= 0:
    st.error("Height must be greater than zero.")
    st.stop()

height_m = height_cm / 100.0
bmi = weight_kg / (height_m ** 2)
band = bmi_band(bmi)
labels = {
    "underweight": ("Underweight", "warn"),
    "normal": ("Normal range", "ok"),
    "overweight": ("Overweight", "warn"),
    "obese": ("Obesity range", "bad"),
}
title, kind = labels[band]

st.markdown("## Result")
st.markdown(chip(title, kind), unsafe_allow_html=True)

c1, c2 = st.columns(2)
with c1:
    st.metric("BMI", f"{bmi:.1f}")
    st.caption(f"Height {height_cm:.1f} cm · Weight {weight_kg:.1f} kg")
    for item in personalized(bmi=bmi, hba1c=5.0, glucose=90, smoking="never")[:2]:
        st.markdown(f"- {item}")
with c2:
    fig = gauge(
        bmi,
        "BMI",
        vmin=10,
        vmax=45,
        steps=[
            {"range": [10, 18.5], "color": "#FBF0DC"},
            {"range": [18.5, 25], "color": "#E6F5EE"},
            {"range": [25, 30], "color": "#FBF0DC"},
            {"range": [30, 45], "color": "#FBEAEA"},
        ],
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

st.caption("You can copy this BMI into the prediction form. The prediction page does not read this calculator automatically.")
disclaimer()
