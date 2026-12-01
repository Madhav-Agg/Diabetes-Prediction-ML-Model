"""General lifestyle guidance keyed to entered values. Not medical advice."""

from __future__ import annotations


def bmi_band(bmi: float) -> str:
    if bmi < 18.5:
        return "underweight"
    if bmi < 25:
        return "normal"
    if bmi < 30:
        return "overweight"
    return "obese"


def personalized(bmi: float, hba1c: float, glucose: float, smoking: str) -> list[str]:
    items: list[str] = []
    band = bmi_band(bmi)
    if band == "underweight":
        items.append("BMI is below 18.5. A clinician or dietitian can check whether intake or another condition is involved.")
    elif band == "overweight":
        items.append("BMI is in the overweight range (25.0–29.9). Modest, sustained weight change is often discussed as part of cardiometabolic care.")
    elif band == "obese":
        items.append("BMI is 30 or higher. Clinical guidelines treat this as a prompt for structured weight and metabolic review.")

    if 5.7 <= hba1c < 6.5:
        items.append("HbA1c is in the commonly cited prediabetes band (5.7–6.4%). Confirm with a laboratory test ordered by a clinician.")
    elif hba1c >= 6.5:
        items.append("HbA1c is at or above 6.5%, a threshold used in diabetes diagnosis. This app cannot diagnose — arrange clinical testing.")

    if glucose >= 126:
        items.append("The entered glucose value is in a range that, if fasting and confirmed, can meet diabetes criteria. Timing of the last meal matters.")
    elif glucose >= 100:
        items.append("The entered glucose value is in a range often discussed as impaired fasting glucose if it was a true fasting sample.")

    if smoking in {"current", "ever"}:
        items.append("Current or recent smoking is a modifiable cardiometabolic risk factor. Cessation support is worth raising with a clinician.")

    return items


def general_guidance() -> list[str]:
    return [
        "Eat a pattern rich in vegetables, legumes, and whole grains; limit sugary drinks and ultra-processed snacks.",
        "Aim for at least 150 minutes of moderate activity per week, plus two sessions of muscle-strengthening work, if your clinician agrees.",
        "Keep a regular sleep window and treat sleep apnea symptoms as a medical issue, not a lifestyle footnote.",
        "Know your numbers: blood pressure, lipids, HbA1c, and kidney function at the interval your clinician recommends.",
        "If you use tobacco, ask for a cessation plan. If you drink alcohol, stay within local low-risk limits.",
        "This list is general education. It is not a care plan and does not replace professional advice.",
    ]


def from_session(payload: dict | None) -> list[str]:
    if not payload:
        return general_guidance()
    return personalized(
        bmi=payload["bmi"],
        hba1c=payload["hba1c"],
        glucose=payload["glucose"],
        smoking=payload["smoking"],
    ) + general_guidance()
