# C2 EC2 and network verification

**Owner** Marwan Hossam

The Milestone B network and SSH setup was verified on December 17. The December 19 deployment records confirm application-to-database connectivity on EC2. Current external reachability and both blocked-path checks remain open.

| Component | Last recorded configuration | Evidence |
| --- | --- | --- |
| EC2 | `modelhub-ec2`, `i-0b698b3dd4f5bb49d`, `t3.small`, Ubuntu Server 24.04 LTS x86, `us-east-1a` | [B3 configuration and status checks](../../milestone-b/B3/README.md#ec2-configuration-and-access) · [December 19 runtime check](../C4/evidence/ec2-post-restart-check.txt) |
| VPC and subnets | `modelhub-vpc` (`10.0.0.0/16`), `modelhub-public` (`10.0.1.0/24`), `modelhub-private` (`10.0.2.0/24`) | [B3 resource map](../../milestone-b/B3/screenshots/01-vpc-resource-map.png) |
| Routes | Public subnet has local and default internet gateway routes. Private subnet has local routing only. | [Public routes](../../milestone-b/B3/screenshots/03-public-route-table.png) · [Private routes](../../milestone-b/B3/screenshots/07-private-route-table.png) |
| Filtering | The deployment record lists IPv4 ingress on 80 and 22, limited to configured /32 sources. The EC2 host published only app port 80. PostgreSQL stayed on the Compose network. | [Deployment and ingress](../C4/evidence/ec2-deployment.txt) · [Post-restart listeners](../C4/evidence/ec2-post-restart-check.txt) |

| Path | Expected | Actual | Status |
| --- | --- | --- | --- |
| Allowed: Flask app to PostgreSQL on the Compose network | The app connects and can query its schema. | Both services were healthy, the app reported Alembic revision `4a1f02b3c710` at head, and the workflow used persisted rows. [December 19 evidence](../C4/evidence/ec2-deployment.txt) | **Pass** |
| External HTTP from an approved client, part of T1 | The application serves the run comparison over TCP 80. | The EC2 loopback workflow passed. The external workstation attempt timed out. [December 19 record](../C4/README.md#t1-and-t2-test-records) | **Pending from an approved source** |
| Blocked: external PostgreSQL on TCP 5432 | The client cannot open a TCP connection. | No EC2 host listener after restart. A client-side result is needed. [December 19 host evidence](../C4/evidence/ec2-post-restart-check.txt) | **Pending external test** |
| Blocked: SSH on TCP 22 from outside the authorized ranges | The client cannot open a TCP connection. | The December 19 workstation attempt timed out. A source-matched repeat with current rules and reachability controls is needed. [Prior attempt](../C4/evidence/ec2-deployment.txt) | **Pending controlled repeat** |

[Live verification instructions](verification.md) · [Milestone B network baseline](../../milestone-b/B3/README.md)