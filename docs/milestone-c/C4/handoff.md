# C4 team handoff

Draft messages based on December 19, 2026 verification.

## Ghada Hamdy

C4 is running on the existing EBS volume. The EC2 `postgres:16-alpine` image and the live PostgreSQL process both report `postgres` UID/GID `70:70`. After verifying the directory was empty, C4 applied `70:70` and `0700` to the data directory. Docker reports a live bind from `/mnt/modelhub-data/postgres` to `/var/lib/postgresql/data`. Two demo records survived app restart and full container recreation with identical database output. The stack was ready for the EC2 stop/start portion of T3 and the T5 snapshot recovery, and Ghada completed both on December 19 (see the C3 README). [Live mount](evidence/ec2-deployment.txt) · [Recreation evidence](evidence/ec2-persistence.txt)

## Marwan Hossam

The EC2 stack serves HTTP on port `80`, and Docker publishes no PostgreSQL port on the host. The test workstation timed out on the public endpoint. Existing HTTP ingress is scoped to the approved `/32`. Verify the endpoint from that source for the network boundary check. The current public address is shared separately through the approved team channel. [Runtime and ingress evidence](evidence/ec2-deployment.txt)

## Ahmed Kamel

C4 deployment guide, Docker measurements and evidence are indexed under `docs/milestone-c/C4/`. T2 passed on EC2. The T1 create, retrieve and compare workflow passed from the EC2 host over HTTP. External T1 browser access remains unverified from the approved client source. The same two PostgreSQL rows survived container recreation. The Docker evidence covers non-root execution, database-health startup ordering and an EC2 no-cache build of `13.124 s` versus a `0.637 s` cached median. The 30 local PostgreSQL tests passed. Screenshots were rendered offline from captured EC2 HTTP responses. [C4 index](README.md) · [Docker comparison](docker-improvements.md)
