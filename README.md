# ModelHub

ModelHub is a web workspace for recording and comparing machine learning experiments. Students can group runs by project, capture hyperparameters and results, and review metrics side by side. Model training happens outside the application.

Built for CSE363 Cloud Computing at Alamein International University.

Phases 1?4 are complete. The next milestone task is [Phase 5, AWS VPC and networking](docs/progress.md#phase-5-scope).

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
docker compose up --build --wait
docker compose ps
```

Open [http://127.0.0.1:8080](http://127.0.0.1:8080). Create a project and two experiment runs, then open **Compare Runs** to select a metric. To populate the workspace with labeled synthetic records, run:

```sh
docker compose exec app flask --app run seed-demo
```

Run `docker compose down` when you finish. The database volume persists across shutdowns and container recreation.

## Architecture

```mermaid
flowchart LR
    Browser["Browser on localhost"] --> App["Flask / Gunicorn"]
    subgraph Compose["Local Docker Compose"]
        App -->|Private Compose network| Database["PostgreSQL 16"]
        Database --> Data[("Named data volume")]
    end
```

The app applies Alembic migrations at startup. PostgreSQL is reachable by the Flask service over the Compose network. The current workspace binds to loopback and supports project and run management, search, and metric comparison. The Artifacts page previews the S3 workflow planned in the proposal.

| Path | Purpose |
| --- | --- |
| [`app/`](app/) | Flask app factory, route blueprints, SQLAlchemy models, Jinja templates, and static assets |
| [`migrations/`](migrations/) | Alembic database schema history |
| [`scripts/`](scripts/) | Local database helper |
| [`tests/`](tests/) | Flask and PostgreSQL integration tests |
| [`docs/`](docs/) | Proposal, implementation roadmap, and milestone evidence |
| [`.github/`](.github/) | Continuous integration and collaboration templates |

## Development and verification

- [Development guide](docs/development.md) for Windows development, tests, and troubleshooting.
- [Contributing guide](CONTRIBUTING.md) for branches, pull requests, and contribution records.
- [Milestone A proposal](docs/milestone-a/ModelHub_Milestone_1_Proposal.pdf) for the proposed AWS design and preliminary costs.
- [Milestone B evidence](docs/milestone-b/README.md) for screenshots, PostgreSQL checks, and the Compose persistence test.
- [Implementation roadmap](docs/progress.md) for the remaining AWS deployment and verification work.

[GitHub Actions](https://github.com/Marwan280/ModelHub/actions) runs the PostgreSQL integration suite and checks that a record remains available after the Compose services are recreated.
