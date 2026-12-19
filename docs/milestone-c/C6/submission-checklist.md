# C6 remaining actions and submission checklist

Owner: Ahmed Kamel. Evidence reviewed 2026-12-19 at `2e2156a0475314a4d68d9e09b19fe8ec7f8793d2`. C6 preparation is complete for the current sources; final submission is not claimed.

## Prepared evidence package

- [x] Consolidate the now-present C1–C5 deliverables with their actual owner/source dates.
- [x] Prepare the [T1–T8 matrix](verification-matrix.md) with objectives, expected/actual results, steps, status and evidence links.
- [x] Use the [actual C1 diagram](../../architecture/modelhub-aws-architecture.md), decisions and C4 measurement instead of the obsolete draft's missing-stage claims.
- [x] Prepare the [technical report](technical-report.md), [14-minute demo](demo-script.md), evidence inventory and contribution/AI attribution.
- [x] Preserve owner source files and verify hashes, links, JSON records and document consistency.

## Outstanding owner actions

| Owner | Action | Evidence needed / current status |
| --- | --- | --- |
| Ahmed El Sayed, C5 | Execute `verify-modelhub-ops.ps1` verbatim in the authorized environment, or document the reviewer's acceptance of the equivalent CLI sequence | Actual timestamp, sanitized inputs/output and exit code. Current live results are equivalent CloudShell observations, not output of the PowerShell script |
| Ahmed El Sayed with Marwan, C5 | Test the approved resource stop/cleanup checklist within lab permissions | C5 explicitly says cleanup was not performed. Record approved actions, remaining billable resources and resulting lab balance; do not delete retained data simply to close a checklist |
| Marwan/Bassem | Coordinate the current demo client/address and demonstrate fresh external access during rehearsal | C2's temporary HTTP rule was removed. C4's older external-pending wording should be read with the later C2 record; no new address/approval is assumed |
| Ghada/Bassem with Ahmed Kamel | Confirm how the assignment's artifact requirement is being satisfied | Separate C3 S3 tests are present; app upload/download linkage is not implemented. Integrate it if required, or record the instructor-approved accepted scope; no approval is fabricated |
| All six owners with Ahmed Kamel | Review the consolidated results and perform the 12–15 minute rehearsal | Actual date, attendance, fresh run/access results, decisions and unresolved items in the [rehearsal record](demo-script.md#actual-rehearsal-record--pending) |
| Ahmed Kamel | Reconcile final report/index/matrix, confirm staff access and perform the actual submission | Reviewed package/revision and Canvas receipt/time. Not performed by this preparation |

Ongoing snapshot scheduling, retention and complete least-privilege policy scope remain limitations to explain. One restore or one allowed/denied action pair does not prove continuous backups or full policy inspection.

## Final hand-in checks

- [ ] Check the original assignment and Canvas page for the precise final deliverables/deadline and whether the standalone S3 workflow is accepted. The separate original project brief and live submission page were not independently supplied for C6.
- [ ] Resolve or accurately retain the script, cleanup and artifact-scope items above. Record real permitted alternatives only when the instructor actually approves them.
- [ ] Conduct the real team review; record all six participants, duration, outcomes and any final changes.
- [ ] Regenerate the report after new evidence arrives. Check approximately 5–10 body pages where required, links, figures, null values, cost assumptions and source dates.
- [ ] Inspect the exact ZIP or Git revision for credentials/private data and verify teaching staff can open the report and evidence. Public source retrieval is not an instructor account-access test.
- [ ] Confirm the submitted Git revision includes the C6 pull request; a pending PR alone is not a merged final submission.
- [ ] Submit one approved package/link on Canvas and retain its receipt. No Canvas submission or team approval occurred for this task.

No AWS resource changes, network authorizations or destructive cleanup were performed by C6. Source-reported December 19 costs and lab observations remain historical; do not represent them as a fresh budget balance.
