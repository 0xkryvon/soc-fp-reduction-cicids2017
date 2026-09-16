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
