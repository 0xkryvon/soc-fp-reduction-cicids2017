# SOC False Positive Reduction — ML vs Rule-Based Detection (CICIDS2017)

ENAGEO 2CS internship project. Comparative study of Machine Learning vs rule-based detection for reducing false positives in a SOC, with a prototype SIEM dashboard integration (Kibana) on the CICIDS2017 dataset.

## Structure

- `data/raw/` — original CICIDS2017 CSVs (gitignored, download separately)
- `data/processed/` — cleaned/engineered datasets
- `notebooks/` — EDA, preprocessing, modeling, evaluation (numbered in order)
- `src/preprocessing.py` — data cleaning/feature engineering
- `src/rules_baseline.py` — rule-based detection baseline
- `src/models/supervised.py` — Random Forest / XGBoost classification
- `src/models/unsupervised.py` — Isolation Forest / AutoEncoder anomaly detection
- `dashboard/` — docker-compose for Elasticsearch + Kibana
- `reports/` — final rapport and supporting material

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Dataset

Download CICIDS2017 from the Canadian Institute for Cybersecurity and place the CSVs in `data/raw/`. Not included in this repo due to size.

## Pipeline

1. `01_eda.ipynb` — explore class distribution, attack types, feature stats
2. `02_preprocessing.ipynb` — cleaning, encoding, imbalance handling
3. `03_supervised_models.ipynb` — Random Forest, XGBoost training/tuning
4. `04_unsupervised_anomaly.ipynb` — Isolation Forest (+ optional AutoEncoder)
5. `05_evaluation_comparison.ipynb` — ML vs rules baseline, ROC/F1/FP rate
6. `src/export_to_kibana.py` — bulk-index predictions for dashboard demo

## Dashboard

```bash
cd dashboard
docker-compose up -d
```

## Evaluate an external dataset

The saved binary classifiers can score a CSV of network flows using the same
numeric features used during training. The evaluator checks required feature
names, rejects missing/nonnumeric/infinite feature values, and writes both a
prediction CSV and a JSON report.

```bash
# Labelled CSV: reserve 30% for threshold calibration and evaluate on the rest
python -m src.evaluate_external /path/to/flows.csv --label-column Label \
  --model rf_bin --output-prefix reports/external/rf

# Unlabelled CSV: produce scores and predictions (no performance metrics)
python -m src.evaluate_external /path/to/flows.csv --model xgb_bin \
  --output-prefix reports/external/xgb
```

The label mapping treats `BENIGN`, `normal`, `0`, and `false` as benign; other
values (such as CICIDS2017 attack names) are treated as attacks. For labelled
evaluation, the threshold is calibrated on a stratified subset and metrics are
reported on the separate held-out subset. Keep that split intact when reporting
results. The default calibration target is 5% FPR; it is an empirical target
for the calibration sample, not a guarantee on future traffic. Use a
representative labelled calibration sample from the new environment.

When the saved training split is available, the JSON report also includes a
per-feature standardized mean-shift summary against CICIDS2017 training data.
Large shifts can indicate dataset mismatch, but this summary does not predict
accuracy. Review labels, feature definitions, and collection conditions before
interpreting model metrics. Outputs default to `data/processed/` and can be
changed with `--output-prefix`.
