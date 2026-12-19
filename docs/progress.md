# ModelHub implementation roadmap

| Phase | Status | Scope |
| --- | --- | --- |
| 1. Flask foundation and UI | Complete | Shared layout, project and experiment screens, comparison, artifact preview, demo data and local verification. |
| 2. Backend and PostgreSQL integration | Complete | Persist projects and runs with SQLAlchemy, add editing and confirmed deletion, and verify the comparison after restart. |
| 3. Docker and Docker Compose | Complete | Build the Flask image and run it with PostgreSQL through Docker Compose. |
| 4. Local testing and persistence | Complete | Verified that a saved experiment remained available after the Compose containers were recreated. |
| 5. AWS VPC and networking | Complete | Configured the custom VPC, subnets, route tables, Internet Gateway and security group. [B3 network evidence](milestone-b/B3/README.md#network-configuration) |
| 6. AWS EC2 setup | Complete | Launched EC2 in the public subnet, verified status checks, and authenticated over SSH. [B3 EC2 evidence](milestone-b/B3/README.md#ec2-configuration-and-access) |
| 7. Milestone B verification | Local B6 rehearsal passed | [Rehearsal results](milestone-b/B6/README.md) and [B1?B6 evidence index](milestone-b/README.md). Dedicated B1 handoff and team review are pending. |
| Milestone C cloud integration | In progress | [C2 network tests](milestone-c/C2/README.md), [C3 storage and recovery](milestone-c/C3/README.md), and [C4 deployment](milestone-c/C4/README.md) are recorded. Final operations and submission evidence is tracked in the [Milestone C index](milestone-c/README.md). |

## Phase 1 verification

The Flask smoke tests cover the page routes, project filters, project and experiment creation, invalid inputs, comparison, artifacts, and an empty workspace. During Phase 1, the sample workspace ran independently of PostgreSQL.

All 15 pytest tests passed on Python 3.12. Chrome checks covered all eight pages at 1440, 390 and 320 pixels, plus form submission, mobile keyboard navigation, filters and metric comparison. The browser console reported no errors during these checks. See the [desktop screenshots](milestone-b/phase-1/screenshots/desktop/) and [mobile screenshots](milestone-b/phase-1/screenshots/mobile/).

See the [early Docker connectivity prototype](milestone-b/prototype/docker-check/).

## Phase 2 verification

The team used PostgreSQL 16.16 locally with a separate test database. All 30 tests passed and `flask db check` reported no pending schema changes. The two synthetic Sentiment Analysis runs were entered through the browser, retrieved after stopping and restarting Flask, and verified by a direct database query. [Phase 2 schema, screenshots and evidence](milestone-b/phase-2/README.md)

## Phase 3 verification

On December 12, 2026, `docker compose up --build --wait` built the ModelHub image and reported both the Flask and PostgreSQL services healthy. HTTP requests to `/`, `/projects/new` and `/experiments` returned `200` with the expected page content. The database uses a named volume and has no host port published. [Startup instructions](../README.md#quick-start)

## Phase 4 verification

The Docker Compose smoke test on GitHub Actions started Flask and PostgreSQL and used the seed command to save the synthetic **Augmented training** run. An HTTP request to the project page retrieved the result. The workflow ran `docker compose up --force-recreate --wait --wait-timeout 120` and checked the same page again. The run remained available after both containers were recreated. The separate PostgreSQL integration job passed all 30 tests. [Successful CI run](https://github.com/Marwan280/ModelHub/actions/runs/49017189355) ? [Workflow](../.github/workflows/ci.yml)

## Phase 5 scope

Use the [Milestone A network design](milestone-a/ModelHub_Milestone_1_Proposal.pdf) as the starting point in the AWS Learner Lab. The proposal specifies `us-east-1`, a VPC with CIDR `10.0.0.0/16`, a public subnet `10.0.1.0/24`, and a private subnet `10.0.2.0/24`.

- Attach an Internet Gateway and associate the public subnet with a route table that sends internet traffic to that gateway. Keep the private subnet's route table local to the VPC.
- Prepare the EC2 security group for the application port and SSH from the approved source. Keep PostgreSQL traffic internal to the Compose network.
- Record the VPC, subnet and route table associations, Internet Gateway, security group rules, and any lab restrictions in the Milestone B evidence. Phase 6 uses this network for the EC2 instance.
