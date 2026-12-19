# C3 IAM, storage, and recovery

**Owner** Ghada Hamdy · **Work recorded** December 18–19, 2026 · **Environment** AWS Academy Learner Lab

Ghada prepared the EBS data volume for PostgreSQL, demonstrated private and versioned S3 artifact storage, and verified an allowed and a denied AWS action from the EC2 workload role. The C4 demo records survived container recreation and EC2 stop/start. Both records were also recovered from an EBS snapshot. [B4 IAM and storage plan](../../milestone-b/B4/README.md) · [C4 deployment](../C4/README.md)

## EC2 and EBS setup (R4)

Ghada verified that `modelhub-ec2` (`i-0b698b3dd4f5bb49d`) was running in `us-east-1a` with all three status checks passing. She created `modelhub-postgres-data`, a separate 10 GiB `gp3` volume (`vol-0b1fa1e0d08a2b20a`), and attached it to the instance in the same Availability Zone. [EC2 instance](screenshots/01-ec2-instance.png) · [Volume creation](screenshots/02-ebs-volume-created.png) · [Volume attachment](screenshots/03-ebs-volume-attached.png)

| Check | Actual result |
| --- | --- |
| Disk identification | Ubuntu reported the new EBS volume as `/dev/nvme1n1` with the matching serial `vol0b1fa1e0d08a2b20a`. The disk was empty before formatting. |
| Filesystem and mount | Formatted as `ext4` with label `modelhub-data` and UUID `f2b8ac4b-81cc-4cb9-ae0f-7580ee2bb1e9`. Both `lsblk` and `df -h` showed the filesystem mounted at `/mnt/modelhub-data`. |
| Startup mount configuration | Added the filesystem UUID to `/etc/fstab` and reloaded systemd. Configuration validation reported zero errors or warnings. After EC2 stop/start, `findmnt` and `lsblk` confirmed that Ubuntu mounted the original data volume at `/mnt/modelhub-data`. |
| PostgreSQL path | Created `/mnt/modelhub-data/postgres` on the mounted filesystem. It was owned by `root:root` with mode `0755` at initial setup. Bassem later reported that the deployed PostgreSQL process runs with UID/GID `70:70` and that the EBS bind mount was verified. |

[Ubuntu disk, format, mount, and directory output](evidence/ebs-terminal-output.txt)

## S3 artifact storage (R5, T4)

Ghada created `modelhub-c3-artifacts-7m4q2k` in `us-east-1` and confirmed that Versioning and Block Public Access were enabled in the Console. She created the `experiments/` prefix for the synthetic demo. [Bucket creation](screenshots/04-s3-bucket-created.png) · [Artifact prefix](screenshots/05-s3-experiments-folder.png)

| Check | Actual result | Evidence |
| --- | --- | --- |
| Upload and download | Uploaded `training.log` and `results.json` under `experiments/` with two successes and zero failures. The downloaded files showed `artifact_version=1` in the log and the synthetic experiment `c3-demo-001` in the JSON. | [Initial upload](screenshots/06-s3-initial-upload.png) |
| Versioning and recovery | Uploaded the modified log to the same key, `experiments/training.log`. S3 listed two distinct versions. Ghada downloaded the earlier version and confirmed it contained `artifact_version=1`. | [Second upload](screenshots/07-s3-second-log-upload.png) · [Version history](screenshots/08-s3-object-versions.png) · [Recovered log](screenshots/09-s3-recovered-version.png) |
| Controlled access | In a private browser window, the unsigned object URL for `results.json` returned `AccessDenied`. A five-minute presigned URL opened the expected JSON. | [Unsigned request denied](screenshots/10-s3-unsigned-access-denied.png) · [Presigned request succeeded](screenshots/11-s3-presigned-access.png) |

The older log version shown in the screenshots was uploaded at 22:43:58 Cairo time. The newer version was uploaded at 22:53:43 that day. Both Version IDs are visible in the version history.

## IAM workload verification (R3)

The EC2 workload used the existing `LabInstanceProfile` and `LabRole`. From the Ubuntu SSH session, Ghada used the installed AWS SDK for Python, Boto3 1.34.46. It reported `iam-role` as the credential source and STS confirmed the caller was `LabRole/i-0b698b3dd4f5bb49d`.

