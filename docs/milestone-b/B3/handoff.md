# B3 team handoff

Marwan Hossam verified the AWS Learner Lab network and SSH access to `modelhub-ec2` on December 17, 2026. Use the [B3 evidence index](README.md) for the complete setup record.

## Environment

| Item | Value |
| --- | --- |
| Region and Availability Zone | `us-east-1` · `us-east-1a` |
| Instance | `modelhub-ec2` · `i-0b698b3dd4f5bb49d` |
| Network | `modelhub-vpc` · `modelhub-public` · `modelhub-ec2-sg` |
| SSH access | Ubuntu username `ubuntu`. Get the current public IPv4 through the authorized team channel and coordinate an individual SSH key and source with Marwan. |
| B2 baseline | [Local run guide](../B2/local-run.md) · [B2 merge](https://github.com/Marwan280/ModelHub/pull/1) |

## Owner handoffs

| Owner | Next input and deliverable |
| --- | --- |
| Bassem Ayman | Use the verified EC2 host for the C4 Compose deployment. Prepare a host HTTP mapping for the authorized demo and keep PostgreSQL on the Compose network. The B2 Compose file binds the app to loopback on port 8080. Confirm the final data mount with Ghada. |
| Ghada Hamdy | Verify the IAM instance profile availability and association under the approved lab account for B4. Coordinate the EBS data mount in `us-east-1a` and the private S3 artifact workflow for C3. |
| Ahmed El Sayed | Use the instance ID and Region as inputs for authorized B5 CLI evidence, status observations, cost assumptions, and stop steps. |
| Ahmed Kamel | Include the B3 EC2, VPC, and SSH evidence alongside the B2 local application workflow in the B6 checkpoint package. |
| Yehia Mohamed | Update the architecture diagram with the public and private routes and the EC2 placement. Confirm the storage and deployment details with their owners as each integration is verified. |

Use the team-authorized Learner Lab account. Transfer only connection details required for each person. Keep private keys and lab credentials off GitHub and team chats.
