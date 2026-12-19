# Milestone C evidence

**C6 review:** 2026-12-19. **Owner source baseline:** `2e2156a0475314a4d68d9e09b19fe8ec7f8793d2`. C1–C5 deliverables are now present. [Consolidated C6 package](C6/README.md) · [T1–T8 results](C6/verification-matrix.md) · [Report PDF](C6/technical-report.pdf) / [editable report](C6/technical-report.md) · [14-minute demo](C6/demo-script.md) · [Remaining actions](C6/submission-checklist.md).

| Test coverage | Evidence-review status |
| --- | --- |
| T1 EC2 workflow; T2 cooperation; T3 persistence; T4 S3 versions/access; T5 snapshot recovery; T6 network/IAM; T8 app failure/recovery | Supported within each recorded source scope; see qualifications in the matrix |
| T7 qualifying CLI operations plus reusable automation | Operations supported; live verbatim execution of the PowerShell script not verified |
| Final handoff | Tested cleanup, current demo access coordination, artifact-scope confirmation, real team rehearsal and Canvas receipt remain outstanding |

Use the [C1 diagram](../architecture/modelhub-aws-architecture.md) and [decisions](C1/README.md), with C2/C3/C4/C5 source dates. C2's later successful external check supersedes C4's older external-pending note. The temporary HTTP source rule was removed afterward, so current access is not assumed. S3 is demonstrated separately; app upload/download integration is not implemented. C6 did not rerun AWS operations.

| Stage | Owner | Deliverable |
| --- | --- | --- |
| [C1](C1/README.md) | Yehia Mohamed | Final AWS architecture and engineering decisions |
| [C2](C2/README.md) | Marwan Hossam | EC2 configuration and network boundary tests |
| [C3](C3/README.md) | Ghada Hamdy | IAM, EBS, and S3 integration and recovery |
| [C4](C4/README.md) | Bassem Ayman | EC2 deployment and Docker measurements |
| [C5](C5/README.md) | Ahmed El Sayed | Automation, monitoring, recovery, and costs |
| [C6](C6/README.md) | Ahmed Kamel | Final verification, report, and submission |

Save command outputs and test records in each stage’s `evidence/` folder and screenshots in `screenshots/`. Link each item from the stage README with its date and result.

[Milestone B evidence](../milestone-b/README.md)
