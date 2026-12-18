# B4 IAM and storage plan

Ghada Hamdy, draft for review.

[B4 report with verification screenshots (PDF)](ModelHub-B4-IAM-and-Storage-Report-Revised.pdf) · [Editable report (Word)](ModelHub-B4-IAM-and-Storage-Report-Revised.docx) · [Requirement checklist](ModelHub-B4-Requirement-Checklist.md)

## EC2 and IAM evidence

| Item | Handoff detail |
| --- | --- |
| Instance | `modelhub-ec2` (`i-0b698b3dd4f5bb49d`) |
| Region and Availability Zone | `us-east-1` / `us-east-1a` |
| Learner Lab | Marwan Hossam's approved project lab |
| Instance profile | `LabInstanceProfile` |
| Verified workload role | `LabRole` |

Marwan's EC2 console screenshot shows the message “Successfully attached LabInstanceProfile to instance i-0b698b3dd4f5bb49d.” [Instance profile attachment screenshot](screenshots/01-instance-profile-attachment.jpg) · [B3 handoff and EC2 evidence](https://github.com/Marwan280/ModelHub/blob/0ed26fa/docs/milestone-b/B3/README.md)

Marwan shared the result of this earlier AWS CLI check on `modelhub-ec2` in `us-east-1`.

```bash
aws sts get-caller-identity --query Arn --output text
```

Returned ARN with the account ID redacted:

```text
arn:aws:sts::<account-id>:assumed-role/LabRole/i-0b698b3dd4f5bb49d
```

The assumed role and instance session in the ARN confirm that the EC2 workload used `LabRole`. [AWS STS command reference](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)

On December 18, 2026, Ghada connected to `modelhub-ec2` over SSH as `ubuntu` and checked the attached IAM role through the EC2 Instance Metadata Service (IMDSv2). Her terminal screenshot shows `LabRole`. A separate metadata check over SSH returned the instance ID `i-0b698b3dd4f5bb49d`. [SSH role verification screenshot](screenshots/02-role-verification-ssh.png) · [AWS instance metadata guide](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html)

## IAM matrix

| Identity | Required access | Status |
| --- | --- | --- |
| Marwan, project lab operator | Inspect the team EC2 instance and associate the approved instance profile | Profile association confirmed by the EC2 console |
| Ghada, B4 reviewer | Review the association and workload identity using the team-approved access method | Confirmed `LabRole` over SSH. Marwan supplied the association evidence. |
| Application on EC2 | Upload and read project artifacts with `s3:PutObject` and `s3:GetObject` on the project artifact prefix | Proposed for C3 |
| Authorized storage tester | Read previous versions with `s3:GetObjectVersion` on the artifact prefix and list versions with `s3:ListBucketVersions` on the project bucket, restricted to the artifact prefix | Proposed for C3 |

## PostgreSQL on EBS

Bassem's B2 stack mounts the local `postgres-data` named volume at `/var/lib/postgresql/data` in the `db` service. PostgreSQL is internal to the Compose network. Bassem recreated both containers and confirmed that the two synthetic experiment records retained their IDs and metrics. This workflow is the baseline for the C3 storage checks. [B2 handoff](../B2/handoff-b3.md) · [Lifecycle evidence](../B2/evidence/lifecycle.txt)

After reviewing the merged B2 Compose configuration, Bassem confirmed the three paths below with Ghada. For C3 and C4, the team plans a separate `gp3` data volume in `us-east-1a`, where `modelhub-ec2` runs. Bassem will configure the PostgreSQL bind mount for the EC2 deployment in C4. The local B2 Compose workflow uses the `postgres-data` named volume. [B3 deployment handoff](https://github.com/Marwan280/ModelHub/blob/0ed26fa/docs/milestone-b/B3/handoff.md)

| Setting | Local B2 baseline | Agreed EC2 setup |
| --- | --- | --- |
| EBS mount point | Local Docker storage | `/mnt/modelhub-data` |
| Storage source | `postgres-data` named volume | `/mnt/modelhub-data/postgres` on the separate EBS volume |
| Volume target in `db` | `/var/lib/postgresql/data` | `/var/lib/postgresql/data` |

Before starting PostgreSQL in C3, verify the EBS volume is mounted and that the database process can write to the host directory. Reuse [Bassem's demo runs and query](../B2/local-run.md#create-and-compare-two-runs) to record the project and run IDs and the baseline and tuned accuracies (82.0% and 91.0%). Check the same EC2 records after container recreation and, if permitted, after EC2 stop/start. Stop PostgreSQL cleanly for the snapshot, restore the snapshot to a separate volume, and verify the same sample records from the restored data.

## Experiment artifacts in S3

Plan a private project bucket with S3 Versioning and Block Public Access enabled. Ghada and Bassem agreed to prepare synthetic `training.log` and `results.json` files for the demo. Store them under the corresponding project and experiment IDs. In C3, upload two revisions of a sample file, retrieve the earlier version, and verify that an authorized user can download it using the workload role or a short-lived presigned URL.

## B4 handoff to Ahmed Kamel

- [x] Document the instance profile association and the EC2 role identity verification result.
- [x] Include or link the attachment and role verification screenshots in the handoff.
- [x] Use Bassem's verified database path and persistence test as the basis for the EBS plan.
- [x] Record agreement with Bassem on the EC2 host path and the experiment files planned for S3.
- [ ] Share the B4 note and evidence with Ahmed Kamel for the Milestone B evidence index.
