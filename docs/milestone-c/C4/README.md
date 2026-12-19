# C4 EC2 deployment and Docker measurements

**Owner:** Bassem Ayman · **Deployment:** December 19, 2026 · **Revision:** `3e739c35a0ed0aef0b84a1c8b6fd09b7c0a3609b`

C4 is deployed on the existing ModelHub EC2 instance in the AWS Academy Learner Lab. The `app` and `db` services reached `healthy`. PostgreSQL writes to the existing C3 EBS filesystem, and the synthetic records survived full Compose container recreation.

```mermaid
flowchart LR
    Client["Approved IPv4 source"] -->|TCP 80| App["Flask / Gunicorn :8000"]
    App -->|Compose network| DB["PostgreSQL 16 :5432"]
    DB -->|PGDATA bind| EBS["Existing gp3 EBS volume"]
```

| Check | Result |
| --- | --- |
| Deployment and T2 | **PASS.** Both services healthy, internal Flask-to-PostgreSQL connection live, Alembic `4a1f02b3c710` at head, PostgreSQL `16.16`, app UID/GID `999:999` and db UID/GID `70:70`. Host port 80 publishes only the app. [Runtime evidence](evidence/ec2-deployment.txt) |
| EBS and container persistence | **PASS.** `/mnt/modelhub-data/postgres` binds to `/var/lib/postgresql/data`. The same project, run IDs and metric values remained after an app restart and full Compose recreation. [Persistence test](persistence-test.md) |
| T1 application workflow | **PASS from the EC2 host over HTTP.** Created, retrieved and compared two synthetic runs. **External HTTP remains unverified** from an approved client source. Port 80 timed out from the verification workstation, and the existing rule is scoped to one `/32`. [Application workflow output](evidence/ec2-persistence.txt) |
| PostgreSQL startup guard and local B2 regression | **PASS.** Matching-marker acceptance and refusal on absent or mismatched storage. B2 remained healthy and returned HTTP 200. All 30 pytest tests passed against a disposable PostgreSQL database. [Local evidence](evidence/local-verification.txt) |
| S3 access from C3 | **Not used by this app version.** The deployed revision has no S3 client, and the Artifacts page states that storage integration is planned. The container therefore receives no bucket name or AWS credentials. Ghada demonstrated the private, versioned bucket through the EC2 workload role in C3. [C3 S3 evidence](../C3/README.md) |
| Docker measurement on EC2 | **Measured.** App build without cache took 13.124 s, compared to a warm median of 0.637 s. [Commands, conditions and results](docker-improvements.md) |

## T1 and T2 test records

Date: December 19, 2026. Environment: `modelhub-ec2`, revision `3e739c3`, synthetic data only.

| Test | Goal | Steps | Expected | Actual | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| T1 Reachability | A user reaches the deployed EC2 app and completes a workflow. | Create a project, save a baseline and a tuned run through the HTTP forms, open both runs, and compare Accuracy. | Form posts return `303`, pages return `200`, and the comparison shows 82.0% and 91.0%. | Passed over HTTP on the EC2 host (`127.0.0.1:80`). The public address timed out from a workstation outside the approved `/32`. | **Partial.** External check pending from the approved source (C2). | [Workflow](evidence/ec2-persistence.txt), [ingress](evidence/ec2-deployment.txt) |
| T2 Container cooperation | `app` and `db` cooperate over the Compose network, with status, logs and health checks shown. | Start with both Compose files, inspect health and ports, run Alembic through the app, and read the logs. | Both services `healthy`. Alembic at head. Only app port 80 published. | Both `healthy`. Alembic `4a1f02b3c710` (head). PostgreSQL 16.16. No db host port. Startup logs captured. | **Pass** | [Runtime](evidence/ec2-deployment.txt) |
| T3 Container recreation (C4 part) | Saved records survive container recreation. | Restart the app, then `up --force-recreate` with SQL output before and after. | Same rows and IDs after new container IDs. | Byte-identical SQL output after both containers were recreated. | **Pass** | [Persistence](persistence-test.md) |
| T3 EC2 stop/start (C3) | The same records survive an EC2 stop/start. | Ghada stopped the services cleanly, stopped and started EC2, and queried the C4 rows. | The EBS volume remounts and the same rows return. | The original volume remounted at `/mnt/modelhub-data`, and PostgreSQL returned the same project ID, run IDs and values. After the restart, both containers were healthy, the host served HTTP `200` with the C4 project, and no host listener existed on `5432`. | **Pass** (C3) | [C3 recovery evidence](../C3/evidence/postgres-persistence-recovery.txt), [post-restart check](evidence/ec2-post-restart-check.txt) |
| T5 Snapshot recovery (C3) | The records can be recovered from an EBS snapshot. | Ghada took a snapshot of the stopped volume, restored it to a new volume, and queried it from an isolated PostgreSQL container. | The same rows come from the restored volume. | Snapshot `snap-09aa2c0f03c1f30fb` was restored to `vol-0e4044c72f4e66563` and returned the same two rows. | **Pass** (C3) | [C3 README](../C3/README.md) |

## Screenshots

Chrome rendered the actual EC2 response captures offline after fetching the pages from the EC2 host. [Project](screenshots/01-ec2-project.png) · [Tuned run](screenshots/02-ec2-tuned-run.png) · [Comparison after recreation](screenshots/03-ec2-comparison-after-recreation.png) · [Response and asset hashes](evidence/screenshot-provenance.txt). They show the EC2-generated pages but do not show a browser reaching the public EC2 address, so they are not T1 reachability evidence. [Post stop/start terminal check](screenshots/04-ec2-after-stop-start-check.png) shows the Session Manager output on the instance at 13:59 UTC.

[EC2 deployment and shutdown guide](deployment-guide.md) · [Team handoffs](handoff.md) · [B2 baseline](../../milestone-b/B2/README.md) · [C3 storage handoff](../C3/README.md)

Ghada completed the EC2 stop/start persistence test and the snapshot recovery on December 19 using the C4 demo records. The remaining coordinated check is Marwan's external HTTP and network boundary verification from the approved source. Without an Elastic IP, a stop/start normally assigns a new public IPv4, so confirm the current address before that check. The Learner Lab session and public address are temporary. Share the current address on the approved team channel.
