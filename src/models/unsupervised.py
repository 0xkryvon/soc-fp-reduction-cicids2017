"""
Unsupervised anomaly detection for SOC alert triage (CICIDS2017).
Wraps Isolation Forest training/scoring used in 04_unsupervised_anomaly.ipynb.
"""
import numpy as np
from sklearn.ensemble import IsolationForest


def train_isolation_forest(X_train_benign, n_estimators=200, contamination="auto", random_state=42):
    """
    Train on benign-only flows.  The operating threshold is selected later on
    a validation set, rather than encoding the test-set attack prevalence in
    ``contamination``.
    """
    model = IsolationForest(
        n_estimators=n_estimators,
        contamination=contamination,
        random_state=random_state,
        n_jobs=-1
    )
    model.fit(X_train_benign)
    return model


def predict_anomalies(model, X):
    """Convert IsolationForest's {1: normal, -1: anomaly} to {0: benign, 1: attack}."""
    raw_pred = model.predict(X)
    return np.where(raw_pred == -1, 1, 0)


def anomaly_scores(model, X):
    """Continuous anomaly score, higher = more anomalous (for ROC-AUC)."""
    return -model.decision_function(X)


def anomaly_threshold(benign_validation_scores, target_fpr=0.05):
    """Choose a score cutoff producing approximately ``target_fpr`` on benign validation data."""
    if not 0 < target_fpr < 1:
        raise ValueError("target_fpr must be between 0 and 1")
    return float(np.quantile(benign_validation_scores, 1 - target_fpr))


def predict_from_scores(scores, threshold):
    """Map anomaly scores to 0/1 predictions using a validation-calibrated cutoff."""
    return (np.asarray(scores) >= threshold).astype(int)
