"""Project-root paths that work locally and on Streamlit Cloud."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATASET_PATH = ROOT / "dataset" / "diabetes_prediction_dataset.csv"
MODEL_DIR = ROOT / "model"
ASSETS_DIR = ROOT / "assets"

EVAL_SUMMARY_PATH = MODEL_DIR / "evaluation_summary.json"
EVAL_FULL_PATH = MODEL_DIR / "evaluation_results.json"
SCALER_PATH = MODEL_DIR / "scaler.pkl"
BEST_MODEL_PATH = MODEL_DIR / "diabetes_model.pkl"

MODEL_FILES = {
    "Logistic Regression": MODEL_DIR / "logistic_regression_model.pkl",
    "Decision Tree": MODEL_DIR / "decision_tree_model.pkl",
    "Random Forest": MODEL_DIR / "random_forest_model.pkl",
    "XGBoost": MODEL_DIR / "xgboost_model.pkl",
}

FEATURE_ORDER = [
    "gender",
    "age",
    "hypertension",
    "heart_disease",
    "smoking_history",
    "bmi",
    "HbA1c_level",
    "blood_glucose_level",
]

FEATURE_LABELS = {
    "gender": "Gender",
    "age": "Age",
    "hypertension": "Hypertension",
    "heart_disease": "Heart disease",
    "smoking_history": "Smoking history",
    "bmi": "BMI",
    "HbA1c_level": "HbA1c",
    "blood_glucose_level": "Blood glucose",
}
