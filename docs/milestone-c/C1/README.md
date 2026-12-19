# C1 final architecture and engineering decisions

**Owner:** Yehia Mohamed, Architecture and Research

**Baseline reviewed:** `origin/yehia` at `d174c624c3a7554239fdc4e7feb7885d2f7f9335`

**Status:** C2 network checks and C4 EC2 deployment/build measurements are documented in the current branch. Public HTTP was tested after temporarily allowing the test workstation's `/32`; that temporary rule was removed. PostgreSQL remained internal. S3 is verified as a separate storage workflow and is not integrated into the deployed app.

## Final architecture record

Use the shared [ModelHub AWS architecture diagram](../../architecture/modelhub-aws-architecture.md). It describes one EC2 instance in the verified public subnet, a private subnet with no workload placement evidenced, the verified security group and routes, IAM instance profile, Compose services, EBS database mount, snapshot recovery, and private/versioned S3 bucket. The diagram distinguishes the verified temporary external HTTP test from the current ingress rule and shows S3 application integration as planned.

| State | Evidence in the repository |
| --- | --- |
| Implemented and verified locally | Flask/Gunicorn and PostgreSQL 16 Compose services; app-to-database Compose networking; local application loopback bindings; no published PostgreSQL port; migrations, health checks, project/experiment creation and comparison. See [README](../../../README.md), [B2 run guide](../../milestone-b/B2/local-run.md), and [B2 evidence](../../milestone-b/B2/README.md). |
| Documented and verified for AWS | VPC/subnets/routes/IGW, EC2 in public subnet, security group ingress and SSH/status checks in [B3](../../milestone-b/B3/README.md); instance profile and workload role, EBS mount and snapshot restore, S3 test workflow in [C3](../C3/README.md); healthy C4 Compose deployment with PostgreSQL on EBS and measured builds in [C4](../C4/README.md); C2 HTTP success under a temporary approved `/32` rule and blocked 22/5432 probes in [C2](../C2/README.md). |
| Planned or pending evidence | S3 upload/download from the ModelHub application remains unimplemented. The external HTTP check required a temporary ingress rule; the current source scope for the demo must be coordinated before presentation. No HTTPS or multi-host availability configuration is evidenced. |

The AWS evidence is repository evidence, not a live inspection performed for this review. C4 records deployed revision `3e739c35a0ed0aef0b84a1c8b6fd09b7c0a3609b`, healthy Flask/PostgreSQL services, EBS bind mounting, container recreation persistence, and measured image builds. C2 records that external HTTP worked after a temporary source-specific rule was added, external 22 and 5432 timed out, and the temporary rule was removed. Current inbound access remains limited to configured `/32` sources; coordinate the approved demo client source before presentation.

## Engineering decisions

### 1. Run the student demo on one EC2 host with Docker Compose

**Requirement.** Provide a reproducible low-complexity demonstration of a Flask application and PostgreSQL database while respecting the project's single-EC2 proposal and educational lab limits.

**Feasible alternatives.**

- **Option A, selected baseline:** one EC2 instance runs Flask and PostgreSQL as Compose services. PostgreSQL is reachable by the app over the internal Compose network. The database port is not published on the host.
- **Option B:** separate application and database EC2 instances in public/private subnets respectively, connected through security-group rules. This adds a host boundary and private database placement but also another instance, network configuration, and operating cost/effort.

**Comparison criteria and technical comparison.**

| Criterion | One EC2 + Compose | Separate application and database EC2 |
| --- | --- | --- |
| Fit with verified B2 demo | High: same two-service Compose model; local app and data workflow are verified | Requires deployment changes and another host not evidenced in the project |
| Network isolation | DB stays off the EC2 host port and on the Compose network; host and container share one failure/security boundary | DB can sit in the private subnet and accept traffic only from an app security group; needs verified private routing and rules |
| Operations | One host and one Compose project to deploy and inspect | More host, network, identity, and failure coordination |
| Availability | One EC2 outage stops both services | Application host failure still stops service; a second host alone does not supply database failover |
| Cost and lab fit | Lower resource count; aligns with current single-instance proposal | More infrastructure and potential lab limits/cost |

