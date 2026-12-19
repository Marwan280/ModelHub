# Docker improvements and build comparison

## Runtime improvements

- The [application Dockerfile](../../../Dockerfile) launches Alembic and Gunicorn as `modelhub`. The app process therefore runs without container root privileges. The [B2 lifecycle output](../../milestone-b/B2/evidence/lifecycle.txt) records an effective UID of `999` for Gunicorn. The live C4 process UID will be recorded during deployment.
- [Compose](../../../compose.yaml) uses `depends_on` with `condition: service_healthy`. PostgreSQL must pass its readiness probe before Compose starts the application and its migrations. The [EC2 override](../../../compose.ec2.yaml) inherits that dependency and the service health checks.

## Measured local build time

Measured December 19, 2026 at `3e739c35a0ed0aef0b84a1c8b6fd09b7c0a3609b` on Docker Desktop Engine 29.10.1 with Compose 5.8.1. One no-cache build was followed by three cached builds on the same daemon, Dockerfile and pre-pulled Python base image. An elapsed-time stopwatch wrapped each command through image export. The commands built the application image only.

```sh
docker pull python:3.12-slim
docker compose --progress plain -p modelhub-c4-benchmark -f compose.yaml build --no-cache app
docker compose --progress plain -p modelhub-c4-benchmark -f compose.yaml build app
```

Repeat the final command three times. Compose configuration requires local values for `POSTGRES_PASSWORD` and `SECRET_KEY` even for the build.

| Build | Elapsed seconds |
| --- | ---: |
| No-cache | 15.775 |
| Cached runs | 1.002, 1.150, 1.168 |
| Cached median | 1.150 |

The no-cache build took **13.71 times** as long as the median cached build in this run. Dependency downloads, daemon state and host workload can change the timings. These measurements apply to the local environment. The EC2 build comparison is pending.

Base image digest `sha256:83a3d520b9b3bb2e3e81f8fec33f263e4f51c64f08673e16aba0830a2d4a5a4b`. [Raw local measurements](evidence/local-build-measurement.txt)
