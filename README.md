# ModelHub

ModelHub is a web workspace for recording and comparing machine learning experiments. Students can group runs by project, capture hyperparameters and results, and review metrics side by side. Model training happens outside the application.

Built for CSE363 Cloud Computing at Alamein International University.

The [Milestone B evidence index](docs/milestone-b/README.md) includes the B2 local Compose run, synthetic demo, and persistence checks.

The [Milestone C index](docs/milestone-c/README.md) links the architecture, EC2 deployment, network, storage and operations records. The [C6 review package](docs/milestone-c/C6/README.md) consolidates T1–T8, the technical report, presentation script and remaining submission actions.

![Comparison of two synthetic experiment runs in ModelHub](docs/milestone-b/phase-2/screenshots/01-comparison-before-restart-desktop.png)

## Quick start

You need Git and Docker with the Compose plugin. On Windows, start Docker Desktop in Linux containers mode. Run the commands from the repository root.

Clone the repository and prepare your local environment file.

```text
git clone https://github.com/Marwan280/ModelHub.git
cd ModelHub
```

Copy [.env.example](.env.example) to `.env` using `cp .env.example .env` in a Unix shell or `Copy-Item .env.example .env` in PowerShell. Use separate random values for `POSTGRES_PASSWORD` and `SECRET_KEY`. Keep the file local.

```sh
docker compose up -d --build --wait --wait-timeout 120
docker compose ps
```

Wait for `app` and `db` to report `healthy`, then open [http://localhost:8080](http://localhost:8080). Compose publishes the application only on the IPv4 and IPv6 loopback addresses, `127.0.0.1` and `::1`. Create a project and two experiment runs, then open **Compare Runs** to select a metric. To populate the workspace with labeled synthetic records, use the seed command.

```sh
docker compose exec app flask --app run seed-demo
```

## Shut down and resume

```sh
docker compose down
docker compose up -d --wait --wait-timeout 120
```

Run the first command when you finish and the second when you want to resume. Compose keeps the named PostgreSQL volume. If you started with `-p <project>`, use the same project name for shutdown and startup so Compose reuses its volume.

## Deploy on AWS EC2

The EC2 deployment layers [compose.ec2.yaml](compose.ec2.yaml) over `compose.yaml`. It publishes the app on host port 80 and stores PostgreSQL data on a separate EBS volume through a bind mount. A startup guard refuses to start PostgreSQL when that volume is missing. Follow the [C4 EC2 deployment guide](docs/milestone-c/C4/deployment-guide.md) for the fresh-clone steps, safe shutdown and EC2 troubleshooting. The [Milestone C evidence index](docs/milestone-c/README.md) links to the AWS results.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Docker cannot connect to the engine | Start Docker Desktop in Linux containers mode or start the Linux Docker Engine, then run `docker info`. |
| Port 8080 is already in use | Run `docker ps --filter publish=8080` to check for a Docker container using it. To reclaim 8080 from an older ModelHub stack you own, stop that stack's `app` and `db` services while keeping its volume. To run multiple stacks at once, set `MODELHUB_PORT` to a free port for the additional stack. |
| A service is unhealthy or startup times out | Run `docker compose ps -a` and `docker compose logs --tail 100 app db`. Check PostgreSQL readiness, Alembic output, and Gunicorn startup. |
| PostgreSQL rejects the password after `.env` changed | Use the password associated with the existing data volume. PostgreSQL uses `POSTGRES_PASSWORD` when initializing a fresh volume. |
| A previously saved project is missing | Check the Compose project name and port. Different project names use separate volumes. |

See the [B2 local run guide](docs/milestone-b/B2/local-run.md) for a clean build, an isolated demo, and verification commands.

## Architecture

```mermaid
flowchart LR
    Browser["Browser on localhost"] --> App["Flask / Gunicorn"]
    subgraph Compose["Local Docker Compose"]
        App -->|Private Compose network| Database["PostgreSQL 16"]
        Database --> Data[("Named data volume")]
    end
```

The app applies Alembic migrations at startup. PostgreSQL is reachable by the Flask service over the Compose network. The local workspace binds to loopback and supports project and run management, search, and metric comparison. The Artifacts page previews the S3 workflow planned in the proposal. The [AWS architecture and evidence status](docs/architecture/modelhub-aws-architecture.md) reflects the documented EC2 deployment; the [B1 review](docs/milestone-b/B1/README.md) and [C1 decisions](docs/milestone-c/C1/README.md) explain its scope and limits.

| Path | Purpose |
| --- | --- |
| [`app/`](app/) | Flask app factory, route blueprints, SQLAlchemy models, Jinja templates, and static assets |
| [`migrations/`](migrations/) | Alembic database schema history |
| [`scripts/`](scripts/) | Local database helper |
| [`tests/`](tests/) | Flask and PostgreSQL integration tests |
| [`docs/`](docs/) | Proposal, development guides, and milestone evidence |
| [`.github/`](.github/) | Continuous integration and collaboration templates |

## Development and verification

- [Development guide](docs/development.md) for Windows development, tests, and troubleshooting.
- [Contributing guide](CONTRIBUTING.md) for branches, pull requests, and contribution records.
- [Milestone A proposal](docs/milestone-a/ModelHub_Milestone_1_Proposal.pdf) for the proposed AWS design and preliminary costs.
- [Milestone B evidence](docs/milestone-b/README.md) for screenshots, PostgreSQL checks, and the Compose persistence test.

[GitHub Actions](https://github.com/Marwan280/ModelHub/actions) runs the PostgreSQL integration suite and checks that a record remains available after the Compose services are recreated.

## AI Agent and MCP bonus

See the [ModelHub AI Agent and MCP bonus](bonuses/ai-mcp/README.md) for architecture, deployment and demo instructions.