**Selected option and reason.** Keep the one-EC2 Compose design for the coursework demo. It follows the proposal, matches the B2 local service arrangement, and is the simplest design supported by current evidence. Docker documents Compose deployment on a single server as a deployment option ([Docker Compose production guide](https://docs.docker.com/compose/how-tos/production/)).

**Limitations and trade-offs.** EC2, Flask, and PostgreSQL failures can make the service unavailable. Compose does not create EC2 high availability. Public HTTP was tested after temporarily authorizing a test workstation `/32`; the rule was removed afterward, so the endpoint is not open to arbitrary clients. A separate DB host should be reconsidered only if isolation, scale, or availability requirements justify it and the team can verify and operate it.

### 2. Use EBS for live PostgreSQL files and S3 for experiment artifacts

**Requirement.** Persist the relational database and keep uploaded experiment files private, retrievable, and versionable.

**Feasible alternatives.**

- **Option A, selected:** mount an EBS filesystem for PostgreSQL's data directory and use S3 object keys for artifacts. Keep the two data classes separate.
- **Option B:** keep database files and artifacts on a single attached EBS filesystem. This avoids an S3 integration but couples artifacts to one host-attached filesystem and loses S3 object versioning/sharing workflow.
- **Option C:** put both database files and artifacts in S3. This is not a direct substitute for PostgreSQL's normal writable data directory: S3 is an object store, whereas PostgreSQL stores a database cluster in a filesystem data directory.

**Comparison criteria and technical comparison.**

| Criterion | EBS for PostgreSQL + S3 for artifacts | EBS for both | S3 for both |
| --- | --- | --- | --- |
| Data interface | Block device formatted/mounted as a filesystem for `PGDATA`; bucket/key/object API for files | Filesystem for both kinds of data | Object API; not a mounted PostgreSQL data directory in this design |
| Failure/recovery | Database snapshot recovery and S3 object versions are separate procedures | One storage dependency and host mount; artifact version/share workflow must be built separately | S3 object versioning helps files but does not replace PostgreSQL's filesystem layout |
| Access | EC2 role controls S3 API access; filesystem access is controlled on the mounted volume | Mostly host/filesystem permissions | IAM/bucket policy controls object operations |
| Evidence | C3 verifies EBS mount, stop/start persistence, snapshot restore, S3 Versioning, denied unsigned access, and presigned retrieval | Not used for C3 artifact testing | Not used for PostgreSQL data |

**Selected option and reason.** Continue with the separated EBS/S3 responsibilities. AWS describes EBS as attachable block storage and S3 as object storage; PostgreSQL documents a database cluster as files in a data directory ([EBS overview](https://docs.aws.amazon.com/ebs/latest/userguide/what-is-ebs.html), [S3 overview](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html), [PostgreSQL database file layout](https://www.postgresql.org/docs/current/storage-file-layout.html)). C3 evidence shows an EBS mount and recovery test, plus private versioned S3 test objects.

**Limitations and trade-offs.** Correct EBS recovery depends on the expected volume being attached, formatted, mounted and writable by PostgreSQL. Snapshots need an ongoing schedule, retention, permissions, and restore testing; one successful restore is not a backup policy. S3 requires explicit app integration and narrowly scoped IAM permissions; the current application does not connect experiment records to objects. The C3 Learner Lab role allowed a tested `GetObject` and denied another action, so permission availability is constrained by the lab.

### 3. Keep PostgreSQL internal to the Compose application host

**Requirement.** Allow Flask to query PostgreSQL while preventing database access from the public Internet.

**Feasible alternatives.**

- **Option A, selected baseline:** PostgreSQL is a Compose service reachable through the project network by service name. Publish only the app's host port. B2 evidence confirms `db:5432` connectivity and no database host port; C3 records database container use with EBS-backed data on EC2.
- **Option B:** place PostgreSQL on a separate private-network host and allow inbound TCP 5432 only from the application security group. Do not allow public client CIDRs.

**Comparison criteria and technical comparison.**

| Criterion | Internal Compose DB | Separate private-network DB |
| --- | --- | --- |
| Public reachability | No host port mapping; Compose network members communicate by service name | Private IP only, if subnet routing and security group rules are configured correctly |
| Isolation boundary | Same EC2 host and lifecycle as Flask | Separate EC2 host/subnet/security group boundary |
| Operational complexity | Lower; current local Compose config is verified | Higher; requires private host/network provisioning, patching, and allowed source rules |
| Failure coupling | App and DB share EC2 host availability | Hosts fail separately, though separate hosts alone do not configure replication or failover |
| Evidence fit | Matches current B2 and C3 evidence | Not implemented or evidenced as deployed |

**Selected option and reason.** Use the internal Compose DB for the demo. Docker's Compose networking gives services a shared project network and service-name discovery. The database port remains internal; do not add `5432` to Compose `ports` or EC2 security-group ingress. The B3 record lists inbound 22 and 80 only. Docker documents published ports as host mappings and warns that unspecified host IPs bind all host interfaces ([Compose networking](https://docs.docker.com/compose/how-tos/networking/), [Compose service ports](https://docs.docker.com/reference/compose-file/services/)). AWS describes security groups as instance-level traffic firewalls ([EC2 security groups](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-security-groups.html)).

**Limitations and trade-offs.** Compose networking reduces accidental external exposure but is not the same as placing a database in a separate private subnet; host compromise exposes both services. C2 verified that external TCP 5432 timed out from the test workstation while HTTP succeeded under a temporary `/32` rule. A move to a private DB host requires a documented requirement and new network evidence.

## Measurement status

**Actual measurement:** C4 measured application-image build time on EC2 on December 19, 2026. On `modelhub-ec2` (`t3.small`, Ubuntu 24.04 LTS, Docker Engine 29.1.3, Compose 2.40.3), with the Python base image pre-pulled and deployed revision `3e739c35a0ed0aef0b84a1c8b6fd09b7c0a3609b`, the no-cache build took **13.124 seconds**. Three warm builds took 0.613, 0.637, and 0.643 seconds; their median was **0.637 seconds**. The no-cache build was 20.60 times the warm median. C4 records the exact commands and timings in [raw EC2 measurements](../C4/evidence/ec2-build-measurement.txt).

**Conditions and limits:** times were measured with `date +%s%N` immediately before and after app-only `docker compose build` commands; the pre-pulled base image digest is recorded in the evidence. This compares one no-cache build with three cached builds on that host. It includes dependency fetch/build/image export time and is not an application startup, request latency, or memory measurement. Local measurements are separately recorded in [C4 Docker improvements](../C4/docker-improvements.md).

**Estimate:** none used. **Opinion:** the observed warm build was faster in this run; the small sample and host-specific cache/CPU/network conditions do not establish a general performance guarantee.

## Single point of failure and recovery limits

- **EC2 failure:** the single host takes both services out of service. EC2 status checks establish a point-in-time host check, not continuous application availability.
- **Flask failure:** an unhealthy or stopped app container blocks the UI/API while PostgreSQL may remain running. Compose health checks and restart behavior help detect/restart processes, but do not provide another serving host.
- **PostgreSQL failure:** experiment reads and writes fail. Container recreation can reuse the data mount, but corrupted or unavailable data requires recovery from a valid backup.
- **Storage failure or mount error:** the database may fail to start or, if mounted incorrectly, risk writing to the wrong filesystem. C3 tested one mounted EBS volume across EC2 stop/start and one snapshot restored to a new volume. Continue to validate mount identity, ownership, snapshot age, and restore results.
- **Availability impact:** no multi-AZ database, second app instance, load balancer, automatic failover, or managed database is in the verified design. The public subnet EC2, IAM, EBS, and S3 evidence do not remove the EC2 single-host dependency.
- **Future improvements:** first document and rehearse snapshot retention and restore; then decide whether a separate private database host or managed database and a multi-instance application tier are justified by availability needs and lab constraints. Do not provision these as part of this documentation task.

## Remaining confirmations

1. **Marwan (C2):** coordinate the client IPv4 source approved for the demo and temporarily allow it only for the presentation check if needed; the test source and temporary rule were removed after the recorded probe.
2. **Ghada (C3):** confirm the ongoing snapshot schedule/retention and least-privilege S3 policy needed for a future application workflow; retain Learner Lab restrictions.
3. **Bassem (C4):** keep the deployment revision, Compose/EBS guard, health, measurement, and no-public-5432 evidence linked; S3 integration remains future work.
4. **Ahmed Kamel (C6):** include the updated B1/C1 links and the C2/C4 limitations in the evidence index and final report.

## References

- [Docker: Use Compose in production](https://docs.docker.com/compose/how-tos/production/)
- [Docker: Networking in Compose](https://docs.docker.com/compose/how-tos/networking/)
- [Docker: Compose service reference, ports](https://docs.docker.com/reference/compose-file/services/)
- [AWS: What is Amazon EBS?](https://docs.aws.amazon.com/ebs/latest/userguide/what-is-ebs.html)
- [AWS: What is Amazon S3?](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html)
- [AWS: EC2 security groups](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-security-groups.html)
- [AWS: IAM roles for applications on EC2](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_switch-role-ec2.html)
- [PostgreSQL: Database file layout](https://www.postgresql.org/docs/current/storage-file-layout.html)
