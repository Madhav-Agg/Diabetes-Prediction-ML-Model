"""Cached dataset stats, evaluation metrics, and model objects."""

from __future__ import annotations

import json
from typing import Any

import joblib
import numpy as np
import pandas as pd
import streamlit as st

from src.paths import (
    BEST_MODEL_PATH,
    DATASET_PATH,
    EVAL_FULL_PATH,
    EVAL_SUMMARY_PATH,
    FEATURE_LABELS,
    FEATURE_ORDER,
    MODEL_FILES,
    SCALER_PATH,
)

CURVE_POINTS = 200


def _downsample(xs: list | None, n: int = CURVE_POINTS) -> list | None:
    if xs is None:
        return None
    if len(xs) <= n:
        return list(xs)
    idx = np.linspace(0, len(xs) - 1, n, dtype=int)
    return [xs[i] for i in idx]


def _slim_model_metrics(raw: dict) -> dict[str, Any]:
    slim: dict[str, Any] = {}
    for name, metrics in raw.items():
        slim[name] = {
            "accuracy": metrics["accuracy"],
            "precision": metrics["precision"],
            "recall": metrics["recall"],
            "f1": metrics["f1"],
            "cv_score": metrics.get("cv_score"),
            "confusion_matrix": metrics["confusion_matrix"],
            "roc_auc": metrics.get("roc_auc"),
            "avg_precision": metrics.get("avg_precision"),
            "feature_importance": metrics.get("feature_importance"),
            "fpr": _downsample(metrics.get("fpr")),
            "tpr": _downsample(metrics.get("tpr")),
            "precision_curve": _downsample(metrics.get("precision_curve")),
            "recall_curve": _downsample(metrics.get("recall_curve")),
        }
    return slim


@st.cache_data(show_spinner=False)
def load_evaluation() -> dict[str, Any]:
    if EVAL_SUMMARY_PATH.exists():
        with open(EVAL_SUMMARY_PATH, encoding="utf-8") as f:
            return json.load(f)
    if not EVAL_FULL_PATH.exists():
        return {}
    with open(EVAL_FULL_PATH, encoding="utf-8") as f:
        raw = json.load(f)
    return _slim_model_metrics(raw)


@st.cache_data(show_spinner=False)
def evaluation_table() -> pd.DataFrame:
    data = load_evaluation()
    if not data:
        return pd.DataFrame()
    rows = []
    for name, m in data.items():
        rows.append(
            {
                "Model": name,
                "Accuracy": m["accuracy"] * 100,
                "Precision": m["precision"] * 100,
                "Recall": m["recall"] * 100,
                "F1": m["f1"] * 100,
                "ROC-AUC": (m["roc_auc"] * 100) if m.get("roc_auc") is not None else None,
                "CV": (m["cv_score"] * 100) if m.get("cv_score") is not None else None,
            }
        )
    return pd.DataFrame(rows)


def best_model_name() -> str:
    table = evaluation_table()
    if table.empty:
        return "XGBoost"
    return table.sort_values("Accuracy", ascending=False).iloc[0]["Model"]


def available_models() -> list[str]:
    names = [name for name, path in MODEL_FILES.items() if path.exists()]
    if BEST_MODEL_PATH.exists() and "XGBoost" not in names:
        names.append("XGBoost")
    return names or list(MODEL_FILES.keys())


@st.cache_resource(show_spinner=False)
def load_scaler():
    if SCALER_PATH.exists():
        return joblib.load(SCALER_PATH)

    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import StandardScaler

    from src.preprocessing import clean_dataset

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Neither {SCALER_PATH.name} nor the dataset was found. "
            "Run `python train.py` locally, then redeploy."
        )
    df = clean_dataset(pd.read_csv(DATASET_PATH))
    x = df.drop("diabetes", axis=1)
    y = df["diabetes"]
    x_train, _, _, _ = train_test_split(x, y, test_size=0.20, random_state=42, stratify=y)
    scaler = StandardScaler()
    scaler.fit(x_train)
    return scaler


