# C4 team handoff

Current state for discussion. Fill in verified EC2 runtime results before sending the completed handoff.

## Ghada Hamdy

The C4 override binds /mnt/modelhub-data/postgres to /var/lib/postgresql/data and guards PostgreSQL startup against a missing or mismatched EBS filesystem. The local postgres:16-alpine image reports postgres UID:GID 70:70. Confirm the actual EC2 image identity before applying ownership and mode 0700 to the verified empty directory. The live bind inspection and persistence result are pending. Coordinate T3 EC2 stop/start and T5 recovery once a verified record exists on the EBS-backed deployment.

## Marwan Hossam

The C4 override maps HTTP port 80 to the app and keeps PostgreSQL on the Compose network. Once the live service check passes, share the current address through the approved team channel and confirm readiness for C2 network boundary verification.

## Ahmed Kamel

The local Compose regression and 30 pytest tests passed. The C4 evidence directory contains the recorded local results. EC2 T1 demo and T2 runtime verification, live persistence and deployment screenshots remain pending until the approved Learner Lab session is restored.

[Local verification](evidence/local-verification.txt) · [Deployment guide](deployment-guide.md)
