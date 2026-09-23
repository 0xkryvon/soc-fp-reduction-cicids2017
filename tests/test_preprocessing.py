import numpy as np
import pandas as pd
import pytest

from src.preprocessing import (
    clean, binary_labels, bucket_rare_classes, multiclass_labels, feature_matrix, split_indices,
)


def make_df():
    return pd.DataFrame({
        "Flow Duration": [100, -1, 200, 300, np.inf],
        "Feature A": [1.0, 2.0, np.nan, 4.0, 5.0],
        "Label": ["BENIGN", "DDoS", "BENIGN", "RareAttack", "DDoS"],
    })


def test_clean_drops_negative_flow_duration():
    df = make_df()
    result = clean(df)
    assert (result["Flow Duration"] >= 0).all()


def test_clean_drops_nan_and_inf():
    df = make_df()
    result = clean(df)
    assert not result.isin([np.inf, -np.inf]).any().any()
    assert not result.isna().any().any()


def test_clean_drops_duplicates():
    df = pd.DataFrame({
        "Flow Duration": [100, 100],
        "Feature A": [1.0, 1.0],
        "Label": ["BENIGN", "BENIGN"],
    })
    result = clean(df)
    assert len(result) == 1


def test_binary_labels_maps_benign_to_zero():
    df = pd.DataFrame({"Label": ["BENIGN", "DDoS", "BENIGN", "PortScan"]})
    labels = binary_labels(df)
    assert list(labels) == [0, 1, 0, 1]


def test_bucket_rare_classes_collapses_below_threshold():
    df = pd.DataFrame({
        "Label": ["BENIGN"] * 10 + ["DDoS"] * 10 + ["Heartbleed"] * 2
    })
    bucketed = bucket_rare_classes(df, min_count=5, other_label="Other/Rare Attack")
    assert "Heartbleed" not in bucketed.values
    assert "Other/Rare Attack" in bucketed.values
    assert (bucketed == "Other/Rare Attack").sum() == 2


def test_bucket_rare_classes_never_buckets_benign():
    df = pd.DataFrame({"Label": ["BENIGN"] * 2 + ["DDoS"] * 10})
    bucketed = bucket_rare_classes(df, min_count=5)
    assert "BENIGN" in bucketed.values
    assert (bucketed == "BENIGN").sum() == 2


def test_multiclass_labels_matches_bucket_rare_classes():
    df = pd.DataFrame({
        "Label": ["BENIGN"] * 10 + ["DDoS"] * 10 + ["Infiltration"] * 1
    })
    result = multiclass_labels(df, min_count=5)
    expected = bucket_rare_classes(df, min_count=5)
    assert list(result) == list(expected)


def test_feature_matrix_excludes_labels_and_destination_port():
    df = pd.DataFrame({
        "Label": ["BENIGN", "DDoS"], "label_binary": [0, 1],
        "label_multiclass": ["BENIGN", "DDoS"], "Destination Port": [80, 80],
        "Flow Duration": [1, 2],
    })
    result = feature_matrix(df)
    assert result.columns.tolist() == ["Flow Duration"]


def test_split_indices_partitions_rows_without_overlap():
    y = pd.Series([0] * 80 + [1] * 20)
    train, validation, test = split_indices(y, test_size=0.2, validation_size=0.1)
    assert len(train) == 70
    assert len(validation) == 10
    assert len(test) == 20
    assert len(set(train) | set(validation) | set(test)) == len(y)
    assert not set(train) & set(validation)
    assert not set(train) & set(test)
    assert not set(validation) & set(test)
