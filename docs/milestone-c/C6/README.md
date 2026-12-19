# C6 final verification and submission review

**Owner:** Ahmed Kamel. **Evidence review:** 2026-12-19, Africa/Cairo. **Source baseline:** `2e2156a0475314a4d68d9e09b19fe8ec7f8793d2` on `main`.

C1â€“C5 now contain substantive deliverables. This C6 package reconciles their actual records, replacing the earlier local draft that described those phases as missing. Six T1â€“T8 criteria are supported within their recorded scope; T1 and T7 retain explicit acceptance qualifications. Cloud operations were not rerun for C6. Team rehearsal, the tested cleanup checklist and final submission remain unverified.

| C6 deliverable | Location | Result |
| --- | --- | --- |
| Test objectives, steps, expected/actual results, owners, source dates and links | [T1â€“T8 matrix](verification-matrix.md) | T1/T2/T3/T4/T5/T6/T8 supported within their recorded scope; T7 partial for unverified script execution |
| Source inventory, chronology, restrictions and evidence quality | [Evidence review](evidence-review.md), [source manifest](evidence/source-manifest.csv) | Original C1â€“C5 evidence retained and hashed |
| Technical report with architecture, decisions, measurement and costs | [Six-page PDF](technical-report.pdf), [editable report](technical-report.md) | Review report; no claim that every acceptance item is complete |
| Presentation script and exact read-only verification commands | [14-minute demo and rehearsal record](demo-script.md) | Prepared; real attendance/outcome pending |
| Remaining owner actions and submission access | [Submission checklist](submission-checklist.md) | Named actions and evidence needed to close them |
| Contributor and AI attribution | [Contribution log](../../contributions.md) | Records source dates and preparation separately |
| C6 checks | [Review record](evidence/review-record.json), [validation results](evidence/validation-results.json) | Repository links, source hashes, JSON consistency and document checks |

## What changed since the earlier draft

- C1 now supplies the [final diagram](../../architecture/modelhub-aws-architecture.md), three engineering decisions and the C4 measurement reference.
- C2 records external HTTP 200 under a temporary approved `/32`, with TCP 22/5432 blocked from that source and the temporary rule subsequently removed.
- C4 supplies `compose.ec2.yaml`, the EBS startup guard, healthy service records, form save/retrieve results, container recreation and build timings.
- C5 supplies account-matched CLI observations and an app-only failure/recovery record. Its reusable PowerShell script is prepared but was not run verbatim against AWS; cleanup was not performed.

## Completion boundaries

T1 combines successful EC2 host-side HTTP form submission/retrieval with a later external comparison fetch. It supports the recorded EC2 workflow; a single external-browser save/retrieve sequence remains a live-demo rehearsal item, not an invented failed test. T7 has qualifying CLI observations and a reusable script, but no verbatim live script execution record. Retain this distinction during final review.

S3 versions and private access were demonstrated separately from ModelHub. The application has no implemented artifact upload/download linkage. Do not describe that integration as working. Full IAM policy inspection was restricted in the lab. No current public endpoint, fresh lab balance, instructor approval, live team rehearsal or Canvas receipt is implied.

The [demo script](demo-script.md) shows safe local preparation plus read-only EC2 verification commands for an already authorized host. No new AWS mutations, credentials, network rules or deletion commands are introduced by C6.
