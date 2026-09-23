"""Leakage-aware evaluation helpers shared by the comparison notebook."""
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support, roc_auc_score


def binary_metrics(y_true, y_pred, scores=None) -> dict:
    """Return comparable alert-triage metrics, including raw alert counts."""
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    precision, recall, f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="binary", zero_division=0
    )
    metrics = {
        "TN": int(tn), "FP": int(fp), "FN": int(fn), "TP": int(tp),
        "FPR": fp / (fp + tn) if fp + tn else 0.0,
        "Precision": precision, "Recall": recall, "F1": f1,
        "Alerts": int(np.asarray(y_pred).sum()),
    }
    if scores is not None and len(np.unique(y_true)) == 2:
        metrics["ROC-AUC"] = roc_auc_score(y_true, scores)
    return metrics


def threshold_for_target_fpr(scores, y_validation, target_fpr=0.05) -> float:
    """Choose a high-is-suspicious score cutoff using only benign validation rows."""
    if not 0 < target_fpr < 1:
        raise ValueError("target_fpr must be between 0 and 1")
    scores = np.asarray(scores)
    benign_scores = scores[np.asarray(y_validation) == 0]
    if not len(benign_scores):
        raise ValueError("Validation data must contain benign observations")
    return float(np.quantile(benign_scores, 1 - target_fpr))


def predictions_at_threshold(scores, threshold) -> np.ndarray:
    """Return binary alerts for a high-is-suspicious score vector."""
    return (np.asarray(scores) >= threshold).astype(int)


def comparison_table(predictions: dict, y_true) -> pd.DataFrame:
    """Build a single reproducible metrics table from {name: (pred, score)}."""
    rows = []
    for name, (pred, score) in predictions.items():
        rows.append({"Model": name, **binary_metrics(y_true, pred, score)})
    return pd.DataFrame(rows).sort_values("FPR").reset_index(drop=True)
