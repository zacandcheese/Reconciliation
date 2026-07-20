import os

import psycopg2
import psycopg2.extras
from fastapi import FastAPI

app = FastAPI(title="Reconciliation Webserver")


def get_conn():
    return psycopg2.connect(
        host=os.environ["RECON_PG_HOST"],
        port=os.environ.get("RECON_PG_PORT", "5432"),
        user=os.environ["RECON_PG_USER"],
        password=os.environ["RECON_PG_PASSWORD"],
        dbname=os.environ["RECON_PROCESSED_DB"],
    )


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/records")
def records():
    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute("SELECT * FROM processed_transactions ORDER BY id")
            rows = cur.fetchall()
        return {"count": len(rows), "records": rows}
    finally:
        conn.close()
