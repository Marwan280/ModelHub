# C6 verification matrix

Owner: Ahmed Kamel. Review date: 2026-12-19. Baseline: `2e2156a0475314a4d68d9e09b19fe8ec7f8793d2`. Source execution dates below are December 18â€“19 as explicitly recorded. Codex reviewed retained evidence for C6; it did not rerun AWS tests. Owner acceptance and final team sign-off remain pending.

**Supported** means the retained evidence supports the stated test scope. **Partial** identifies an additional acceptance step that is not evidenced. A missing live check is not an invented failed test. Source text records are selected/transcribed outputs, not complete raw session logs.

| Test | Objective and owner | Expected result | Actual recorded result | Status | Source execution date |
| --- | --- | --- | --- | --- | --- |
| T1 | EC2 application save/retrieve workflow; Bassem, C4, with Marwan's C2 reachability | The EC2 application saves and retrieves a synthetic experiment, with authorized reachability established | C4 host-side HTTP forms return POST 303 and GET 200 for both saved runs; C2 externally fetched their comparison with HTTP 200. No single external-browser save/retrieve sequence is captured | Supported, recorded HTTP workflow; external browser rehearsal not captured | 2026-12-19 |
| T2 | Flask/PostgreSQL communication, health and logs; Bassem, C4 | Both services healthy; app HTTP success, DB connectivity and matching schema | C4 records app/db healthy, Alembic head `4a1f02b3c710`, PostgreSQL 16.16, internal DB port and startup logs. Post-EC2-start record shows both healthy and HTTP 200 | Supported, recorded EC2 scope | 2026-12-19 |
| T3 | Persistence after container recreation and EC2 stop/start; Ghada/Bassem, C3/C4 | Original IDs and values remain after both lifecycle events | C4 includes changed container IDs and identical ordered SQL output; C3 and C4 post-start records show the original EBS mount and original two SQL rows | Supported for both events | 2026-12-19 |
| T4 | Previous S3 object version and controlled access; Ghada, C3 | Earlier content can be retrieved; unsigned request denied and authorized retrieval succeeds | Two training.log versions, recovered artifact_version=1, unsigned AccessDenied and successful expected JSON are captured. Five-minute link duration is owner-reported | Supported, standalone storage workflow | 2026-12-18 |
| T5 | EBS snapshot recovery; Ghada, C3 | Clean source shutdown, separate restored volume, matching records | Snapshot and restored-volume evidence plus isolated PostgreSQL 16.16 query return the same two IDs/metrics; restored test volume detachment is captured | Supported for demonstrated records | 2026-12-19 |
| T6 | One allowed/two blocked network paths plus IAM; Marwan/Ghada, C2/C3 | Approved HTTP succeeds; unapproved SSH and external DB blocked; allowed/denied workload calls recorded | C2 records TCP 80/HTTP 200 success with 22/5432 timeouts from the same source after temporary HTTP-only approval. C3 records GetObject 200 and Account-service denial 403 | Supported within recorded paths/actions | 2026-12-19 network; 2026-12-18 IAM |
| T7 | Three qualifying CLI operations across two services and reusable script; Ahmed El Sayed, C5 | Actual CLI results and a tested reusable sequence with identity/error handling | C5 records five operation results across EC2, CloudWatch and S3. A PowerShell script is present, but the source explicitly says equivalent CloudShell commands were used instead of running it verbatim | Partial: operation coverage supported; live script execution not verified | 2026-12-19 observations; script execution Not verified |
| T8 | Controlled failure, diagnosis and recovery; Ahmed El Sayed, C5 | App outage observed, scoped cause/logs inspected, healthy workflow restored without changing DB records | C5 records app-only stop/restart, curl status 000 during outage, both services healthy and HTTP 200 after recovery; repeat run counts and row-ID hash match | Supported for controlled app-container interruption | 2026-12-19 |

## T1 â€” save and retrieve on EC2

Inputs: deployed revision `3e739c35a0ed0aef0b84a1c8b6fd09b7c0a3609b`; project `ModelHub C4 Persistence Demo`, ID `7e3507ff99d3446fa6bf3904b7b08b2e`. Steps: create project and baseline/tuned runs through HTTP forms, retrieve both run pages and compare Accuracy, then verify access from the approved external client.

Actual: [C4 form/request record](../C4/evidence/ec2-persistence.txt) contains successful creation/retrieval on the EC2 host. [C2 external record](../C2/evidence/external-network-verification-2026-12-19.txt) contains HTTP 200 with both classifiers and 82.0%/91.0%, but creates no new records. [Screenshot provenance](../C4/evidence/screenshot-provenance.txt) states the C4 UI screenshots were rendered offline from EC2 response captures. They must not be presented as screenshots of an external browser session.

The combined records support the EC2 HTTP workflow. During the team rehearsal, record a complete save/retrieve sequence from the approved external browser as a stronger live-demo check. Its absence is a rehearsal limitation; the original T1 criterion does not separately require a single browser session. No fresh browser outcome is invented here.

## T2 â€” service cooperation and health

Steps: on the already authorized host, inspect the deployed Compose stack, both container health values, schema revision, Flask HTTP response and selected startup logs. Expected: both healthy, no published DB port, successful SQL cooperation. Actual: [runtime record](../C4/evidence/ec2-deployment.txt) and [post-start check](../C4/evidence/ec2-post-restart-check.txt) meet these observations. App UID/GID 999:999 and DB UID/GID 70:70 are recorded.