@st.cache_resource(show_spinner=False)
def load_model(name: str):
    path = MODEL_FILES.get(name)
    if path is not None and path.exists():
        return joblib.load(path)
    if name == "XGBoost" and BEST_MODEL_PATH.exists():
        return joblib.load(BEST_MODEL_PATH)
    raise FileNotFoundError(
        f"Trained model '{name}' was not found in model/. Run `python train.py` to create it."
    )


def _binned_by_class(series: pd.Series, labels: pd.Series, bins: int) -> dict:
    counts0, edges = np.histogram(series[labels == 0], bins=bins)
    counts1, _ = np.histogram(series[labels == 1], bins=edges)
    centers = ((edges[:-1] + edges[1:]) / 2).tolist()
    return {
        "centers": centers,
        "non_diabetic": counts0.tolist(),
        "diabetic": counts1.tolist(),
    }


@st.cache_data(show_spinner=False)
def load_dataset_insights() -> dict[str, Any] | None:
    """Return compact aggregates — never the raw 100k-row frame."""
    if not DATASET_PATH.exists():
        return None

    df = pd.read_csv(DATASET_PATH)
    df = df.drop_duplicates()
    n = len(df)
    diabetic = int((df["diabetes"] == 1).sum())
    non = n - diabetic

    numeric = df.select_dtypes(include="number")
    corr = numeric.corr().round(2)

    age_group = pd.cut(
        df["age"],
        bins=[0, 18, 30, 40, 50, 60, 70, 120],
        labels=["0–18", "19–30", "31–40", "41–50", "51–60", "61–70", "70+"],
    )
    age_prev = (df.assign(age_group=age_group).groupby("age_group", observed=True)["diabetes"].mean() * 100)

    bmi_cat = pd.cut(
        df["bmi"],
        bins=[0, 18.5, 25, 30, 200],
        labels=["Underweight", "Normal", "Overweight", "Obese"],
    )
    bmi_prev = (df.assign(bmi_cat=bmi_cat).groupby("bmi_cat", observed=True)["diabetes"].mean() * 100)

    means = {}
    for col in ["age", "bmi", "HbA1c_level", "blood_glucose_level"]:
        means[col] = {
            "non_diabetic": float(df.loc[df["diabetes"] == 0, col].mean()),
            "diabetic": float(df.loc[df["diabetes"] == 1, col].mean()),
        }

    return {
        "n": int(n),
        "diabetic": diabetic,
        "non_diabetic": non,
        "rate": diabetic / n * 100 if n else 0,
        "age_hist": _binned_by_class(df["age"], df["diabetes"], 24),
        "bmi_hist": _binned_by_class(df["bmi"], df["diabetes"], 24),
        "glucose_hist": _binned_by_class(df["blood_glucose_level"], df["diabetes"], 20),
        "hba1c_hist": _binned_by_class(df["HbA1c_level"], df["diabetes"], 16),
        "age_prev": {"labels": [str(i) for i in age_prev.index], "values": age_prev.round(2).tolist()},
        "bmi_prev": {"labels": [str(i) for i in bmi_prev.index], "values": bmi_prev.round(2).tolist()},
        "corr": {"z": corr.values.tolist(), "labels": corr.columns.tolist()},
        "means": means,
        "feature_labels": FEATURE_LABELS,
        "feature_order": FEATURE_ORDER,
    }


def missing_asset_message(kind: str) -> str:
    if kind == "dataset":
        return (
            "The dataset file was not found at `dataset/diabetes_prediction_dataset.csv`. "
            "Add the CSV to the repository (do not gitignore it) and redeploy."
        )
    if kind == "evaluation":
        return (
            "Model evaluation results were not found. Run `python train.py` to generate "
            "`model/evaluation_summary.json`, then restart the app."
        )
    return "A required project file is missing. Check the About page for setup steps."
