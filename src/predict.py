"""Encode user inputs to match training LabelEncoder order, then score."""

from __future__ import annotations

import pandas as pd

from src.paths import FEATURE_ORDER

# LabelEncoder uses alphabetical order of unique values.
GENDER_MAP = {"Female": 0, "Male": 1, "Other": 2}
SMOKING_MAP = {
    "No Info": 0,
    "current": 1,
    "ever": 2,
    "former": 3,
    "never": 4,
    "not current": 5,
}


def encode_inputs(
    gender: str,
    age: float,
    hypertension: str,
    heart_disease: str,
    smoking_history: str,
    bmi: float,
    hba1c: float,
    glucose: float,
) -> pd.DataFrame:
    yes_no = {"No": 0, "Yes": 1}
    row = {
        "gender": GENDER_MAP[gender],
        "age": float(age),
        "hypertension": yes_no[hypertension],
        "heart_disease": yes_no[heart_disease],
        "smoking_history": SMOKING_MAP[smoking_history],
        "bmi": float(bmi),
        "HbA1c_level": float(hba1c),
        "blood_glucose_level": float(glucose),
    }
    return pd.DataFrame([row], columns=FEATURE_ORDER)


def score(model, scaler, frame: pd.DataFrame) -> tuple[int, float | None]:
    scaled = scaler.transform(frame)
    pred = int(model.predict(scaled)[0])
    proba = None
    if hasattr(model, "predict_proba"):
        proba = float(model.predict_proba(scaled)[0][1])
    return pred, proba
