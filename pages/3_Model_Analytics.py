from src.theme import init_page

init_page("Model Analytics")

import numpy as np
import streamlit as st

from src.charts import hbar, heatmap, line_xy
from src.components import missing, page_header
from src.data_access import load_evaluation, missing_asset_message
from src.paths import FEATURE_LABELS, FEATURE_ORDER

page_header(
    "Validation",
    "Model analytics",
    "Inspect one trained model at a time. Every figure uses the stored held-out evaluation — models are not retrained in the app.",
)

eval_data = load_evaluation()
if not eval_data:
    missing(missing_asset_message("evaluation"))
    st.stop()

names = list(eval_data.keys())
default = names.index("XGBoost") if "XGBoost" in names else 0
selected = st.selectbox("Model", names, index=default)
metrics = eval_data[selected]

section = st.radio(
    "Chart",
    ["Overview", "Confusion matrix", "ROC", "Precision–recall", "Feature influence"],
    horizontal=True,
)

if section == "Overview":
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Accuracy", f"{metrics['accuracy']*100:.2f}%")
    m2.metric("Precision", f"{metrics['precision']*100:.2f}%")
    m3.metric("Recall", f"{metrics['recall']*100:.2f}%")
    m4.metric("F1", f"{metrics['f1']*100:.2f}%")
    m5.metric("ROC-AUC", f"{metrics['roc_auc']*100:.2f}%" if metrics.get("roc_auc") else "—")
    st.caption(
        "Accuracy looks high because the dataset is imbalanced. Recall on the diabetes class is the stricter number."
    )
    if metrics.get("cv_score") is not None:
        st.write(f"5-fold CV accuracy on the training split: **{metrics['cv_score']*100:.2f}%**.")

elif section == "Confusion matrix":
    cm = np.array(metrics["confusion_matrix"])
    fig = heatmap(
        cm,
        ["Predicted negative", "Predicted positive"],
        ["Actual negative", "Actual positive"],
        f"Confusion matrix · {selected}",
        text=cm,
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    tn, fp, fn, tp = cm.ravel()
    st.markdown(
        f"- True negatives: **{tn:,}** · False positives: **{fp:,}**\n"
        f"- False negatives: **{fn:,}** · True positives: **{tp:,}**"
    )

elif section == "ROC":
    if metrics.get("fpr") is None:
        st.info("This model has no stored ROC curve.")
    else:
        fig = line_xy(
            metrics["fpr"],
            metrics["tpr"],
            f"ROC · {selected} (AUC {metrics['roc_auc']:.3f})",
            "False positive rate",
            "True positive rate",
            selected,
        )
        fig.add_scatter(
            x=[0, 1],
            y=[0, 1],
            mode="lines",
            name="Chance",
            line=dict(color="#8AA0B8", dash="dash", width=1),
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

elif section == "Precision–recall":
    if metrics.get("precision_curve") is None:
        st.info("This model has no stored precision–recall curve.")
    else:
        ap = metrics.get("avg_precision")
        title = f"Precision–recall · {selected}"
        if ap is not None:
            title += f" (AP {ap:.3f})"
        fig = line_xy(
            metrics["recall_curve"],
            metrics["precision_curve"],
            title,
            "Recall",
            "Precision",
            selected,
            color="#0E8A7C",
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        st.caption("Precision–recall is the more honest view on a ~8% positive class.")

else:
    importance = metrics.get("feature_importance")
    if not importance:
        st.info("Feature influence is not stored for this model.")
    else:
        values = np.array(importance, dtype=float)
        values = values / values.sum() * 100
        labels = [FEATURE_LABELS.get(name, name) for name in FEATURE_ORDER]
        fig = hbar(labels, values, f"Relative feature influence · {selected}", "Share of total (%)")
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        st.caption("Tree importances and absolute logistic coefficients are not comparable across model families. They are not causal effects.")
