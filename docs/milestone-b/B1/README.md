# B1 architecture review and demo handoff

**Owner:** Yehia Mohamed, Architecture and Research  
**Review audience:** Ahmed Kamel, Testing and Documentation  
**Status:** Updated from the existing `yehia` branch at `d174c624c3a7554239fdc4e7feb7885d2f7f9335`, including B2–B6 and C2–C4 evidence.

## Review outcome

The local B2 demo is implemented and verified. It uses a Flask/Gunicorn `app` service and a PostgreSQL 16 `db` service in Docker Compose. The app reaches PostgreSQL by the Compose service name `db`; only the application port is published on the local loopback interfaces. PostgreSQL has no host port mapping. The README, [B2 run guide](../B2/local-run.md), [B2 evidence](../B2/README.md), and [B2 to B3 handoff](../B2/handoff-b3.md) document this behavior.

The B2 workflow is: create a project, enter two synthetic experiment records with model names, hyperparameters, Accuracy and F1-score, retrieve each record, then compare the selected runs by metric. Training occurs outside ModelHub. The application does not currently upload or retrieve artifacts: the Artifacts page and upload slots are placeholders. S3 was separately exercised with sample files in C3, but those files are not linked to experiment records by the application.

The B3 evidence verifies the `modelhub-vpc` (`10.0.0.0/16`) in `us-east-1`, its public and private subnets, route tables, Internet Gateway, EC2 placement, security group ingress, status checks, and SSH. C3 verifies the instance profile/workload role, a 10 GiB EBS data volume mounted at `/mnt/modelhub-data`, PostgreSQL persistence across EC2 stop/start, a snapshot restore, and private/versioned S3 object access. C4 documents the deployed Flask and PostgreSQL Compose services, EBS bind mount, internal DB port, recreation persistence, and Docker build measurements. C2 records external HTTP success after temporarily allowing the test workstation's IPv4 `/32`, plus blocked SSH and PostgreSQL probes; it then removes the temporary rule and restores the original two ingress rules. See the [C2 record](../../milestone-c/C2/README.md) and [C4 record](../../milestone-c/C4/README.md).

The [architecture diagram](../../architecture/modelhub-aws-architecture.md) uses explicit evidence labels and renders as Mermaid in GitHub. Local Compose binds the app to loopback and does not publish PostgreSQL. The EC2 Compose override maps only the app to host port 80; the database remains on the internal Compose network and is bind-mounted to the EBS data directory. The external HTTP test succeeded after temporarily adding the workstation's `/32` to the security group, and C2 records that the temporary rule was removed. The private subnet has local routing only and no workload placement is evidenced.

## Demo scenario for Ahmed Kamel

Follow the commands and form instructions in the [B2 local run guide](../B2/local-run.md). The checked-in app supports these steps:

1. Start the local Compose stack and wait for both services to become healthy.
2. Create the project `ModelHub B2 Demo` from **Projects** → **New project**.
3. Add the `Baseline classifier` and `Tuned classifier` experiments. Use model name `Synthetic CNN`, record the documented hyperparameters, and enter the synthetic result metrics below.
4. Open each saved experiment from the project and retrieve its values.
5. Choose **Compare runs**, select both runs and **Accuracy**, then review the side-by-side results. The baseline is 0.82 and the tuned run is 0.91.
6. Optionally recreate the app or the full Compose stack while retaining the named volume, then retrieve and compare the same rows again as the B2 evidence demonstrates.

| Experiment | Model | Hyperparameters | Accuracy | F1-score |
| --- | --- | --- | ---: | ---: |
| Baseline classifier | Synthetic CNN | `learning_rate=0.01`, `batch_size=32`, `epochs=10` | 0.82 | 0.80 |
| Tuned classifier | Synthetic CNN | `learning_rate=0.001`, `batch_size=64`, `epochs=20` | 0.91 | 0.89 |

The model names and metrics match the B2 guide, but its archived run-detail capture shows blank learning-rate, batch-size, and epoch fields. The hyperparameters in the table are suggested sample inputs for a fresh demo, not values claimed to have been saved in that earlier run. A separate B6 run was saved and retrieved with recorded parameters (learning rate 0.001, batch size 32, epochs 10) and synthetic metrics (accuracy 0.87, F1 0.85); see [B6 evidence](../B6/README.md). The table's records are synthetic and do not represent model training by ModelHub. The data model stores typed Accuracy/F1-score fields and a JSON object for additional hyperparameters. B2 local Compose persistence and C3 AWS EBS recovery are separate tests.

## Risks and assumptions

