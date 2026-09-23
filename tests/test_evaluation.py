import numpy as np

from src.evaluation import binary_metrics, predictions_at_threshold, threshold_for_target_fpr
from src.models.unsupervised import anomaly_threshold, predict_from_scores


def test_binary_metrics_has_alert_counts_and_rates():
    metrics = binary_metrics([0, 0, 1, 1], [0, 1, 0, 1], [0.1, 0.8, 0.2, 0.9])
    assert metrics["TN"] == metrics["FP"] == metrics["FN"] == metrics["TP"] == 1
    assert metrics["FPR"] == 0.5
    assert metrics["Alerts"] == 2
    assert metrics["ROC-AUC"] == 0.75


def test_target_fpr_threshold_uses_benign_validation_scores_only():
    scores = np.array([0.1, 0.2, 0.3, 0.4, 100.0])
    labels = np.array([0, 0, 0, 0, 1])
    threshold = threshold_for_target_fpr(scores, labels, target_fpr=0.25)
    assert threshold == 0.325
    assert predictions_at_threshold(scores, threshold).tolist() == [0, 0, 0, 1, 1]


def test_unsupervised_threshold_helpers():
    threshold = anomaly_threshold(np.array([0.1, 0.2, 0.3, 0.4]), target_fpr=0.25)
    assert threshold == 0.325
    assert predict_from_scores(np.array([0.2, 0.4]), threshold).tolist() == [0, 1]
