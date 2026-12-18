# ModelHub B4 requirement checklist

Ghada Hamdy · Identity and Storage · CSE363

Reviewed against the CSE363 project brief (R3–R5, Milestones B/C, T3–T6 and Learner Lab restrictions), the team work plan (Phase Ownership and B4/C3/C4 handoffs), and the original B4 report and its two screenshots. Page references apply to the [revised report](ModelHub-B4-IAM-and-Storage-Report-Revised.pdf).

| Requirement | Where addressed | Status |
| --- | --- | --- |
| Coordinate the instance profile attachment and preserve the AWS Console evidence. | p. 1, Instance profile association and Figure 1 | Complete for B4. Marwan attached `LabInstanceProfile` to the project instance. |
| Verify the workload identity from EC2 and document the access restriction and verification method. | p. 1, My SSH verification and Figure 2 | Complete for B4. Ghada verified `LabRole` via SSH and IMDSv2. |
| Record all six team members, workload access, tester access and least-privilege S3 design. | p. 2, IAM and access matrix and Proposed S3 permissions for C3 | Complete as the B4 access plan. The four S3 actions and the illustrative `experiments/` prefix are documented. |
| Agree on PostgreSQL paths and EBS design with Bassem. | p. 3, PostgreSQL on EBS | Complete as the B4 plan. The agreed mount, host path, container path and local B2 storage are recorded. |
| Agree on artifact types, private sharing and versioning with Bassem. | p. 3, Experiment artifacts in S3 | Complete as the B4 plan. `training.log` and `results.json` are synthetic demo samples. |
| Confirm future AWS and SSH access. | p. 2, IAM and access matrix | Requires team-leader confirmation. Ghada’s C3 Console/CLI access, Bassem’s C4 SSH authorization, Ahmed El Sayed’s CLI identity and scope, and the authorized C3 storage testers remain to be confirmed. |
| Document the available `LabRole` policy and demonstrate allowed and denied activity within lab permissions. | p. 2, Proposed S3 permissions for C3 | Planned for C3. Effective S3 permissions must be checked in the authorized project account. |
| Attach, format and mount the EBS volume, configure the bind mount and verify persistence and snapshot recovery. | p. 3, PostgreSQL on EBS and C3 implementation and verification | Planned for C3/C4. C3 checks container recreation, EC2 stop/start where feasible and recovery of a sample record on a separate restored volume. Bassem configures the C4 bind mount. |
| Record the bucket name, enable Versioning, and demonstrate prior-version retrieval and controlled sharing. | p. 3, Experiment artifacts in S3 and C3 implementation and verification | Planned for C3. The test uses two uploads under one key and retrieves the earlier version. |
| Prepare the B4-to-C3/C4 handoff of profile, mount, access method and restrictions. | pp. 1–3, evidence, access plan and C3 handoff | Complete as B4 documentation. Implementation and verification follow the C3/C4 plan. |