| Topic | Current assessment and mitigation |
| --- | --- |
| Single point of failure | One EC2 host is a single point of failure. An EC2 outage stops both Flask and PostgreSQL and makes the application unavailable. The EC2 host, app process, database process, storage attachment, and supporting AWS service paths each have different failure modes; one host does not provide application failover. |
| PostgreSQL network exposure | Local and EC2 Compose evidence show no database host port. C2's external TCP 5432 probe timed out. Keep PostgreSQL on the Compose network; do not add a public 5432 rule or mapping. |
| EBS persistence | C3 verifies the volume, mount, stop/start persistence, and one snapshot restore; C4 verifies the PostgreSQL bind mount and EBS startup guard. Continued persistence still depends on attaching the correct volume in the same Availability Zone, mounting the expected filesystem, and correct ownership. |
| Backups and recovery | A snapshot was restored successfully once in C3. Continued recovery depends on scheduled snapshots, retention, access permissions, a documented restore procedure, and periodic restore checks. AWS does not create the project's backup schedule automatically. |
| S3 access | C3 evidence shows Block Public Access, Versioning, an unsigned request denied, and a short-lived presigned URL accepted for test objects. Keep access private and scoped by IAM. The ModelHub UI has not integrated S3 artifact operations. |
| IAM Learner Lab | `LabInstanceProfile`/`LabRole` identity and one allowed S3 read were verified. A separate action was denied and policy inspection was restricted by the lab. Required permissions may vary or be unavailable; confirm each needed action in the approved lab and keep secrets out of Git. |
| Availability and ingress | Application availability depends on EC2 and the running containers. C4 deployed and tested the app on EC2. C2's public HTTP test needed a temporary `/32` ingress rule, which was removed afterward; coordinate the current allowed source for the demo. No HTTPS is evidenced. |
| Storage roles | EBS is the mounted block device for PostgreSQL's live data directory; snapshots are the tested recovery path. S3 is object storage for separately uploaded artifacts and versions. These storage paths have distinct access and recovery procedures. |
| Deployment assumptions | The proposal's single-host Compose design is retained. C4 documents revision `3e739c3`, the EC2 Compose override, health checks and measurements. No RDS, second EC2, NAT Gateway, or load balancer is assumed. HTTP is scoped to configured `/32` sources; HTTPS is not evidenced. |

## Responsibilities and handoffs

| Owner | Responsibility | Information needed by Architecture / Ahmed Kamel |
| --- | --- | --- |
| Yehia Mohamed | Architecture and Research | Maintain this review, diagram, decision record, and open assumptions. |
| Marwan Hossam | AWS Compute and Networking | C2 network path checks are recorded. Coordinate the currently approved HTTP client source and repeat the demo access check when needed; preserve SSH restrictions and keep PostgreSQL blocked externally. |
| Ghada Hamdy | IAM and Storage | C3 records the attached profile, role tests, EBS volume/mount, S3 access, and recovery. Confirm ongoing snapshot schedule/retention and permissions for any future application S3 integration; retain lab-denial evidence. |
| Bassem Ayman | Docker and Application Deployment | C4 records the deployed revision/Compose files, EBS guard, healthy services, internal DB port, and measurements. Keep these links with the deployment handoff; S3 integration remains out of scope for the current app. |
| Ahmed El Sayed | Automation and Cost | Confirm authorized CLI identity and verification outputs, current cost assumptions and cleanup sequence; identify potential chargeable resources without creating new ones. |
| Ahmed Kamel | Testing and Documentation | Rehearse the B2 workflow, collect dates, actual results, screenshots and links; verify C2/C3/C4 evidence and flag remaining questions in the final evidence index. |

## B1 handoff to Ahmed Kamel

- **Diagram:** [`docs/architecture/modelhub-aws-architecture.md`](../../architecture/modelhub-aws-architecture.md). It reflects verified B2/B3/C2/C3/C4 facts and labels the temporary HTTP test and unimplemented S3 app integration.
- **Confirmed demo:** [`B2 local run guide`](../B2/local-run.md) and [`B2 verification record`](../B2/README.md), summarized above.
- **Risks and assumptions:** see the table in this review; single-host availability, PostgreSQL isolation, EBS mount/backup correctness, S3/IAM restrictions, and source-scoped HTTP access are explicit.
- **Evidence index:** [`Milestone B`](../README.md), [`B3 network and EC2`](../B3/README.md), [`B4 IAM and storage`](../B4/README.md), and [`C3 storage and recovery`](../../milestone-c/C3/README.md).
- **Open confirmations:** coordinate the `/32` source authorized for the live demo; confirm continuing snapshot retention/restore practice; application-to-S3 integration remains unimplemented. C2/C4 results and the B6 handoff are now linked in the repository evidence index.

## Status vocabulary

- **Implemented and verified:** checked-in code/configuration plus repository evidence of the described behavior.
- **Documented and verified:** repository documentation points to concrete captures, command output, or test results; no live AWS query was run during this review.
- **Planned or pending:** proposed work or evidence not available in the current branch. A resource being described in a proposal does not prove deployment.
