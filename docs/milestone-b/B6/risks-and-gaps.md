# B6 evidence review, restrictions and remaining gaps

The local rehearsal was reviewed on December 18, 2026 for Ahmed Kamel. This register also links evidence merged before B6 integration. B6 used the local Docker environment.

| Input | Available evidence | Gap / next action |
| --- | --- | --- |
| B1 — Yehia Mohamed | [Proposal](../../milestone-a/ModelHub_Milestone_1_Proposal.pdf), [B3 network baseline](../B3/README.md#network-configuration) | Missing dedicated B1 delivery, dated architecture/account/region baseline and owner verification. Ask Yehia for evidence; do not equate the proposal with deployed architecture. |
| B2 — Bassem Ayman, 2026-12-17 | [Run and test index](../B2/README.md), [synthetic UI workflow](../B2/evidence/browser-workflow.txt), [persistence](../B2/evidence/lifecycle.txt) | Historical results belong to B2. B6 observations are recorded separately. |
| B3 — Marwan Hossam, 2026-12-17 | [VPC/EC2 index with seven console captures](../B3/README.md), [SSH verification](../B3/evidence/ssh-verification.txt), [handoff](../B3/handoff.md) | Use the [later C2 checks](../../milestone-c/C2/README.md) for the December 19 external test. Confirm the approved client before the demo. |
| B4 — Ghada Hamdy, report dated 2026-12-18 | [IAM/storage handoff](../B4/README.md), [report](../B4/ModelHub-B4-IAM-and-Storage-Report-Revised.pdf), [checklist](../B4/ModelHub-B4-Requirement-Checklist.md), [profile attachment](../B4/screenshots/01-instance-profile-attachment.jpg), [SSH role check](../B4/screenshots/02-role-verification-ssh.png) | Source records LabInstanceProfile association and LabRole identity. Milestone C separately records the [allowed and denied workload actions](../../milestone-c/C3/README.md#iam-workload-verification-r3). |
| B5 ? Ahmed El Sayed | [Merged B5 CLI, cost and lab balance record](../B5/README.md) | Owner-account EC2 output is available. The supplied PowerShell script was syntax-checked. |
| B6 — Ahmed Kamel | [Demo and runbook](README.md) | Team review attendance, date and sign-off Not verified. Arrange the review and append its real outcome. |

## Lab restrictions and technical risks

Use the authorized educational account and synthetic test data. Report any blocked lab operation with its observed error and the accepted alternative, where applicable.

| Risk or restriction | Evidence / practical mitigation |
| --- | --- |
| Ghada's lab console opened a different AWS account; CLI was unavailable in her SSH shell | [B4 report](../B4/ModelHub-B4-IAM-and-Storage-Report-Revised.pdf). IMDSv2 established role name only. Confirm approved project-account access with the team leader for C3; never copy lab credentials between accounts. |
| Role identity does not prove permission scope | Preserve B4 identity evidence. Obtain effective policy and permitted allowed/denied tests from the owner in C3. Proposed S3 actions are a design, not granted access. |
| Local data depends on one Docker host and volume | Use the same Compose project and credentials; stop without removing volumes. B2 recreation evidence is not a backup or host-loss recovery test. [C3 snapshot restoration](../../milestone-c/C3/README.md#postgresql-persistence-and-snapshot-recovery) was tested separately. |
| Local HTTP and loopback bindings are unsuitable evidence of EC2 deployment | Keep B6 local. [C4 deployment](../../milestone-c/C4/README.md) and [C2 network checks](../../milestone-c/C2/README.md) document the AWS endpoint and boundary tests. |
| Storage verification scope | The local B6 rehearsal exercises experiment metadata. [C3](../../milestone-c/C3/README.md) separately documents S3 versioning, temporary access and EBS recovery. |
| B1 and team review pending | Add the dated B1 baseline and record actual team attendance and review decisions. |
| Credentials or private data in evidence | Use only synthetic records. Keep random local secrets in ignored configuration; avoid full container inspection/config output in logs, metadata credentials, private keys and presigned URLs. Preserve existing evidence without copying sensitive values into new records. |
| Build depends on image/package network access | Allow the initial pulls to finish; diagnose Docker/registry connectivity if they fail. Save the actual error rather than claiming startup passed. |

The original rehearsal archive lacked Git metadata. The [B6 repository evidence](README.md#original-evidence-capture) records its command scope. The [B5 lab balance](../B5/README.md#7-initial-cost-assumptions-and-lab-balance) is a dated checkpoint observation.
