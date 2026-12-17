# B2 handoff to Marwan Hossam

Bassem Ayman (`bassemelmaleh`) verified B2 on December 17, 2026 and prepared this handoff for Marwan Hossam (`Marwan280`), the B3 owner.

The [B2 local run guide](local-run.md) walks through the same Docker Compose startup and synthetic demo verified in [the B2 evidence](README.md). The branch started from `e330f11dd16016cb4e2a75a75f08cf4645c87c9f` on the team repository's `main`.

- `app` runs Alembic upgrades at startup, then serves Flask with Gunicorn on container port 8000 as `modelhub`. Gunicorn's optional Unix control socket is disabled in this image. Use Compose to inspect and manage the process.
- `db` uses PostgreSQL 16 on the Compose network. The app reaches it at `db:5432`. The checked-in configuration publishes only the app port, on `127.0.0.1` and `::1`, with 8080 as the default host port. The final demo was verified on [http://localhost:8080](http://localhost:8080) with the original B2 database volume. See the [port verification record](evidence/localhost-8080.txt).
- The PostgreSQL data path inside `db` is `/var/lib/postgresql/data`. The physical volume name is `<compose-project>_postgres-data`. A shutdown with `docker compose down` preserves it. Use the same project name to access saved records on the same Docker host.
- Both services reached `healthy`. The same demo project and two runs were retrieved after app-only recreation and after a full local stack recreation. The [lifecycle record](evidence/lifecycle.txt) includes container IDs, database rows, the migration revision, and the reused volume.

The verified setup uses local HTTP and a single database volume on one Docker Desktop host. B3 can use it as the local baseline when Marwan records the team-approved host, access scope, and environment details. The B2 demo data stays in the local volume and can be reproduced with the synthetic inputs in the guide.