| Test | Actual result |
| --- | --- |
| `s3:GetObject` on `experiments/results.json` | **Allowed.** HTTP `200` and experiment ID `c3-demo-001`. |
| `account:GetRegionOptStatus` for `us-east-1` | **Denied.** HTTP `403` and `AccessDeniedException`. AWS reported that no identity-based policy allows the action. |

The Console listed four AWS-managed and three customer-managed policies on `LabRole`. Learner Lab denied `iam:GetPolicy` when Ghada opened a customer-managed policy and also denied `access-analyzer:ListPolicyGenerations` in the Console session. The two workload API calls above provide the IAM evidence for T6. [Role policy list](screenshots/12-iam-attached-policies.png) · [Access Analyzer restriction](screenshots/13-iam-policy-generation-denied.png) · [Policy inspection restriction](screenshots/14-iam-policy-read-denied.png) · [Workload test output](evidence/iam-workload-results.txt)

## PostgreSQL persistence and snapshot recovery

| Test | Actual result |
| --- | --- |
| T3 · PostgreSQL persistence | **Passed.** Bassem reported that the demo records survived container recreation on PostgreSQL 16.16. In the December 19 stop/start test, Ubuntu mounted `vol-0b1fa1e0d08a2b20a` at `/mnt/modelhub-data` after startup. PostgreSQL accepted connections and returned the same project ID, run IDs, and values as the baseline. |
| T5 · Snapshot recovery | **Passed.** PostgreSQL logged a clean shutdown at 11:46:33 UTC. Snapshot `snap-09aa2c0f03c1f30fb` was taken while EC2 was stopped and restored to `vol-0e4044c72f4e66563`. An isolated PostgreSQL 16.16 container used the restored volume at `/mnt/modelhub-recovery` and returned the same project ID, run IDs, and values. |

The baseline, post-start, and restored PostgreSQL queries all returned the two runs below for `ModelHub C4 Persistence Demo` (project ID `7e3507ff99d3446fa6bf3904b7b08b2e`).

| Run | Run ID | Accuracy | Loss |
| --- | --- | --- | --- |
| C4 tuned classifier | `089dca677ae446a58eeaf1efa947b468` | 0.91 | 0.29 |
| C4 baseline classifier | `cfbfcb0d45e342b19d834a16a159c151` | 0.82 | 0.48 |

The EC2 console confirmed that the restored test volume `vol-0e4044c72f4e66563` was detached after verification.

[December 19 terminal and console evidence for T3 and T5](evidence/postgres-persistence-recovery.txt)

### December 19 screenshots

| Step | Captures |
| --- | --- |
| Baseline | [PostgreSQL rows before stop/start](screenshots/15-postgres-baseline-query.png) · [Narrow terminal view of the baseline query](screenshots/16-postgres-baseline-query-narrow.png) |
| Preflight and shutdown | [Shell commands entered at the `psql` prompt](screenshots/17-psql-shell-command-error.png) · [Clean PostgreSQL shutdown](screenshots/18-postgres-clean-shutdown.png) |
| Snapshot | [10 GiB snapshot in the EC2 console](screenshots/19-ebs-recovery-snapshot.png) |
| EC2 startup | [Original volume mounted after startup](screenshots/20-ebs-mount-after-ec2-start.png) · [Unsupported Compose `--wait` flag](screenshots/21-compose-start-wait-flag-error.png) · [Containers started manually](screenshots/22-manual-container-start.png) |
| T3 query | [PostgreSQL accepting connections and returning both original rows](screenshots/23-postgres-rows-after-ec2-start.png) |
| T5 restore and query | [Restored volume identified in Ubuntu](screenshots/24-restored-volume-identified.png) · [Both rows returned by the isolated PostgreSQL container](screenshots/25-postgres-rows-from-restored-volume.png) |
| Cleanup | [EC2 console confirms the restored volume was detached](screenshots/26-restored-volume-detached.png) |

AWS console screenshots are excerpts from the original captures. The shared evidence excludes the console sign-in banner and the presigned URL.
