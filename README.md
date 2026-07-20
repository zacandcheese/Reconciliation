# Reconciliation Pipeline

Local dev stack: a native WSL Postgres instance, an Airflow container that moves/transforms data between two databases on it, and a FastAPI container that serves the processed result.

## Architecture

- **Postgres** — runs natively in WSL (not containerized), one instance, three databases:
  - `recon_source` — input data
  - `recon_processed` — output of the Airflow DAG, read by the webserver
  - `airflow_meta` — Airflow's own internal metadata (required by Airflow 3's `LocalExecutor`)
- **Container A — Airflow 3.3.0** (`docker-compose.yml` service `airflow`) — runs the `simple_recon` DAG (`airflow/dags/simple_recon_dag.py`): reads `raw_transactions` from `recon_source`, stamps `processed_at`, writes `processed_transactions` into `recon_processed`. UI at `localhost:8080`.
- **Container B — FastAPI webserver** (`docker-compose.yml` service `webserver`) — exposes `GET /records` (all rows from `processed_transactions`) and `GET /health`. Runs at `localhost:8001`.
- Both containers reach the host Postgres via `host.docker.internal`.

## What to run

Full step-by-step (including the exact Postgres install/config commands) is in [`config.md`](config.md). Short version, once Postgres is installed and Docker Desktop's WSL integration is enabled:

```bash
cp .env.example .env   # fill in real values — see "What's omitted" below
docker compose up --build
```

Then in the Airflow UI (`localhost:8080`, login `admin`/`admin`), trigger the `simple_recon` DAG, and check `curl localhost:8001/records`.

## What's omitted (not in this repo)

- **`.env`** — gitignored. Holds `POSTGRES_PASSWORD` and `AIRFLOW_JWT_SECRET`; only `.env.example` (placeholder values) is committed.
- **Real transaction data** — the repo only seeds `raw_transactions` with 3 sample rows (`db/init.sql`) for testing the pipeline end-to-end. No production/customer data is or should ever be committed here — `.gitignore` blocks `*.csv`, `*.parquet`, `*.xlsx`, `/data/`, `/exports/` as a backstop, but don't rely on that alone: never `git add` a real export.
- **Match/reconciliation logic** — the DAG currently just copies + timestamps rows. The actual matching-between-datasets logic (per the original project scope) isn't built yet.
- **Production auth** — Airflow's Simple Auth Manager (`admin`/`admin`) is dev-only and stores passwords in plaintext in the container. Not suitable beyond a local machine.
- **TLS / reverse proxy** — the webserver is plain HTTP on localhost only; nothing here is meant to be exposed beyond this machine as-is.

## Questions / access

For the real `.env` values, the source data feed, or anything about the matching logic not yet documented here, reach out to howdyranger12@gmail.com.
