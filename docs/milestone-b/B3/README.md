# B3 AWS VPC and EC2 verification

**Owner** Marwan Hossam · **Verified** December 17, 2026 · **Environment** AWS Academy Learner Lab, `us-east-1`

The B3 checkpoint covers the custom VPC, its public and private routes, the Linux EC2 instance, and verified SSH administration. The [B2 local Compose evidence](../B2/README.md) records the application workflow and persistence demonstration for Milestone B.

## Network configuration

| Resource | Verified configuration |
| --- | --- |
| VPC | `modelhub-vpc` · `vpc-02f8f2ea8e3b8cc73` · `10.0.0.0/16` |
| Public subnet | `modelhub-public` · `10.0.1.0/24` · `us-east-1a` |
| Private subnet | `modelhub-private` · `10.0.2.0/24` · `us-east-1a` |
| Public route table | `modelhub-public-rt` · `rtb-02fc0b281355dd69c` · `10.0.0.0/16 → local` and `0.0.0.0/0 → modelhub-igw` |
| Private route table | `modelhub-private-rt` · `rtb-0b7b77163bf3e23ca` · `10.0.0.0/16 → local` |
| Internet gateway | `modelhub-igw` · `igw-09fb80233fd76694f` · attached to `modelhub-vpc` |
| EC2 security group | `modelhub-ec2-sg` · `sg-0af84e8f1e3a8f7fc` · two inbound rules for TCP 22 and TCP 80, each restricted to a configured IPv4 `/32` |

The EC2 instance sits in the public subnet. The private subnet uses local VPC routing. The baseline Compose stack places PostgreSQL on the internal container network. Validation of the deployed HTTP endpoint and external network boundaries follows in C2 and C4.

## EC2 configuration and access

| Setting | Verified result |
| --- | --- |
| Instance | `modelhub-ec2` · `i-0b698b3dd4f5bb49d` · `t3.small` |
| Placement | `us-east-1a` · `modelhub-public` · `modelhub-ec2-sg` |
| Image | Ubuntu Server 24.04 LTS x86 · `ami-0a084a1652a5603a3` |
| Root volume selected at launch | 8 GiB gp3 |
| Instance health | System, instance, and EBS status checks passed |
| SSH | TCP 22 reachable from the authorized source. SSH as `ubuntu` ran `hostnamectl` and exited with status 0. |

Ubuntu was selected for the documented Docker Engine and Compose installation path. The proposed `t3.small` provides a baseline for the Flask and PostgreSQL stack. The storage and deployment owners receive the instance and subnet details in the [B3 handoff](handoff.md).

## Evidence index

| Evidence | What it verifies |
| --- | --- |
| [VPC resource map](screenshots/01-vpc-resource-map.png) | VPC CIDR, subnet CIDRs, and each subnet's route table association |
| [Internet gateway map](screenshots/02-vpc-internet-gateway-map.png) | Public route table attached to the gateway and the private subnet's local route |
| [Public route table](screenshots/03-public-route-table.png) | Explicit subnet association and active local and internet routes |
| [Private route table](screenshots/07-private-route-table.png) | Explicit subnet association and the active local route |
| [Security group ingress](screenshots/04-security-group-ingress.png) | Two inbound rules on the group's TCP ports 22 and 80 |
| [EC2 configuration](screenshots/05-ec2-configuration.png) | Instance type, VPC, subnet, AMI, and running state |
| [EC2 status checks](screenshots/06-ec2-status-checks.png) | System, instance, and EBS checks passed |
| [SSH verification](evidence/ssh-verification.txt) | TCP reachability and a live command from an authenticated Ubuntu session |

The two resource map panels are the original captures from the VPC setup. Later console captures are cropped to the relevant panels. Account identifiers, public addresses, and security group source IPs were masked in the published captures. The SSH log contains selected output from the verification command.

## Access and handoff

SSH initially timed out because the authorized source IP had changed. Updating the SSH rule to the current IPv4 `/32` restored TCP 22 reachability. The instance was launched with `modelhub-key`. After the local Windows private-key permissions were restricted to the owner account, SSH succeeded.

See the [B3 handoff](handoff.md) for the EC2 deployment, identity and storage, CLI, evidence, and architecture follow-ups.
