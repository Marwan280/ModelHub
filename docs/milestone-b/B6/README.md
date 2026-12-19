# B6 local demo rehearsal and evidence package

Owner: Ahmed Kamel. Consolidation date: 2026-12-18 (Africa/Cairo, UTC+02:00). Codex executed the recorded local rehearsal for Ahmed Kamel. The team review date and attendance are pending. See the [risks and remaining gaps](risks-and-gaps.md).

## Reproduce the demo

Prerequisites: Docker Desktop running its Linux engine (or Linux Docker Engine), Docker Compose plugin, a browser, a free loopback port 18086 and network access for the initial image/package downloads. Run from the root containing `compose.yaml`, `Dockerfile` and `README.md`. The recorded rehearsal used the supplied archive snapshot. The steps below also apply to the Git checkout. Use the same project name and local database password when resuming that rehearsal volume.

The [repository quick start](../../../README.md#quick-start) and [B2 isolated-stack guide](../B2/local-run.md) are the operating baseline. B6 uses project `modelhub-b6-20261218` and port 18086 to distinguish its records. For a fresh setup, copy `.env.example` to `.env` only if `.env` does not exist, and set separate random `POSTGRES_PASSWORD` and `SECRET_KEY` values locally. Keep `.env` ignored; preserve the password for the named volume. Set `MODELHUB_PORT=18086` in that local file or the shell. Do not paste credentials into evidence.

```powershell
docker --version
docker compose version
docker info --format '{{.OSType}}'
docker ps --format '{{.Names}} {{.Ports}}'
docker compose -p modelhub-b6-20261218 up -d --build --wait --wait-timeout 120
docker compose -p modelhub-b6-20261218 ps -a
docker compose -p modelhub-b6-20261218 exec -T db pg_isready -h 127.0.0.1 -U modelhub -d modelhub
docker compose -p modelhub-b6-20261218 exec -T app python -c "from urllib.request import urlopen; print(urlopen('http://127.0.0.1:8000/', timeout=4).status)"
```

Expected: both services healthy, PostgreSQL accepting connections, and HTTP 200. Record the actual values and timestamp, not only these expectations. Compose's Flask healthcheck requests `/`; the database healthcheck runs `pg_isready`. The workflow below additionally checks application/database cooperation.

1. Open `http://localhost:18086`. Choose Projects, New project. Save `ModelHub B6 Demo 2026-12-18` with description `Synthetic B6 rehearsal; no real training or personal data`.
2. Add experiment `B6 synthetic classifier`, model `Synthetic CNN`, learning rate `0.001`, batch size `32`, epochs `10`, accuracy `0.87`, precision `0.86`, recall `0.84`, F1 `0.85`, loss `0.33`. Notes: `Synthetic metrics for save and retrieve verification`.
3. Save. Open the experiment from the saved project, record its project/run URLs and IDs, and check all saved values. Reload or navigate away and reopen the same URL to retrieve the persisted record.
4. Run the read-only SQL below and compare its IDs and metrics with the UI. Capture a screenshot or selected browser text without cookies/CSRF values.

```powershell
docker compose -p modelhub-b6-20261218 exec -T db psql -X -U modelhub -d modelhub -c "SELECT p.id AS project_id,e.id AS run_id,p.name,e.name,e.model_name,e.accuracy,e.f1_score,e.loss FROM projects p JOIN experiments e ON e.project_id=p.id WHERE p.name='ModelHub B6 Demo 2026-12-18';"
```

Stop only this stack, retaining its data:

```powershell
docker compose -p modelhub-b6-20261218 down
docker volume inspect --format '{{.Name}}' modelhub-b6-20261218_postgres-data
```

Resume using the same local credentials, port and project:

```powershell
docker compose -p modelhub-b6-20261218 up -d --wait --wait-timeout 120
```

Do not remove volumes or use global Docker cleanup commands. Extra recreation testing is optional for B6; [B2 already records persistence](../B2/evidence/lifecycle.txt).

## Troubleshooting

| Symptom | Action |
| --- | --- |
| Linux engine pipe missing | Start Docker Desktop (`docker desktop start` where supported), select Linux containers and retry `docker info`. |
| Initial image/package downloads take time | Wait while progress advances. Check registry/network connectivity on a real failure. Startup wait time does not cover all build/download time. |
| Port conflict | Inspect `docker ps --filter publish=18086`; choose a free port and use it consistently. Preserve stacks owned by others. |
| Unhealthy/startup timeout | Inspect `docker compose -p modelhub-b6-20261218 ps -a` and `logs --tail 80 app db`. Review locally and redact any sensitive values before saving logs. |
| Authentication fails after changing configuration | Restore the original volume password. Changing initialization variables does not reset an existing PostgreSQL database password. |
| Missing saved record | Check project name, port and volume; query the specific synthetic name and original IDs. |

## Team rehearsal handoff

Ahmed Kamel opens the local UI, saves and retrieves the synthetic experiment, and shows both services' current health. Bassem explains the existing B2 packaging/persistence evidence; Marwan presents the B3 VPC/EC2 screenshots and SSH record; Ghada presents the B4 profile/role proof and limitations. Yehia supplies the dedicated B1 baseline. Ahmed El Sayed presents the [B5 CLI and cost evidence](../B5/README.md). Review the [main evidence index](../README.md) and gap register together.

Record actual attendance, review time, decisions and open items after the team review.

## Current execution record

Executed by Codex for Ahmed Kamel on the supplied snapshot, 2026-12-18. Docker CLI 29.9.3, Compose v5.7.0, Windows host with Docker Desktop Linux engine. Initially `docker info` failed because the Linux engine pipe was absent; `docker desktop start` succeeded. The first browser attempt before startup finished returned connection refused. The later UI rehearsal succeeded.

| Check | Actual result | Evidence |
| --- | --- | --- |
| Documented Compose startup | `docker compose -p modelhub-b6-20261218 up -d --build --wait --wait-timeout 120` completed with exit 0; both services healthy. Fresh images were downloaded and the app built. | [Startup output](evidence/startup.txt) |
| UI save and retrieval | Saved the project and run using browser forms. Application logs show both POSTs returned 303. Opened the saved run and reloaded it; all entered values remained visible. | [Retrieved UI text](evidence/browser-retrieval.txt), [actual screenshot](evidence/experiment-retrieved.png), [HTTP request log](evidence/verification.txt) |
| Flask health | At 16:21:14 +02:00, app was running/healthy. Its configured healthcheck requests `/` using urllib. Direct in-container request returned 200, exit 0. Host project and experiment requests each returned 200 and contained the synthetic run name. | [Status, healthcheck definition and HTTP output](evidence/verification.txt) |
| PostgreSQL health and saved data | At the same verification, db was running/healthy; `pg_isready` returned accepting connections, exit 0. SQL returned exactly one matching run with the same IDs and all entered numeric fields. PostgreSQL log identifies version 16.16. | [SQL, readiness and logs](evidence/verification.txt) |
| Port scope | App published only at 127.0.0.1:18086 and [::1]:18086. Database showed internal 5432/tcp with no host mapping. | [Compose status](evidence/verification.txt) |
| Safe shutdown | `down` exited 0. No B6 containers remained; named volume `modelhub-b6-20261218_postgres-data` was retained. | [Shutdown output](evidence/shutdown.txt) |
| Team review | Date and attendance are pending. | [Gap register](risks-and-gaps.md) |

Project ID: `124fb454d33443c0bf84dcd28dc46f04`. Run ID: `343e64c1cc994806a63e3e10b195354a`. After resuming this local stack, retrieve `/projects/124fb454d33443c0bf84dcd28dc46f04` and `/experiments/343e64c1cc994806a63e3e10b195354a` at `http://localhost:18086`.

Observed run: Synthetic CNN; learning rate 0.001, batch size 32, epochs 10; accuracy 0.87 (87.0%), precision 0.86, recall 0.84, F1 0.85 (85.0%), loss 0.33. These are supplied synthetic values, not measured model quality. UI screenshot was captured after reload.

Generated secrets were initially passed through the startup process environment, then retained in a new ignored `.env` without printing them, together with `MODELHUB_PORT=18086` and `COMPOSE_PROJECT_NAME=modelhub-b6-20261218`. No existing `.env` was overwritten. That file is local-only and must not enter a submission package. The stopped stack can resume using the documented command and that file.

Observed warnings: pip ran as root during image construction; the Dockerfile switches to `USER modelhub` for runtime. PostgreSQL initialization logged missing usable system locales and local `trust` authentication. Both services subsequently became healthy and the workflow passed. No configuration changes were made to suppress these warnings. Full pytest and recreation checks were not rerun for B6; use the separately attributed B2 evidence for those results.

## Original evidence capture

The source rehearsal built local Docker images, initialized a B6-specific data volume, and used an ignored local environment file. The B6 containers were stopped after the rehearsal. The evidence files retain the recorded commands and results. Text logs use normalized line endings and omit trailing spaces.

Commands actually used: read-only file inventory/content searches (`rg`, `Get-ChildItem`, `Get-Content`), DOCX XML extraction using .NET ZIP/XML, `git status --short` (failed: no Git repository), Docker/Compose version and engine checks, `docker desktop start`, `docker ps`, the startup command above, selected container inspection for health and local credential retention (no credential values logged), `compose ps -a`, `compose exec` readiness/HTTP/SQL checks, host `Invoke-WebRequest` for the two saved pages, `compose logs --tail 40 app db`, `compose down`, and `docker volume inspect`. The browser performed project/experiment form saves and experiment retrieval/reload. Documentation checks also validated relative links, evidence hashes and absence of generated secret values in new evidence. No AWS commands ran.

At Git integration, all 51 files listed in the [source evidence inventory](evidence/source-evidence-sha256.txt) matched their recorded SHA-256 digests. The inventory verifies file contents, while this page records the provenance of the rehearsal.
