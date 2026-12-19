# C6 evidence review and chronology

Prepared for Ahmed Kamel with Codex assistance on 2026-12-19. Source baseline: `2e2156a0475314a4d68d9e09b19fe8ec7f8793d2`. This review supersedes the earlier local report based on `8dc4f34`; do not submit that obsolete draft with statements that C1/C2/C4/C5 are missing.

## Source-backed deliverables

| Owner and stage | Current input | C6 conclusion |
| --- | --- | --- |
| Yehia Mohamed, C1 | [Architecture diagram](../../architecture/modelhub-aws-architecture.md), [three decisions and measurement context](../C1/README.md) | Present. Single EC2 design, storage roles, DB isolation and limitations are explicit. December 19 is the PR #12 documentation merge date, not a fresh C1 AWS execution date |
| Marwan Hossam, C2 | [Final network index](../C2/README.md), [December 19 external record](../C2/evidence/external-network-verification-2026-12-19.txt) | Allowed HTTP and blocked 22/5432 recorded. Temporary HTTP source removed afterward |
| Ghada Hamdy, C3 | [IAM/storage/recovery index](../C3/README.md), three text records and 26 screenshots | S3 previous-version/access and EBS restore supported; full IAM policy scope and app artifact integration remain limited |
| Bassem Ayman, C4 | [Deployment/configuration](../C4/README.md), [guide](../C4/deployment-guide.md), [runtime](../C4/evidence/ec2-deployment.txt), [persistence](../C4/evidence/ec2-persistence.txt), [measurement](../C4/docker-improvements.md) | Services, EBS guard, HTTP workflow, recreation and numerical comparison now documented |
| Ahmed El Sayed, C5 | [Operations/monitoring/cost index](../C5/README.md), [observations](../C5/evidence/operations.json), [recovery](../C5/evidence/failure-recovery.txt), [script](../../../scripts/verify-modelhub-ops.ps1) | Qualifying operations and recovery present. Script was not run verbatim; cleanup checklist was not executed |
| Ahmed Kamel, C6 | [Matrix](verification-matrix.md), [report](technical-report.md), [demo](demo-script.md), [submission checklist](submission-checklist.md) | Consolidated review prepared; real rehearsal, staff access and Canvas submission remain unverified |

## Chronology resolves apparent contradictions

1. B2/B3 establish the earlier local and AWS baseline. B6 records the separate December 18 local UI save/retrieve rehearsal.
2. C4 records the EC2 workflow, healthy services and container recreation on December 19. Its deployed revision is `3e739c35a0ed0aef0b84a1c8b6fd09b7c0a3609b`, distinct from this documentation review baseline.
3. C3 records original-volume remount and matching database rows after EC2 stop/start, plus recovery from a separate restored volume. C4's 13:54–13:59 UTC follow-up confirms healthy services and host HTTP 200.
4. C5 records app-only recovery at 13:01 and 13:28 UTC, with the latter retaining the same row-ID hash and counts. The earlier `sample-1` 404 had no baseline and must not be described as data loss.
5. C2's later 18:41:36 UTC external HTTP test succeeds after a temporary workstation `/32` is approved. SSH/DB probes fail from that source. At 18:42:25 UTC, the temporary HTTP rule is removed. This newer record supersedes the older C4 wording that external access is still pending, without rewriting the historical C4 result.
6. C1/B1 documentation was merged in PR #12 on December 19 and uses the C2/C3/C4 sources. C5 documentation is now present too. There is no basis to keep the old C6 claim that these stages are empty stubs.

## Evidence quality and scope

- Original owner files remain unchanged. [Source manifest](evidence/source-manifest.csv) records original paths, sizes, baseline SHA and SHA256; hashes identify the reviewed files, not independent AWS authenticity.
- C3/C4/C5 selected text/JSON records are transcriptions or summaries. Screenshots corroborate the strongest SQL and S3 claims, but do not turn every summary into an unedited raw terminal log.
- [C4 screenshot provenance](../C4/evidence/screenshot-provenance.txt) describes UI images rendered offline from fetched EC2 responses. The C2 external request is separate network evidence, not a captured external browser form submission.
- C3 S3 artifacts use `c3-demo-001`; no application foreign key or artifact upload route links them to a PostgreSQL experiment. The [artifact page](../../../app/templates/artifacts.html) still says storage integration is planned.
- C3 verifies S3 GetObject and an unrelated Account-service denial. Policy inspection was restricted. This supports those actions, not a claim of complete least privilege or a denied S3 prefix test.
- The C4 EBS guard and `scripts/check-ec2-storage.sh` now address the earlier unverified startup-mount protection. Review the actual checked-in implementation; do not repeat the old claim that no guard exists.
- C5's actual cloud operations span EC2, CloudWatch and S3. Its prepared PowerShell script and equivalent CloudShell output must remain separately attributed. Script syntax verification does not establish a successful live invocation.
- Cost figures are source estimates/account-wide observations. C6 does not certify current prices or allocate all account charges to ModelHub. Resource cleanup and current Academy balance are not verified.

## Remaining acceptance items

The [checklist](submission-checklist.md) assigns C5's script execution and tested cleanup, live demo source coordination, the application-artifact scope decision, actual team rehearsal, final report reconciliation and submission access/receipt. No fabricated approval or approved alternative is used to close a gap.

No AWS calls, new SSH sessions, network-rule changes, storage mutations, public signed links or resource deletion occurred for C6. The review retains only synthetic data and contributor attribution; credentials/private keys/cookies and local environment files are excluded.
