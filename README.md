# Smart Diabetes Risk Predictor

Educational healthcare analytics dashboard: four offline-trained classifiers, a structured risk form, and dataset summaries.

**Not a medical diagnosis.** Predictions are statistical estimates from a public tabular dataset.

## Features

- **Overview** — dataset size, best model, compact accuracy and class-mix charts
- **Diabetes Prediction** — eight training features, model picker, probability gauge, input summary
- **BMI Calculator** — metric/imperial inputs and WHO-style bands
- **Model Analytics** — confusion matrix, ROC, precision–recall, feature influence (one model at a time)
- **Model Comparison** — shared test-set metrics and overlaid curves
- **Dataset Insights** — binned distributions and correlation (no 100k-row Plotly payloads)
- **Medical Reference Guide** — commonly cited screening bands
- **Healthcare Recommendations** — general guidance, plus notes from the last prediction in-session
- **About** — stack, run, and deploy notes

## Model performance (held-out test set)

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
| --- | --- | --- | --- | --- | --- |
| XGBoost | 97.05% | 95.85% | 69.52% | 80.59% | 97.6%+ |
| Random Forest | 96.96% | 94.98% | 69.16% | 80.04% | — |
| Logistic Regression | 95.94% | 86.70% | 63.80% | 73.51% | — |
| Decision Tree | 94.83% | 69.33% | 74.23% | 71.70% | — |

Exact figures are loaded from `model/evaluation_summary.json` (derived from training, not invented in the UI).

## Run locally

```bash
pip install -r requirements.txt
python scripts/build_app_assets.py
streamlit run app.py
```

Open http://localhost:8501

Training is **not** part of app startup. To retrain:

```bash
python train.py
python scripts/build_app_assets.py
```

## Deploy (Streamlit Community Cloud)

1. Include `dataset/diabetes_prediction_dataset.csv`, `model/*.pkl`, `model/scaler.pkl`, and `model/evaluation_summary.json` in the repo.
2. Main file: `app.py`
3. Runtime: Python 3.11 (`runtime.txt`)
4. Paths are relative to the repository root — no local machine paths.

## Project layout

```
app.py
train.py
scripts/build_app_assets.py
pages/          # Streamlit multipage routes
src/            # theme, cached data access, charts, prediction
dataset/
model/
assets/logo.svg
.streamlit/config.toml
```

## Why the app is structured this way

- **Contrast:** Streamlit is locked to a light theme. Sidebar CSS no longer sets `* { color: white }`, which previously made native nav labels invisible on white pills.
- **Speed:** Evaluation curves are downsampled to ~200 points. Dataset charts use cached bin counts. Models load with `st.cache_resource`. Analytics sections render only the selected chart.
- **Cloud:** Missing files surface an explicit error instead of a blank page.
