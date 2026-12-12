# ModelHub implementation roadmap

| Phase | Status | Scope |
| --- | --- | --- |
| 1. Flask foundation and UI | Complete | Shared layout, project and experiment screens, comparison, artifact preview, demo data and local verification. |
| 2. Backend and PostgreSQL integration | Complete | Persist projects and runs with SQLAlchemy, add editing and confirmed deletion, and verify the comparison after restart. |
| 3. Docker and Docker Compose | Complete | Build the Flask image and run it with PostgreSQL through Docker Compose. |
| 4. Local testing and persistence | Planned | Create and retrieve experiment records through Compose and verify they survive container recreation. |
| 5. AWS VPC and networking | Planned | Set up the VPC, subnets, routes, Internet Gateway and security group in the AWS lab. |
| 6. AWS EC2 setup | Planned | Launch the EC2 instance and record its configuration. |
| 7. Milestone B verification | Planned | Rehearse the local demo and collect Docker and EC2/VPC evidence, lab restrictions and technical risks. |
| Milestone C cloud integration | Planned | Connect EBS, S3 and IAM, then document AWS CLI operations, recovery and costs. Review the optional AI Agent with the team. |

## Phase 1 verification

The Flask smoke tests cover the page routes, project filters, project and experiment creation, invalid inputs, comparison, artifacts, and an empty workspace. The sample workspace is isolated from the future database integration.

All 15 pytest tests passed on Python 3.12. Chrome checks covered all eight pages at 1440, 390 and 320 pixels, plus form submission, mobile keyboard navigation, filters and metric comparison. The browser console reported no errors during these checks. See the [desktop screenshots](milestone-b/phase-1/screenshots/desktop/) and [mobile screenshots](milestone-b/phase-1/screenshots/mobile/).

See the [early Docker connectivity prototype](milestone-b/prototype/docker-check/).

## Phase 2 verification

PostgreSQL 16.16 is running locally with a separate test database. All 30 tests passed and `flask db check` reported no pending schema changes. The two synthetic Sentiment Analysis runs were entered through the browser, retrieved after stopping and restarting Flask, and verified by a direct database query. [Phase 2 schema, screenshots and evidence](milestone-b/phase-2/README.md)

## Phase 3 verification

On December 12, 2026, `docker compose up --build --wait` built the ModelHub image and reported both the Flask and PostgreSQL services healthy. HTTP requests to `/`, `/projects/new` and `/experiments` returned `200` with the expected page content. The database uses a named volume and has no host port published. [Startup instructions](../README.md#run-with-docker-compose)
