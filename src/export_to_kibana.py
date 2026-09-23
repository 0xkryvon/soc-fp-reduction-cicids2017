"""
Export model predictions to Elasticsearch for visualization in Kibana.

Per the stage brief's Phase 4 (Integration & Restitution): this is a batch
export, not a real-time pipeline. Predictions from the test set are indexed
once so Kibana can build a static dashboard demonstrating detected alerts.
"""
from datetime import datetime, timezone

import pandas as pd
from elasticsearch import Elasticsearch, helpers


def get_client(host: str = "http://localhost:9200") -> Elasticsearch:
    """Connect to the local Elasticsearch instance (see dashboard/docker-compose.yml)."""
    return Elasticsearch(host)


def _row_to_doc(row: dict, index_name: str, timestamp: str) -> dict:
    return {
        "_index": index_name,
        "_source": {
            **row,
            "@timestamp": timestamp,
        },
    }


def bulk_index_predictions(
    results_df: pd.DataFrame,
    index_name: str = "soc-alerts-demo",
    es_host: str = "http://localhost:9200",
    chunk_size: int = 5000,
) -> dict:
    """
    Bulk-index a predictions DataFrame into Elasticsearch.

    Expects columns like: true_label, rf_pred, xgb_pred, iso_pred.
    Adds a shared @timestamp per run so Kibana can build a time-based view
    even though this is a one-off batch export rather than a live stream.
    """
    es = get_client(es_host)
    timestamp = datetime.now(timezone.utc).isoformat()

    records = results_df.to_dict(orient="records")
    actions = (_row_to_doc(row, index_name, timestamp) for row in records)

    success, errors = helpers.bulk(es, actions, chunk_size=chunk_size, raise_on_error=False)

    print(f"Indexed {success} documents into '{index_name}'")
    if errors:
        print(f"{len(errors)} documents failed to index")

    return {"success": success, "errors": errors}
