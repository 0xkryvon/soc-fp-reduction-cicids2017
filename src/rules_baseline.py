"""
Simple threshold-based rule detector for CICIDS2017 flow features.

Baseline comparator against ML models (per the stage brief: 'Suricata ou
regles seuils simples'). Rules operate on a small set of interpretable
flow-level features known to be strong indicators of DoS/DDoS/scan traffic:
flow rate, packet rate, and SYN flag volume.

Thresholds are learned from benign-only training data (Nth percentile),
not hardcoded, so they adapt to this dataset's actual traffic profile.
This mirrors how a real SOC would calibrate simple threshold rules against
a baseline of known-normal traffic before deployment.

Works directly on scaled data (X_train_scaled / X_test_scaled from
02_preprocessing.ipynb): StandardScaler applies a per-feature linear
transform, so percentile-based thresholds are unaffected by scaling.
"""
import numpy as np

# Features most associated with flooding/scanning behavior in CICIDS2017.
# Adjust this list if your feature set differs after constant-column dropping.
DEFAULT_RULE_FEATURES = [
    "Flow Bytes/s",
    "Flow Packets/s",
    "SYN Flag Count",
    "Fwd Packets/s",
]


def fit_rule_thresholds(X_train, y_train, feature_names, rule_features=None, percentile=95):
    """
    Learn a per-feature threshold from benign-only training rows.

    Returns a dict: {feature_name: (column_index, threshold_value)}
    """
    if rule_features is None:
        rule_features = DEFAULT_RULE_FEATURES

    benign_mask = y_train == 0
    X_benign = X_train[benign_mask]

    thresholds = {}
    for feat in rule_features:
        if feat not in feature_names:
            print(f"Warning: '{feat}' not in feature_names, skipping")
            continue
        idx = feature_names.index(feat)
        thresholds[feat] = (idx, np.percentile(X_benign[:, idx], percentile))

    return thresholds


def apply_rules(X, thresholds):
    """
    Flag a row as an attack (1) if ANY monitored feature exceeds its
    learned threshold. Returns a binary array matching y_test_bin's convention.
    """
    n_rows = X.shape[0]
    flags = np.zeros(n_rows, dtype=int)

    for feat, (idx, threshold) in thresholds.items():
        flags |= (X[:, idx] > threshold).astype(int)

    return flags


def rule_scores(X, thresholds):
    """Continuous rule severity: largest normalized excess above a rule threshold.

    This makes the rules baseline usable in ROC/PR plots without changing its
    default binary alerting behavior (a score above zero is an alert).
    """
    if not thresholds:
        return np.zeros(X.shape[0], dtype=float)
    excesses = []
    for _, (idx, threshold) in thresholds.items():
        scale = max(abs(threshold), np.finfo(float).eps)
        excesses.append((X[:, idx] - threshold) / scale)
    return np.max(np.vstack(excesses), axis=0)
