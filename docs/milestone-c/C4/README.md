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
| Docker measurement on EC2 | **Measured.** App build without cache took 13.124 s, compared to a warm median of 0.637 s. [Commands, conditions and results](docker-improvements.md) |

Chrome rendered the actual EC2 response captures offline after fetching the pages from the EC2 host. [Project](screenshots/01-ec2-project.png) · [Tuned run](screenshots/02-ec2-tuned-run.png) · [Comparison after recreation](screenshots/03-ec2-comparison-after-recreation.png) · [Response and asset hashes](evidence/screenshot-provenance.txt)

[EC2 deployment and shutdown guide](deployment-guide.md) · [Team handoffs](handoff.md) · [B2 baseline](../../milestone-b/B2/README.md) · [C3 storage handoff](../C3/README.md)

Remaining coordinated checks are Marwan's network boundary verification from the approved source, and Ghada's EC2 stop/start persistence and snapshot recovery tests. The Learner Lab session and public address are temporary. Share the current address on the approved team channel.
