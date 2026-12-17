# B2 local Docker Compose verification

Bassem Ayman (`bassemelmaleh`) verified B2 on December 17, 2026. The checkout started from official `main` at `e330f11dd16016cb4e2a75a75f08cf4645c87c9f`. The run used Docker Desktop Linux engine 29.10.1, Compose 5.8.1, PostgreSQL 16.16, and Chrome 147 on Windows.

Use the [local run guide](local-run.md) to reproduce the demo. The [B3 handoff](handoff-b3.md) gives Marwan the local baseline.

The final demo is available on the verification host at [http://localhost:8080](http://localhost:8080). The older `modelhub-local` app and database containers were stopped gracefully to free that port, with their named volume retained. Only the B2 app container was recreated for the port change. The B2 database container, project ID, run IDs, and metrics matched before and after the change. The initial build, lifecycle, and pytest evidence is retained below. [Port verification](evidence/localhost-8080.txt) · [Fresh comparison screenshot](screenshots/05-comparison-localhost-8080.png)

| Check | Observed result | Evidence |
| --- | --- | --- |
| Clean build and startup | Built from a fresh clone with `build --no-cache --pull` and started `app` and `db` on project `modelhub-b2-20261217`. Both services reported `healthy`. | [Final clean build](evidence/clean-build.txt), [service status](evidence/lifecycle.txt) |
| Networking and host ports | The app resolved `db` over the project network and its configured SQLAlchemy connection reached PostgreSQL on port 5432. Both services were healthy after the app moved from port 18082 to the default 8080. The final bindings were `127.0.0.1:8080` and `[::1]:8080`. Both returned HTTP 200. Docker reported no published database port. | [Initial connectivity](evidence/lifecycle.txt), [final port bindings and health](evidence/localhost-8080.txt) |
| Migrations and runtime users | Alembic applied `4a1f02b3c710` on the fresh volume. `flask db check` reported no new upgrade operations. Gunicorn and PostgreSQL ran as PID 1 with non-root effective UIDs 999 and 70. | [Initial migration](evidence/startup-before-fix.txt), [schema and process checks](evidence/lifecycle.txt) |
| Startup logs | Gunicorn initially logged a permission error when creating its Unix control socket under `/home/modelhub`. The Dockerfile now passes `--no-control-socket`. The rebuilt app started without that error. PostgreSQL initialized the fresh volume and reported it was ready. | [Initial logs](evidence/startup-before-fix.txt), [logs after the fix](evidence/startup-after-fix.txt), [Gunicorn setting](https://gunicorn.org/reference/settings/#control_socket_disable) |
| Demo workflow | The project and both runs were submitted through the browser forms. The three POST requests returned 303, and the project and both run pages returned 200. The comparison showed 82.0% accuracy for the baseline and 91.0% for the tuned run. | [Browser verification](evidence/browser-workflow.txt), [project](screenshots/01-project-and-runs.png), [tuned run](screenshots/02-tuned-run-details.png), [comparison](screenshots/03-comparison-before-recreation.png) |
| App-only recreation | The app container ID changed while the database container ID stayed the same. The browser reopened the same pages and PostgreSQL returned the same IDs and metrics. | [Lifecycle](evidence/lifecycle.txt), [browser verification](evidence/browser-workflow.txt) |
| Full stack recreation | `down` removed both containers and the network. The named volume remained. After `up`, both container IDs changed, both services were healthy, and the original records and comparison were still available. | [Lifecycle](evidence/lifecycle.txt), [comparison after recreation](screenshots/04-comparison-after-stack-recreation.png) |
| Full automated suite | All 30 tests passed with zero skips against a separate PostgreSQL 16 test container using database and role `modelhub_test`. The test database had no published port and used temporary memory-backed storage. | [pytest output](evidence/pytest.txt) |

The [baseline GitHub Actions run on `main`](https://github.com/Marwan280/ModelHub/actions/runs/50003143967) passed the PostgreSQL integration job and the Compose record persistence step for the base commit. The local B2 results above belong to the branch checkout.

Chrome timed out on this host with the initial IPv4-only binding. The fresh screenshot was captured after adding the IPv6 loopback binding and completing the demo through Chrome's default `localhost` resolver. [Browser and HTTP checks](evidence/localhost-8080.txt)

## Limits of the local verification

- PostgreSQL reported Alpine locale and local `initdb` authentication warnings on first initialization. Both services subsequently became healthy, and the application completed its database workflow.
- The port and persistence checks cover local Docker Desktop. The app uses loopback HTTP and the demo data resides in one named volume on that Docker host. Volume persistence across recreation does not establish backup or recovery after host or disk loss.
- All metrics are synthetic. The screenshots show the experiment logging workflow. The application records metrics supplied by the user.
