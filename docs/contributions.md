# Contribution log

Record individual contributions using dates and links to commits, pull requests, or verification evidence. The [proposal](milestone-a/ModelHub_Milestone_1_Proposal.pdf) records the six team roles.

| Date | Team member | Technical contribution | Commit, PR, or evidence |
| --- | --- | --- | --- |
| 2026-12-17 | Bassem Ayman (`bassemelmaleh`) | B2. Built and ran an isolated Compose stack, fixed a Gunicorn startup error, recorded two synthetic runs and their persistence, ran the full pytest suite, verified the final demo on localhost:8080, and documented local operation and the B3 handoff. | [B2 evidence and handoff](milestone-b/B2/README.md) |
| 2026-12-17 | Marwan Hossam (`Marwan280`) | B3. Configured the ModelHub VPC, public and private routing and security group, launched the Linux EC2 instance, and verified its health and SSH access. | [B3 evidence and handoff](milestone-b/B3/README.md) |
| 2026-12-18 | Ghada Hamdy | B4. Verified the EC2 workload role and documented the IAM matrix and storage plan. | [B4 evidence](milestone-b/B4/README.md) |
| 2026-12-18 | Ahmed El Sayed | B5. Documented CLI identity and region, repeatable resource verification, and the initial lab cost estimate. The EC2 query used the project owner's account. | [B5 evidence](milestone-b/B5/README.md) |
| 2026-12-18 | Ahmed Kamel | B6. Supplied the consolidated evidence index, risk register, and Codex-assisted local Compose and UI rehearsal package. | [B6 evidence and runbook](milestone-b/B6/README.md) |
| 2026-12-19 (merge date) | Yehia Mohamed | B1. Added the architecture review, local demo scenario, risks and assumptions, owner handoffs, and status-labeled AWS architecture diagram. | [B1 review and handoff](milestone-b/B1/README.md), [architecture diagram](architecture/modelhub-aws-architecture.md), [PR #12](https://github.com/Marwan280/ModelHub/pull/12) |
| 2026-12-19 | Bassem Ayman (`bassemelmaleh`) | C4. Deployed to the existing EC2 instance, verified the EBS-backed PostgreSQL bind mount and database user, tested container persistence, recorded timed builds, and prepared team handoff notes. | [C4 deployment and evidence](milestone-c/C4/README.md) |
| 2026-12-19 (documentation merge date) | Yehia Mohamed | C1. Supplied the actual architecture diagram, three engineering decisions with alternatives/sources, single-host limitations and the C4 measurement context. | [C1 decisions](milestone-c/C1/README.md), [diagram](architecture/modelhub-aws-architecture.md), [PR #12](https://github.com/Marwan280/ModelHub/pull/12) |
| 2026-12-19 (source test date) | Marwan Hossam | C2. Recorded approved external HTTP success and blocked SSH/PostgreSQL paths, with the temporary HTTP source removed afterward. | [C2 evidence](milestone-c/C2/README.md) |
| 2026-12-18–19 (source dates) | Ghada Hamdy | C3. Recorded IAM workload actions and lab restrictions, EBS preparation/persistence/snapshot recovery, and private versioned S3 tests. Application artifact integration remains unimplemented. | [C3 evidence](milestone-c/C3/README.md) |
| 2026-12-19 (source test date) | Ahmed El Sayed | C5. Supplied account-matched EC2/CloudWatch/S3 CLI observations, app-only failure/recovery, cost assumptions and a prepared reusable script. Verbatim script execution and tested cleanup remain unverified. | [C5 evidence](milestone-c/C5/README.md) |
| 2026-12-19 (C6 preparation date) | Ahmed Kamel | C6. Consolidated the updated C1–C5 evidence into T1–T8 results, report, source inventory, contribution review, demo script and submission checklist with Codex assistance. This does not assert personal execution of owner tests, real group rehearsal or Canvas submission. | [C6 package](milestone-c/C6/README.md) |

The B1 row records the documentation merge date, not a new execution or AWS verification date. The B1 deliverable is available; actual team rehearsal attendance and sign-off remain pending in the [B6 gap register](milestone-b/B6/risks-and-gaps.md).

## AI assistance

AI assistance was used to review the project structure and prepare repository documentation, collaboration templates, and continuous integration. Add any earlier or later assistance to this section with its scope and the evidence used to verify the work.

For B2, Codex diagnosed the Gunicorn startup error, made the Dockerfile change, ran the Docker, browser, PostgreSQL, and pytest checks, and drafted the local guide and handoff. The [B2 verification record](milestone-b/B2/README.md) links to the captured outputs.

For B3, Codex guided the AWS setup, assisted with SSH troubleshooting, captured and masked console evidence, verified SSH, and prepared the handoff and evidence index.

For C4, Codex used the authorized Learner Lab session to deploy and verify the EC2 stack, produced the Compose override and mount guard, ran the regression and timing checks, and rendered screenshots from verified EC2 HTTP captures. The [C4 index](milestone-c/C4/README.md) records the results and remaining verification. Claude reviewed the C4 documentation against the recorded evidence and the project requirements. It then added the fresh-clone commands, safe shutdown, EC2 troubleshooting, the storage comparison, the T1–T3 test records and the benchmark limitations. These additions do not change the code or the deployment, and they make no claim beyond the existing evidence.

For B6, Codex reviewed the supplied snapshot and work plan, collected evidence, drafted the runbook and risk register, and executed the recorded local Docker and browser rehearsal for Ahmed Kamel. Team attendance and sign-off still require a recorded review. [B6 execution record](milestone-b/B6/README.md#current-execution-record)

For this documentation cleanup, Codex linked the merged B1 delivery in the gap register and contribution log and corrected B5 text encoding. No test outcomes, costs, lab observations or team approvals were changed.

For the updated C6 package, Codex reviewed main at `2e2156a0475314a4d68d9e09b19fe8ec7f8793d2`, reconciled the newer C1/C2/C4/C5 sources with C3, prepared the matrix/report/demo/checklist and checked source hashes, links and JSON consistency. Original owner evidence and implementation files were preserved. The earlier local 30-test review belongs to its original execution record, not a fresh cloud retest. C6 made no AWS changes and did not claim group attendance, current lab balance, instructor approval or Canvas submission.
