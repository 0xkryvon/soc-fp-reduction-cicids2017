"""
Preprocessing utilities for CICIDS2017.

CICIDS2017 CSVs are known to have:
- inconsistent column name whitespace (e.g. " Label" vs "Label")
- infinite / NaN values in some flow features
- highly imbalanced classes (benign >> attack types)
"""
import glob
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split


# A port can be a useful feature in a deployed flow detector, but CICIDS2017
# attack scenarios are strongly tied to a few destination ports.  Excluding it
# gives a less scenario-specific comparison and matches the project notebook's
# documented feature policy.
DEFAULT_EXCLUDED_FEATURES = ["Label", "label_binary", "label_multiclass", "Destination Port"]


def load_raw(raw_dir: str = "data/raw") -> pd.DataFrame:
    files = glob.glob(f"{raw_dir}/*.csv")
    if not files:
        raise FileNotFoundError(f"No CSVs found in {raw_dir}. Download CICIDS2017 first.")
    dfs = [pd.read_csv(f) for f in files]
    df = pd.concat(dfs, ignore_index=True)
    df.columns = df.columns.str.strip()
    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.replace([np.inf, -np.inf], np.nan)
    df = df.dropna()
    df = df.drop_duplicates()

    # Flow Duration of -1 is a known malformed-row artifact in CICIDS2017
    # (durations cannot be negative). Drop rather than clip, since these
    # rows tend to have other invalid derived fields too (rates, IATs).
    if "Flow Duration" in df.columns:
        before = len(df)
        df = df[df["Flow Duration"] >= 0]
        dropped = before - len(df)
        if dropped:
            print(f"Dropped {dropped} rows with negative Flow Duration")

    return df


def binary_labels(df: pd.DataFrame, label_col: str = "Label") -> pd.Series:
    """Map multi-class attack labels to BENIGN vs ATTACK for the FP-reduction framing."""
    return (df[label_col] != "BENIGN").astype(int)


def bucket_rare_classes(
    df: pd.DataFrame,
    label_col: str = "Label",
    min_count: int = 500,
    other_label: str = "Other/Rare Attack",
) -> pd.Series:
    """
    Collapse attack classes with fewer than `min_count` samples into a single
    'Other/Rare Attack' bucket for multi-class training.

    Rationale: classes like Heartbleed (11), Web Attack - SQL Injection (21),
    and Infiltration (36) are too small for a reliable train/test split or
    meaningful per-class evaluation. They are better left to the unsupervised
    anomaly-detection track (Isolation Forest) than forced into supervised
    multi-class classification. BENIGN is never bucketed regardless of
    min_count.
    """
    counts = df[label_col].value_counts()
    rare = counts[counts < min_count].index
    rare = [c for c in rare if c != "BENIGN"]
    return df[label_col].where(~df[label_col].isin(rare), other_label)


def multiclass_labels(
    df: pd.DataFrame, label_col: str = "Label", min_count: int = 500
) -> pd.Series:
    """Convenience wrapper: rare-class-bucketed labels for the multi-class track."""
    return bucket_rare_classes(df, label_col=label_col, min_count=min_count)


def feature_matrix(
    df: pd.DataFrame, excluded_features: list[str] | None = None
) -> pd.DataFrame:
    """Return numeric detection features under the documented feature policy."""
    excluded = DEFAULT_EXCLUDED_FEATURES if excluded_features is None else excluded_features
    missing = set(excluded).difference(df.columns)
    # Label-derived columns are optional while this helper is also useful in EDA.
    missing.difference_update({"label_binary", "label_multiclass"})
    if missing:
        raise KeyError(f"Expected columns missing from data: {sorted(missing)}")
    X = df.drop(columns=[name for name in excluded if name in df.columns])
    non_numeric = X.select_dtypes(exclude=np.number).columns.tolist()
    if non_numeric:
        raise ValueError(f"Non-numeric feature columns remain: {non_numeric}")
    return X


def split_indices(
    stratify_labels: pd.Series,
    test_size: float = 0.2,
    validation_size: float = 0.1,
    random_state: int = 42,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Create one stratified train/validation/test partition for every target.

    Splitting indices once prevents a subtle but serious misalignment caused by
    independently splitting binary and multiclass labels.
    """
    if not 0 < test_size < 1 or not 0 < validation_size < 1 - test_size:
        raise ValueError("test_size and validation_size must be positive and sum to less than 1")
    indices = np.arange(len(stratify_labels))
    train_val_idx, test_idx = train_test_split(
        indices, test_size=test_size, stratify=stratify_labels, random_state=random_state
    )
    validation_fraction = validation_size / (1 - test_size)
    train_idx, validation_idx = train_test_split(
        train_val_idx,
        test_size=validation_fraction,
        stratify=stratify_labels.iloc[train_val_idx],
        random_state=random_state,
    )
    return train_idx, validation_idx, test_idx
