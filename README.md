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
