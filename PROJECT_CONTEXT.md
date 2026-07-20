# Project Context

## Original request

> Okay this project is relatively simple.
> For now we are just going to get the simpliest thing running. But let's make sure we are doing things in the right environment (wsl or windows).
> 0. Store the data in a local postgres table. So we will be connecting to it.
> 1. Docker container A (this will host an airflow instance) Connects to the local postgres table and outputs the transformed data into a different local postgres db. Also will handle the stored jobs to find matches between data etc. Will touch on this later.
> 2. Docker container B (this will host an easy webserver) so it might need gunicorn or a reverse proxy nginx etc. But it will take requests. And you can see the data in that processed db.
>
> I'm sure you have many questions, ask away first

## Summary

**Environment findings (before any decisions):**
- Running in WSL2 (`LAPTOP-IIIU80NB`, kernel 6.6.87.2-microsoft-standard-WSL2).
- Docker Desktop is installed on Windows but its WSL integration was **not enabled** for this distro — `docker` was not on the WSL PATH.
- No Postgres was running anywhere detectable (not apt-installed, not a Windows service, no listening process).
- The existing project lived under `/mnt/c/Users/zacan/Documents/Reconciliation/...` (a Windows path mounted into WSL, not a WSL-native path, not a git repo).
- Existing prior work: pandas/Dask-based reconciliation notebooks (`Programming/Data/*.ipynb`), an ETL script (`copilot.py`), and an empty `visa_recon_dashboard/` folder (Windows-built venv, no app code).

**Decisions made (via clarifying questions):**
1. **Docker access**: enable Docker Desktop's WSL integration for this distro (rather than driving docker from PowerShell/CMD).
2. **Project location**: move the new docker-compose project to a WSL-native path — `~/projects/reconciliation` — instead of building under `/mnt/c/...`, to avoid bind-mount performance/permission issues.
3. **Source Postgres**: it doesn't exist yet. Decision: install Postgres **natively in WSL** (not as a third container), matching the original description of container A connecting to a "local" postgres. Single Postgres instance, two databases: `recon_source` (input) and `recon_processed` (output that container B reads).
4. **Container B stack**: FastAPI + Uvicorn (simplest option for exposing the processed data as JSON; gunicorn/nginx or Django were the alternatives, not chosen).

**What was built** (`~/projects/reconciliation/`):
```
docker-compose.yml                   # services: airflow (container A), webserver (container B)
.env.example                         # POSTGRES_USER / PASSWORD / SOURCE_DB / PROCESSED_DB
.gitignore
db/init.sql                          # creates + seeds raw_transactions in recon_source
airflow/dags/simple_recon_dag.py     # single task: read raw_transactions -> stamp processed_at -> write processed_transactions
webserver/Dockerfile
webserver/requirements.txt           # fastapi, uvicorn, psycopg2-binary
webserver/app/main.py                # GET /health, GET /records
```

- Airflow (container A) runs in `standalone` mode with SequentialExecutor and a **SQLite** backend for Airflow's own internal metadata (fine for single-node dev; separate from the recon data itself).
- Both containers reach the native WSL Postgres via `host.docker.internal` (an `extra_hosts: host.docker.internal:host-gateway` entry is included for portability, though Docker Desktop's WSL2 backend resolves this by default anyway).
- The DAG (`simple_recon`) has no schedule (manual trigger) and does the minimal ETL: `SELECT * FROM raw_transactions` → add `processed_at` → `to_sql` into `processed_transactions` (replacing the table each run).
- The webserver exposes `GET /records` (all rows from `processed_transactions`) and `GET /health`.

**Still to be done by the user** (needs interactive/sudo access the assistant doesn't have):
1. Install Postgres natively in WSL, create `recon_app` role + `recon_source`/`recon_processed` databases, open `listen_addresses`/`pg_hba.conf` to the Docker network, seed `recon_source` with `db/init.sql`.
2. Enable Docker Desktop → Settings → Resources → WSL Integration for this distro.
3. Copy `.env.example` to `.env`, fill in the real password, then `docker compose up --build` from `~/projects/reconciliation`.
4. Trigger the `simple_recon` DAG in the Airflow UI (`localhost:8080`), then check `curl localhost:8000/records`.

Once Postgres is installed and the Docker toggle is flipped, the plan is to run `docker compose up` and verify the pipeline end-to-end (source → Airflow → processed → webserver).

## Full conversation transcript

**User:**
> Okay this project is relatively simple.
> For now we are just going to get the simpliest thing running. But let's make sure we are doing things in the right environment (wsl or windows).
> 0. Store the data in a local postgres table. So we will be connecting to it.
> 1. Docker container A (this will host an airflow instance) Connects to the local postgres table and outputs the transformed data into a different local postgres db. Also will handle the stored jobs to find matches between data etc. Will touch on this later.
> 2. Docker container B (this will host an easy webserver) so it might need gunicorn or a reverse proxy nginx etc. But it will take requests. And you can see the data in that processed db.
>
> I'm sure you have many questions, ask away first

**Assistant:** Investigated the working directory before asking questions. Found: WSL2 environment; Docker Desktop installed but WSL integration disabled for this distro; no Postgres installed anywhere; project living under a Windows-mounted path (`/mnt/c/Users/zacan/Documents/Reconciliation/...`), not a git repo; existing pandas/Dask reconciliation notebooks and an empty `visa_recon_dashboard/` (Windows venv only, no app code).

Asked four clarifying questions:
1. How to handle Docker Desktop's WSL integration being off → user chose **enable it**.
2. Where the new project should live (`/mnt/c/...` vs WSL-native) → user chose **WSL-native path**.
3. State of the source Postgres database → user said **doesn't exist yet, needs to be stood up**.
4. Webserver stack for container B → user chose **FastAPI + Uvicorn**.

**Assistant:** Proposed Postgres topology (single instance, two databases, native in WSL rather than a third container) matching the "local postgres" framing in the original request, and asked the user to flag if that assumption was wrong.

Checked for passwordless sudo — none available, so Postgres installation commands had to be handed to the user rather than run directly.

Created `~/projects/reconciliation/` and scaffolded:
- `docker-compose.yml` (airflow + webserver services, `host.docker.internal` networking)
- `.env.example`, `.gitignore`
- `db/init.sql` (seed data for `raw_transactions`)
- `airflow/dags/simple_recon_dag.py` (the ETL DAG)
- `webserver/Dockerfile`, `webserver/requirements.txt`, `webserver/app/main.py` (FastAPI app)

Handed the user:
1. A shell script (Postgres install, role/db creation, `pg_hba.conf`/`listen_addresses` edits, seeding) to run themselves under `sudo`.
2. Instructions to enable Docker Desktop WSL integration via the Windows GUI.
3. Instructions to copy `.env.example` → `.env`, fill in the password, and run `docker compose up --build`.

Offered to bring the stack up and verify it end-to-end once the user completes the Postgres install and the Docker toggle.

**User:**
> write my request, summarize, and this current chat into the new folder. then I'll just switch over there.

**Assistant:** Wrote this file (`PROJECT_CONTEXT.md`) to `~/projects/reconciliation/`.
