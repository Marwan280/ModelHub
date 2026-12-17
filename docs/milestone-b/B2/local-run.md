# Run ModelHub locally with Docker Compose

Use Git and Docker with the Compose plugin. On Windows, start Docker Desktop in Linux containers mode. Run the following commands from the root of the team checkout.

## Configure a separate stack

For a new checkout, copy `.env.example` to `.env` (`Copy-Item .env.example .env` in PowerShell or `cp .env.example .env` on Linux and macOS). If `.env` already exists, preserve its settings for any existing stack. Set `POSTGRES_PASSWORD` and `SECRET_KEY` to different random values. The template also includes settings for standalone Flask and its test database. Compose supplies its own application database URL using the `db` service name.

The default host URL is [http://localhost:8080](http://localhost:8080). Leave `MODELHUB_PORT` unset to use it. If port 8080 is occupied, check `docker ps --filter publish=8080` and confirm which stack owns it before stopping any containers. See the [README troubleshooting table](../../../README.md#troubleshooting).

The examples below use the project name `modelhub-b2` for a new demo. Use the same project name for all commands so they select the same services and PostgreSQL volume. To resume the recorded B2 demo on the verification host, use `modelhub-b2-20261217` instead. The ignored `.env` in that checkout sets `COMPOSE_PROJECT_NAME=modelhub-b2-20261217`, so plain `docker compose` commands there select the existing demo stack.

```sh
docker compose -p modelhub-b2 build --no-cache --pull
docker compose -p modelhub-b2 up -d --wait --wait-timeout 120
docker compose -p modelhub-b2 ps
docker compose -p modelhub-b2 logs --tail 80 app db
docker compose -p modelhub-b2 exec -T app flask --app run db current
docker compose -p modelhub-b2 exec -T app flask --app run db check
```

Expect `app` and `db` to report `healthy`. Compose publishes container port 8000 to the configured port on both `127.0.0.1` and `::1`. The database port is available on the project's Docker network. Alembic runs before Gunicorn begins serving requests.

## Create and compare two runs

1. Open [http://localhost:8080](http://localhost:8080), then choose **Projects** → **New project**. Use **ModelHub B2 Demo** as the name.
2. On the project page, choose **Add experiment** for each run. Enter the values below and save each form.
3. Open each run from the project page and check the metrics. Return to the project and choose **Compare runs**. Select both runs, choose **Accuracy**, and click **Compare selected**. The tuned run should show 91.0% accuracy and the best result label. The baseline should show 82.0%.

| Run | Model | Accuracy | Precision | Recall | F1 | Loss |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Baseline classifier | Synthetic CNN | 0.82 | 0.81 | 0.79 | 0.80 | 0.48 |
| Tuned classifier | Synthetic CNN | 0.91 | 0.90 | 0.88 | 0.89 | 0.29 |

To check the saved rows directly, open `psql` inside the database container.

```sh
docker compose -p modelhub-b2 exec -u postgres db psql -X -U modelhub -d modelhub
```

```sql
SELECT p.id AS project_id, e.id AS run_id, e.name, e.accuracy, e.f1_score, e.loss
FROM projects p JOIN experiments e ON e.project_id = p.id
WHERE p.name = 'ModelHub B2 Demo'
ORDER BY e.name;
```

Use `\q` to exit. Record the project and run IDs to compare after recreation.

## Check persistence and shut down

Recreate the app only, reopen the same project and both runs, and run the comparison again.

```sh
docker compose -p modelhub-b2 up -d --no-deps --force-recreate --wait --wait-timeout 120 app
```

Repeat those checks after recreating both services and the network. The named volume stays in place while the stack is down.

```sh
docker compose -p modelhub-b2 down
docker volume inspect --format '{{.Name}}' modelhub-b2_postgres-data
docker compose -p modelhub-b2 up -d --wait --wait-timeout 120
docker compose -p modelhub-b2 ps
```

Use `docker compose -p modelhub-b2 down` when finished. Use `down` without volume-removal options. See the [README troubleshooting table](../../../README.md#troubleshooting) and the [isolated pytest instructions](../../development.md#run-the-tests).
