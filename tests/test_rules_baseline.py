import numpy as np

from src.rules_baseline import fit_rule_thresholds, apply_rules, rule_scores


def make_data():
    # 4 features, last one is the only one referenced by rules in this test
    feature_names = ["A", "B", "Flow Bytes/s", "Flow Packets/s"]
    rng = np.random.default_rng(42)

    # Benign traffic: low values on the rule features
    X_benign = rng.normal(loc=0, scale=1, size=(100, 4))
    y_benign = np.zeros(100, dtype=int)

    # Attack traffic: much higher values on the rule features
    X_attack = rng.normal(loc=0, scale=1, size=(20, 4))
    X_attack[:, 2] += 50  # Flow Bytes/s spike
    X_attack[:, 3] += 50  # Flow Packets/s spike
    y_attack = np.ones(20, dtype=int)

    X = np.vstack([X_benign, X_attack])
    y = np.concatenate([y_benign, y_attack])
    return X, y, feature_names


def test_fit_rule_thresholds_uses_only_benign_rows():
    X, y, feature_names = make_data()
    thresholds = fit_rule_thresholds(
        X, y, feature_names, rule_features=["Flow Bytes/s"], percentile=95
    )
    idx, threshold = thresholds["Flow Bytes/s"]
    # threshold should reflect benign distribution (~N(0,1)), not the attack spike
    assert threshold < 10


def test_fit_rule_thresholds_skips_unknown_feature():
    X, y, feature_names = make_data()
    thresholds = fit_rule_thresholds(
        X, y, feature_names, rule_features=["Nonexistent Feature"], percentile=95
    )
    assert thresholds == {}


def test_apply_rules_flags_attack_spikes():
    X, y, feature_names = make_data()
    thresholds = fit_rule_thresholds(
        X, y, feature_names, rule_features=["Flow Bytes/s", "Flow Packets/s"], percentile=95
    )
    predictions = apply_rules(X, thresholds)

    # Most of the attack rows (last 20) should be flagged
    attack_predictions = predictions[100:]
    assert attack_predictions.sum() >= 15

    # Most benign rows should NOT be flagged (thresholds are 95th percentile,
    # so ~5% false positive rate on benign data is expected by design)
    benign_predictions = predictions[:100]
    assert benign_predictions.sum() < 20


def test_apply_rules_returns_binary_array():
    X, y, feature_names = make_data()
    thresholds = fit_rule_thresholds(X, y, feature_names, rule_features=["Flow Bytes/s"])
    predictions = apply_rules(X, thresholds)
    assert set(np.unique(predictions)).issubset({0, 1})
    assert predictions.shape[0] == X.shape[0]


def test_rule_scores_rank_attack_spikes_above_benign():
    X, y, feature_names = make_data()
    thresholds = fit_rule_thresholds(X, y, feature_names, rule_features=["Flow Bytes/s"])
    scores = rule_scores(X, thresholds)
    assert scores.shape == (X.shape[0],)
    assert scores[100:].min() > scores[:100].max()