Source C4/C5 logs show HTTP requests and PostgreSQL accepting connections; C6 did not collect a fresh current health result. Healthchecks are defined in [base Compose](../../../compose.yaml) and inherited by [the EC2 override](../../../compose.ec2.yaml).

## T3 â€” both persistence events

Steps: compare baseline rows with rows after full Compose recreation, then after EC2 stop/start; verify original EBS volume/mount. Expected and actual: project ID and both experiment IDs/metrics match. [C4 recreation evidence](../C4/evidence/ec2-persistence.txt) includes before/after container IDs and `cmp` success. [C3 stop/start evidence](../C3/evidence/postgres-persistence-recovery.txt) and [C4 post-start output](../C4/evidence/ec2-post-restart-check.txt) establish the second event.

Tuned run ID `089dca677ae446a58eeaf1efa947b468`: accuracy 0.91, loss 0.29. Baseline run ID `cfbfcb0d45e342b19d834a16a159c151`: accuracy 0.82, loss 0.48. F1 is NULL/unrecorded in C3 captures; do not substitute values from B2 or B6. Automatic recovery after every possible host failure is not established.

## T4 â€” object version and access

Steps: review versions of `experiments/training.log`, select the earlier object version, inspect its content, then compare unsigned denial and temporary authorized JSON retrieval. Expected and actual: [two versions](../C3/screenshots/08-s3-object-versions.png), [earlier artifact_version=1](../C3/screenshots/09-s3-recovered-version.png), [AccessDenied](../C3/screenshots/10-s3-unsigned-access-denied.png), [expected JSON](../C3/screenshots/11-s3-presigned-access.png). [Owner procedure and source dates](../C3/README.md#s3-artifact-storage-r5-t4).

The signed URL itself is intentionally excluded. Its five-minute lifetime is owner-reported, not independently derivable from the cropped response. The test uses standalone C3 sample files, not files linked by the ModelHub application to a database experiment.

## T5 â€” restored database

Steps: review clean shutdown, completed source snapshot, new restored volume identification and isolated PostgreSQL query. Expected and actual: recovered original IDs/accuracy/loss from the separate volume. [Clean shutdown](../C3/screenshots/18-postgres-clean-shutdown.png), [snapshot](../C3/screenshots/19-ebs-recovery-snapshot.png), [restored volume](../C3/screenshots/24-restored-volume-identified.png), [restored rows](../C3/screenshots/25-postgres-rows-from-restored-volume.png), [detachment](../C3/screenshots/26-restored-volume-detached.png).

Source snapshot `snap-09aa2c0f03c1f30fb` and restored volume `vol-0e4044c72f4e66563` are linked by [the selected recovery record](../C3/evidence/postgres-persistence-recovery.txt). One successful restore does not establish a backup schedule, a measured recovery-time objective, deletion of the detached test volume or full cleanup.

## T6 â€” network boundaries and IAM

Steps: classify test source against attached ingress rules, use successful HTTP as a same-host reachability control, compare TCP 22/5432 outcomes, and review workload allowed/denied calls. Actual: [C2 record](../C2/evidence/external-network-verification-2026-12-19.txt) dates the controlled test at 18:41:36 UTC and removal of temporary HTTP ingress at 18:42:25 UTC. Approved external HTTP reached the correct saved comparison; unapproved SSH and external DB connections timed out.

[C3 workload output](../C3/evidence/iam-workload-results.txt) records `s3:GetObject` HTTP 200 and `account:GetRegionOptStatus` HTTP 403/AccessDeniedException. This is a different-service denial, not proof of a custom least-privilege S3 policy. Full policy inspection was denied by the lab. C2 does not separately capture a same-window successful SSH probe from the SSH-authorized source; the historical B3 SSH record is additional context, not that missing control. Current demo ingress must be coordinated because the temporary source was removed.

## T7 â€” CLI and reusable automation

Steps: use the authorized account, Region and instance/bucket/prefix inputs; verify caller account; capture qualifying CLI results and run the reusable sequence with exit/error handling. Actual: [operations.json](../C5/evidence/operations.json) records five successful observations: EC2 description/status, CloudWatch metrics, S3 versioning and versions. [Prepared script](../../../scripts/verify-modelhub-ops.ps1) checks identity before querying and reports errors.

The [C5 owner record](../C5/README.md#reusable-read-only-checks) explicitly distinguishes equivalent live CloudShell operations from the unexecuted PowerShell script. Its JSON is a selected observation record, not raw output from that script. Acceptance action: Ahmed El Sayed records a verbatim run in an authorized environment, including inputs with secrets redacted, timestamp, results and exit status; alternatively record explicit reviewer acceptance of equivalent CLI evidence. C6 does not invent either result.

## T8 â€” app-only interruption and recovery

Steps: capture baseline health/data IDs, stop only the authorized test app, verify endpoint failure while DB stays healthy, restart app and verify healthy services/HTTP/data identity. Expected and actual: [failure/recovery record](../C5/evidence/failure-recovery.txt) and [structured observations](../C5/evidence/operations.json) contain two controlled tests; the repeat at 13:28:11â€“13:28:30 UTC returned HTTP 200 after recovery with unchanged two project cards/two experiment links and the same row-ID SHA256.

Curl `000` is an outage/no-response indicator, not a server HTTP status code. The earlier `sample-1` 404 lacks a baseline check and proves neither data loss nor persistence for that particular record. The test supports app-container recovery; it does not claim EC2/database failure recovery or operational cleanup.
