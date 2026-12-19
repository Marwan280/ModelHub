# Docker improvements and build comparison

## Runtime improvements

- The [application Dockerfile](../../../Dockerfile) launches Alembic and Gunicorn as `modelhub`. The app process therefore runs without container root privileges. On EC2, its effective UID and GID were both `999`. The PostgreSQL process ran as `70:70`. [EC2 process evidence](evidence/ec2-deployment.txt)
- [Compose](../../../compose.yaml) uses `depends_on` with `condition: service_healthy`. PostgreSQL must pass its readiness probe before Compose starts the application and its migrations. The [EC2 override](../../../compose.ec2.yaml) inherits the dependency and health checks. PostgreSQL reported that it was ready at `10:42:25 UTC`, and Gunicorn started at `10:42:31 UTC` after Alembic ran. [EC2 startup evidence](evidence/ec2-deployment.txt)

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

The no-cache build took **13.71 times** as long as the median cached build in this local run. Dependency downloads, daemon state and host workload can change the timings.

Base image digest `sha256:83a3d520b9b3bb2e3e81f8fec33f263e4f51c64f08673e16aba0830a2d4a5a4b`. [Raw local measurements](evidence/local-build-measurement.txt)

## Measured EC2 build time

On `modelhub-ec2` (`t3.small`, Ubuntu 24.04 LTS, Engine 29.1.3, Compose 2.40.3), the same revision and pre-pulled Python base were used with both Compose files. Wall-clock duration in milliseconds was calculated from `date +%s%N` immediately before and after each app-only build.

```sh
docker compose --progress plain -f compose.yaml -f compose.ec2.yaml build --no-cache app
docker compose --progress plain -f compose.yaml -f compose.ec2.yaml build app
```

| Build | Elapsed time |
| --- | ---: |
| No-cache build | 13.124 s |
| Cached runs | 0.613 s, 0.637 s, 0.643 s |
| Cached median | 0.637 s |

The no-cache build took **20.60 times** the median cached build, which is about 95% less build time. This comparison covers image builds on one host with the same pre-pulled base, including dependency fetches and image export. It does not measure Flask or PostgreSQL startup latency. [Raw EC2 measurements](evidence/ec2-build-measurement.txt)

## What the measurement shows and its limits

The [Dockerfile](../../../Dockerfile) copies `requirements.txt` and runs `pip install` before it copies `app/`, `migrations/` and `run.py`. Docker reuses a cached layer while that step's inputs are unchanged. The dependency layer therefore stays cached when only application code changes. The measurement supports this dependency-layer ordering as a supporting build practice. The two numbered improvements above are non-root execution and health-based startup.

- Each environment has **one** no-cache sample and three cached samples. The cached figure is a median, while the no-cache figure is a single run.
- The cached builds used an unchanged source tree, so every layer was reused. This is the best case. A build after a code-only change also reruns the source copy steps.
- Network speed to the Python package index affects the no-cache time. The two hosts also differ (Docker Desktop and a `t3.small`), so their ratios are not directly comparable.
- All values are measured. No result was estimated.
