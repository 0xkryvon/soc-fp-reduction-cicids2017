"""Evaluate saved CICIDS2017 classifiers on an external flow CSV.

Examples:
  python -m src.evaluate_external traffic.csv --label-column Label
  python -m src.evaluate_external traffic.csv --model xgb_bin
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from src.evaluation import binary_metrics, predictions_at_threshold, threshold_for_target_fpr


def _read_csv(path: str | Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    frame.columns = frame.columns.astype(str).str.strip()
    if frame.columns.duplicated().any():
        repeated = frame.columns[frame.columns.duplicated()].tolist()
        raise ValueError(f"Duplicate column names after trimming whitespace: {repeated}")
    return frame


def _model_features(model) -> list[str]:
    names = getattr(model, "feature_names_in_", None)
    if names is None:
        raise ValueError("Saved model has no feature_names_in_; cannot safely validate its input schema")
    return list(names)


def _feature_frame(frame: pd.DataFrame, features: list[str]) -> pd.DataFrame:
    missing = [name for name in features if name not in frame.columns]
    if missing:
        raise ValueError(f"Missing {len(missing)} required model feature(s): {missing}")
    X = frame.loc[:, features].apply(pd.to_numeric, errors="coerce")
    invalid = X.isna().any()
    if invalid.any():
        raise ValueError(f"Missing or nonnumeric values in features: {invalid[invalid].index.tolist()}")
    if not np.isfinite(X.to_numpy(dtype=float)).all():
        raise ValueError("Feature data contains infinite values")
    return X


def _binary_truth(labels: pd.Series) -> np.ndarray:
    normalized = labels.astype(str).str.strip().str.casefold()
    benign = normalized.isin({"benign", "normal", "0", "false"})
    attack = normalized.isin({"attack", "malicious", "1", "true"})
    unknown = ~(benign | attack)
    if unknown.any():
        # CICIDS-style labels: every label except BENIGN is an attack.
        return (~normalized.eq("benign")).astype(int).to_numpy()
    return attack.astype(int).to_numpy()


def _shift_summary(X: pd.DataFrame, reference: pd.DataFrame) -> dict:
    """Report standardized mean shifts against reference features."""
    result = {}
    for col in X.columns:
        ref = pd.to_numeric(reference[col], errors="coerce").replace([np.inf, -np.inf], np.nan).dropna()
        new = X[col]
        if ref.empty:
            continue
        scale = float(ref.std())
        delta = abs(float(new.mean()) - float(ref.mean())) / scale if scale > 0 else None
        result[col] = delta
    finite = [v for v in result.values() if v is not None and np.isfinite(v)]
    return {
        "features_compared": len(result),
        "median_absolute_standardized_mean_shift": float(np.median(finite)) if finite else None,
        "features_over_1_sd": sum(v is not None and v > 1 for v in result.values()),
        "per_feature": result,
    }


def evaluate(
    input_csv: str | Path,
    model_path: str | Path = "data/processed/supervised_models.pkl",
    model_name: str = "rf_bin",
    label_column: str | None = None,
    target_fpr: float = 0.05,
    calibration_fraction: float = 0.3,
    reference_split: str | Path | None = "data/processed/train_test_split.pkl",
    output_prefix: str | Path = "data/processed/external_evaluation",
) -> dict:
    frame = _read_csv(input_csv)
    models = joblib.load(model_path)
    if model_name not in models:
        raise ValueError(f"Model {model_name!r} not found; available: {sorted(models)}")
    model = models[model_name]
    features = _model_features(model)
    X = _feature_frame(frame, features)
    scores = model.predict_proba(X)[:, 1]

    report: dict = {
        "input": str(input_csv), "model": model_name, "rows": len(frame),
        "feature_count": len(features), "target_fpr": target_fpr,
    }
    predictions = (scores >= 0.5).astype(int)
    if label_column:
        if label_column not in frame:
            raise ValueError(f"Label column {label_column!r} not found")
        y = _binary_truth(frame[label_column])
        if len(np.unique(y)) != 2:
            raise ValueError("Labelled evaluation requires both benign and attack examples")
        cal_idx, test_idx = train_test_split(
            np.arange(len(y)), test_size=1 - calibration_fraction,
            random_state=42, stratify=y,
        )
        threshold = threshold_for_target_fpr(scores[cal_idx], y[cal_idx], target_fpr)
        predictions = predictions_at_threshold(scores, threshold)
        report.update({
            "calibration_rows": len(cal_idx), "evaluation_rows": len(test_idx),
            "threshold": threshold,
            "calibration_metrics": binary_metrics(y[cal_idx], predictions[cal_idx], scores[cal_idx]),
            "evaluation_metrics": binary_metrics(y[test_idx], predictions[test_idx], scores[test_idx]),
            "threshold_note": "Threshold calibrated on calibration subset; metrics reported separately on held-out subset.",
        })
    else:
        report["threshold"] = 0.5
        report["note"] = "No labels supplied; metrics and threshold calibration are unavailable."

    if reference_split and Path(reference_split).exists():
        reference = joblib.load(reference_split)
        ref_X = reference.get("X_train") if isinstance(reference, dict) else None
        if ref_X is not None and all(c in ref_X.columns for c in features):
            report["feature_shift"] = _shift_summary(X, ref_X.loc[:, features])

    frame = frame.copy()
    frame["model_score"] = scores
    frame["predicted_attack"] = predictions
    prefix = Path(output_prefix)
    prefix.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(prefix.with_name(prefix.name + "_predictions.csv"), index=False)
    prefix.with_name(prefix.name + "_report.json").write_text(json.dumps(report, indent=2, allow_nan=False))
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_csv")
    parser.add_argument("--model-path", default="data/processed/supervised_models.pkl")
    parser.add_argument("--model", choices=["rf_bin", "xgb_bin"], default="rf_bin")
    parser.add_argument("--label-column", help="Ground-truth column; omit to score without metrics")
    parser.add_argument("--target-fpr", type=float, default=0.05)
    parser.add_argument("--calibration-fraction", type=float, default=0.3)
    parser.add_argument("--reference-split", default="data/processed/train_test_split.pkl")
    parser.add_argument("--output-prefix", default="data/processed/external_evaluation")
    args = parser.parse_args()
    report = evaluate(args.input_csv, args.model_path, args.model, args.label_column,
                      args.target_fpr, args.calibration_fraction, args.reference_split,
                      args.output_prefix)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
