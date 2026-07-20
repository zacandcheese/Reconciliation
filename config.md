# Setup Steps

## 1. Install Postgres natively in WSL

```bash
sudo apt update && sudo apt install -y postgresql postgresql-contrib
sudo service postgresql start

sudo -u postgres psql -c "CREATE ROLE recon_app WITH LOGIN PASSWORD 'changeme' CREATEDB;"
sudo -u postgres createdb -O recon_app recon_source
sudo -u postgres createdb -O recon_app recon_processed

# allow connections from Docker's network, not just localhost
PGCONF=$(sudo -u postgres psql -tAc "SHOW config_file;")
sudo sed -i "s/^#\?listen_addresses.*/listen_addresses = '*'/" "$PGCONF"
HBACONF=$(sudo -u postgres psql -tAc "SHOW hba_file;")
echo "host    all             all             0.0.0.0/0               md5" | sudo tee -a "$HBACONF"
sudo service postgresql restart

psql -h localhost -U recon_app -d recon_source -f ~/projects/reconciliation/db/init.sql
```

Change `changeme` to a real password, and make sure `.env` (step 3) matches.

## 2. Enable Docker Desktop's WSL integration

Docker Desktop (Windows) → Settings → Resources → WSL Integration → toggle on this distro → Apply & Restart.

## 3. Configure and start the stack

```bash
cd ~/projects/reconciliation
cp .env.example .env   # edit the password to match what you set in step 1
docker compose up --build
```

## 4. Log into Airflow

- URL: `http://localhost:8080`
- Credentials: **admin / admin**

Airflow's `standalone` mode auto-creates an `admin` user with a random password on first boot (visible only in the container's startup logs). That password was reset to a fixed one for convenience:

```bash
docker exec recon_airflow airflow users reset-password --username admin --password admin
```

This persists across `docker compose up`/`down` restarts because Airflow's metadata (SQLite db) lives in the `airflow_home` named volume. If you ever run `docker compose down -v` (which deletes volumes), a **new random password** will be generated on the next `up` — re-run the reset command above, or check `docker logs recon_airflow` for the generated password.

For real use beyond local dev, replace this with a properly created user (`airflow users create --role Admin --username <you> --password <real password> --firstname .. --lastname .. --email ..`) rather than shared `admin/admin`.

## 5. Verify end-to-end

1. In the Airflow UI, trigger the `simple_recon` DAG manually.
2. `curl localhost:8001/records` — should return the rows from `processed_transactions`.

Note: the webserver runs on host port **8001** (not 8000) — something else on this machine already had 8000 bound (Docker Desktop's `com.docker.backend.exe`/`wslrelay.exe` forwarding, likely serving a different, unrelated container/app), so it was moved to avoid the conflict.
