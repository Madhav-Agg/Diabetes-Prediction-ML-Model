"""Create scaler.pkl and a slim evaluation_summary.json for the Streamlit app."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from src.paths import DATASET_PATH, EVAL_FULL_PATH, EVAL_SUMMARY_PATH, MODEL_DIR, SCALER_PATH
from src.preprocessing import clean_dataset

CURVE_POINTS = 200


def downsample(xs, n=CURVE_POINTS):
    if xs is None:
        return None
    if len(xs) <= n:
        return list(xs)
    idx = np.linspace(0, len(xs) - 1, n, dtype=int)
    return [xs[int(i)] for i in idx]


def slim(raw: dict) -> dict:
    out = {}
    for name, m in raw.items():
        out[name] = {
            "accuracy": m["accuracy"],
            "precision": m["precision"],
            "recall": m["recall"],
            "f1": m["f1"],
            "cv_score": m.get("cv_score"),
            "confusion_matrix": m["confusion_matrix"],
            "roc_auc": m.get("roc_auc"),
            "avg_precision": m.get("avg_precision"),
            "feature_importance": m.get("feature_importance"),
            "fpr": downsample(m.get("fpr")),
            "tpr": downsample(m.get("tpr")),
            "precision_curve": downsample(m.get("precision_curve")),
            "recall_curve": downsample(m.get("recall_curve")),
        }
    return out


def main() -> None:
    MODEL_DIR.mkdir(exist_ok=True)

    if DATASET_PATH.exists() and not SCALER_PATH.exists():
        df = clean_dataset(pd.read_csv(DATASET_PATH))
        x = df.drop("diabetes", axis=1)
        y = df["diabetes"]
        x_train, _, _, _ = train_test_split(
            x, y, test_size=0.20, random_state=42, stratify=y
        )
        scaler = StandardScaler()
        scaler.fit(x_train)
        joblib.dump(scaler, SCALER_PATH)
        print(f"Wrote {SCALER_PATH}")
    elif SCALER_PATH.exists():
        print(f"Scaler already present: {SCALER_PATH}")
    else:
        print("Dataset missing; skipped scaler.")

    if EVAL_FULL_PATH.exists():
        with open(EVAL_FULL_PATH, encoding="utf-8") as f:
            raw = json.load(f)
        summary = slim(raw)
        with open(EVAL_SUMMARY_PATH, "w", encoding="utf-8") as f:
            json.dump(summary, f)
        full_kb = EVAL_FULL_PATH.stat().st_size / 1024
        slim_kb = EVAL_SUMMARY_PATH.stat().st_size / 1024
        print(f"Wrote {EVAL_SUMMARY_PATH} ({slim_kb:.1f} KB, from {full_kb:.1f} KB)")
    else:
        print("evaluation_results.json missing; skipped summary.")


if __name__ == "__main__":
    main()
