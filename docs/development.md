# Development and verification

Start with the [Docker Compose quick start](../README.md#quick-start) for the complete local stack. The steps below run Flask directly on Windows while Docker runs PostgreSQL.

## Run Flask on Windows

Install Python 3.12 and start Docker Desktop. Run these commands in PowerShell from the repository root. Use `python` for the first command if Python 3.12 is already on your PATH and the `py` launcher is unavailable.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\scripts\start-db.ps1
.\.venv\Scripts\python.exe -m flask --app run db upgrade
.\.venv\Scripts\python.exe run.py
```

The helper generates a local `.env` with random values when the file is absent. If you already copied the Compose template, fill in the Windows settings in the table below before using the corresponding helper. Percent-encode special characters in passwords inside database URLs, or use random hexadecimal passwords.

| Setting | Windows use |
| --- | --- |
| `POSTGRES_PASSWORD` | Password for the local development database role |
| `DATABASE_URL` | `postgresql+psycopg://modelhub:<dev-password>@127.0.0.1:54329/modelhub_dev` |
| `SECRET_KEY` | Random Flask secret, separate from the database passwords |
| `TEST_POSTGRES_PASSWORD` | Password for the dedicated test database role |
| `TEST_DATABASE_URL` | `postgresql+psycopg://modelhub_test:<test-password>@127.0.0.1:54330/modelhub_test` |

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). Stop Flask with Ctrl+C and stop the development database with `docker stop modelhub-phase2-dev-db`. The Compose database and the standalone Windows database use separate volumes. For an existing development database, set `DATABASE_URL` and `SECRET_KEY`, then start from the migration command.

To add labeled sample records after migrating, run:

```powershell
.\.venv\Scripts\python.exe -m flask --app run seed-demo
```

## Run the tests

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\scripts\start-db.ps1 -Test
.\.venv\Scripts\python.exe -m pytest -q
```

The suite requires PostgreSQL 16 on localhost and a dedicated database and role named `modelhub_test`. It creates a temporary schema, runs the same migrations as the application, and drops the schema after the suite. If `TEST_DATABASE_URL` is missing, the database-dependent tests are skipped. Check the pass and skip counts in the pytest summary. Stop the test database with `docker stop modelhub-phase2-test-db`.

The [CI workflow](../.github/workflows/ci.yml) provisions a disposable PostgreSQL service for pytest. A separate job builds the app, creates sample records, recreates the Compose containers, and checks that those records are still available.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Compose reports an unhealthy service | Run `docker compose ps` and `docker compose logs app db`. Check PostgreSQL startup and the Flask migration output. |
| Port 8080 is busy | Set `MODELHUB_PORT` in `.env`, then open the matching localhost URL. |
| Database authentication fails after a password change | PostgreSQL applies `POSTGRES_PASSWORD` to new volumes during initialization. If you reused a volume, update the role password there as well. |
| Flask starts but the workspace is empty | Check which database you are using. Compose and standalone Flask have separate local databases. Create a project or run the seed command for the active environment. |
