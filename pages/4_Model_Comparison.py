from src.theme import init_page

init_page("Model Comparison")

import streamlit as st

from src.charts import grouped_bars, overlay_lines
from src.components import missing, page_header
from src.data_access import evaluation_table, load_evaluation, missing_asset_message

page_header(
    "Validation",
    "Model comparison",
    "The same stratified 20% test split was used for every algorithm. Figures below read the stored evaluation file.",
)

eval_data = load_evaluation()
table = evaluation_table()
if table.empty or not eval_data:
    missing(missing_asset_message("evaluation"))
    st.stop()

st.dataframe(
    table.style.format(
        {"Accuracy": "{:.2f}", "Precision": "{:.2f}", "Recall": "{:.2f}", "F1": "{:.2f}", "ROC-AUC": "{:.2f}", "CV": "{:.2f}"}
    ),
    hide_index=True,
    use_container_width=True,
)

section = st.radio("Chart", ["Metrics", "ROC overlay", "Precision–recall overlay"], horizontal=True)

if section == "Metrics":
    fig = grouped_bars(
        table["Model"],
        {
            "Accuracy": table["Accuracy"].tolist(),
            "Precision": table["Precision"].tolist(),
            "Recall": table["Recall"].tolist(),
            "F1": table["F1"].tolist(),
        },
        "Classification metrics (%)",
        "Score (%)",
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    best_acc = table.loc[table["Accuracy"].idxmax(), "Model"]
    best_rec = table.loc[table["Recall"].idxmax(), "Model"]
    st.caption(f"Highest accuracy: {best_acc}. Highest recall: {best_rec}. Those are not the same decision.")

elif section == "ROC overlay":
    series = []
    for name, m in eval_data.items():
        if m.get("fpr") is None:
            continue
        series.append({"name": f"{name} (AUC {m['roc_auc']:.3f})", "x": m["fpr"], "y": m["tpr"]})
    if not series:
        st.info("No ROC curves are stored.")
    else:
        fig = overlay_lines(series, "ROC curves", "False positive rate", "True positive rate", diagonal=True)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

else:
    series = []
    for name, m in eval_data.items():
        if m.get("precision_curve") is None:
            continue
        ap = m.get("avg_precision")
        label = f"{name} (AP {ap:.3f})" if ap is not None else name
        series.append({"name": label, "x": m["recall_curve"], "y": m["precision_curve"]})
    if not series:
        st.info("No precision–recall curves are stored.")
    else:
        fig = overlay_lines(series, "Precision–recall curves", "Recall", "Precision")
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
