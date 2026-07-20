import os
from datetime import datetime

import pandas as pd
from airflow.decorators import dag, task
from sqlalchemy import create_engine


def _engine(dbname: str):
    user = os.environ["RECON_PG_USER"]
    password = os.environ["RECON_PG_PASSWORD"]
    host = os.environ["RECON_PG_HOST"]
    port = os.environ.get("RECON_PG_PORT", "5432")
    return create_engine(f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{dbname}")


@dag(schedule=None, start_date=datetime(2026, 1, 1), catchup=False, tags=["reconciliation"])
def simple_recon():
    @task
    def extract_transform_load():
        source_engine = _engine(os.environ["RECON_SOURCE_DB"])
        processed_engine = _engine(os.environ["RECON_PROCESSED_DB"])

        df = pd.read_sql("SELECT * FROM raw_transactions", source_engine)
        df["processed_at"] = pd.Timestamp.utcnow()

        df.to_sql("processed_transactions", processed_engine, if_exists="replace", index=False)

    extract_transform_load()


simple_recon()
