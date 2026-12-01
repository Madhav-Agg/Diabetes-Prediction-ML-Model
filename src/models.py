import pandas as pd
import numpy as np
import joblib

from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    roc_curve,
    auc,
    precision_recall_curve,
    average_precision_score
)
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC

from xgboost import XGBClassifier


def train_models(X_train, X_test, y_train, y_test):
    models = {
        "Logistic Regression":
            LogisticRegression(max_iter=1000, random_state=42),

        "Decision Tree":
            DecisionTreeClassifier(random_state=42),

        "Random Forest":
            RandomForestClassifier(
                n_estimators=300,
                random_state=42
            ),

        "XGBoost":
            XGBClassifier(
                n_estimators=300,
                learning_rate=0.1,
                max_depth=6,
                subsample=0.8,
                colsample_bytree=0.8,
                random_state=42,
                eval_metric="logloss"
            )
    }

    results = {}
    detailed_results = {}
    all_models = {}
    all_predictions = {}
    all_probabilities = {}

    best_model = None
    best_prediction = None

    best_accuracy = 0

    print("\n" + "="*70)
    print("Training Models")
    print("="*70)

    for name, model in models.items():
        print(f"\n{name}")

        model.fit(X_train, y_train)
        prediction = model.predict(X_test)

        accuracy = accuracy_score(y_test, prediction)
        precision = precision_score(y_test, prediction, average='binary')
        recall = recall_score(y_test, prediction, average='binary')
        f1 = f1_score(y_test, prediction, average='binary')

        cv = cross_val_score(model, X_train, y_train, cv=5).mean()

        print(f"Accuracy        : {accuracy*100:.2f}%")
        print(f"Precision       : {precision*100:.2f}%")
        print(f"Recall          : {recall*100:.2f}%")
        print(f"F1 Score        : {f1*100:.2f}%")
        print(f"Cross Validation: {cv*100:.2f}%")

        # Confusion Matrix
        cm = confusion_matrix(y_test, prediction)

        # ROC Curve and AUC
        if hasattr(model, "predict_proba"):
            probabilities = model.predict_proba(X_test)[:, 1]
            fpr, tpr, _ = roc_curve(y_test, probabilities)
            roc_auc = auc(fpr, tpr)
        else:
            probabilities = None
            fpr, tpr, roc_auc = None, None, None

        # Precision-Recall Curve
        if hasattr(model, "predict_proba"):
            prec, rec, _ = precision_recall_curve(y_test, probabilities)
            avg_prec = average_precision_score(y_test, probabilities)
        else:
            prec, rec, avg_prec = None, None, None

        # Feature Importance
        if hasattr(model, 'feature_importances_'):
            feature_importance = model.feature_importances_
        elif hasattr(model, 'coef_'):
            feature_importance = np.abs(model.coef_[0])
        else:
            feature_importance = None

        results[name] = accuracy

        detailed_results[name] = {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1': f1,
            'cv_score': cv,
            'confusion_matrix': cm,
            'roc_auc': roc_auc,
            'fpr': fpr,
            'tpr': tpr,
            'precision_curve': prec,
            'recall_curve': rec,
            'avg_precision': avg_prec,
            'feature_importance': feature_importance
        }

        all_models[name] = model
        all_predictions[name] = prediction
        all_probabilities[name] = probabilities

        if accuracy > best_accuracy:
            best_accuracy = accuracy
            best_model = model
            best_prediction = prediction

    print("\n" + "="*70)
    print("Training Completed")
    print("="*70)

    print("Best Model :", best_model.__class__.__name__)
    print("Accuracy   :", round(best_accuracy*100,2), "%")

    # Save all models
    for name, model in all_models.items():
        safe_name = name.lower().replace(" ", "_")
        joblib.dump(model, f"model/{safe_name}_model.pkl")

    # Save detailed results
    import json
    with open("model/evaluation_results.json", "w") as f:
        # Convert numpy arrays to lists for JSON serialization
        serializable_results = {}
        for name, metrics in detailed_results.items():
            serializable_results[name] = {
                'accuracy': float(metrics['accuracy']),
                'precision': float(metrics['precision']),
                'recall': float(metrics['recall']),
                'f1': float(metrics['f1']),
                'cv_score': float(metrics['cv_score']),
                'confusion_matrix': metrics['confusion_matrix'].tolist(),
                'roc_auc': float(metrics['roc_auc']) if metrics['roc_auc'] else None,
                'fpr': metrics['fpr'].tolist() if metrics['fpr'] is not None else None,
                'tpr': metrics['tpr'].tolist() if metrics['tpr'] is not None else None,
                'precision_curve': metrics['precision_curve'].tolist() if metrics['precision_curve'] is not None else None,
                'recall_curve': metrics['recall_curve'].tolist() if metrics['recall_curve'] is not None else None,
                'avg_precision': float(metrics['avg_precision']) if metrics['avg_precision'] else None,
                'feature_importance': metrics['feature_importance'].tolist() if metrics['feature_importance'] is not None else None
            }
        json.dump(serializable_results, f, indent=2)

    # Save summary CSV
    result_df = pd.DataFrame({
        "Model": results.keys(),
        "Accuracy": [v*100 for v in results.values()],
        "Precision": [detailed_results[k]['precision']*100 for k in results.keys()],
        "Recall": [detailed_results[k]['recall']*100 for k in results.keys()],
        "F1 Score": [detailed_results[k]['f1']*100 for k in results.keys()],
        "ROC-AUC": [detailed_results[k]['roc_auc']*100 if detailed_results[k]['roc_auc'] else None for k in results.keys()]
    })

    result_df.to_csv("graphs/model_results.csv", index=False)

    return (
        best_model,
        best_prediction,
        results,
        detailed_results,
        all_models,
        all_predictions,
        all_probabilities
    )