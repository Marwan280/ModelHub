# ModelHub AWS architecture

This diagram reflects B3, C2, C3, and C4 evidence on the current `yehia` branch. Green components and solid flows have supporting evidence. Dashed flows show a separately tested or planned connection. The external HTTP check passed from one workstation after its `/32` was temporarily allowed; that temporary rule was removed afterward.

```mermaid
flowchart LR
    User["Student / User"] --> Browser["Web Browser"]
    Browser --> Internet["Internet"]
    Internet --> IGW["Internet Gateway<br/>modelhub-igw<br/>B3 verified"]

    subgraph VPC["AWS VPC: modelhub-vpc · 10.0.0.0/16 · us-east-1"]
        direction LR
        subgraph Public["Public subnet: modelhub-public · 10.0.1.0/24 · us-east-1a"]
            SG["Security Group: modelhub-ec2-sg<br/>Inbound TCP 22 and 80 from configured /32 sources<br/>No TCP 5432 ingress"]
            EC2["EC2: modelhub-ec2 · t3.small<br/>Ubuntu 24.04 · B3 status/SSH verified"]
            subgraph Compose["Docker Compose: deployed C4 revision 3e739c3"]
                direction TB
                Flask["Flask / Gunicorn container<br/>Host TCP 80 → container 8000"]
                PG["PostgreSQL 16 container<br/>Container TCP 5432; no host mapping"]
                Flask -->|SQL over internal Compose network| PG
            end
            EBS["EBS volume: 10 GiB gp3<br/>Mounted /mnt/modelhub-data<br/>PGDATA bind: /mnt/modelhub-data/postgres<br/>C3/C4 verified"]
            Role["IAM profile LabInstanceProfile<br/>Role LabRole<br/>C3 identity and limited S3 access verified"]
            SG --> EC2
            EC2 --> Compose
            PG -->|database files| EBS
            Role -. role available on EC2; C4 app does not use S3 .-> EC2
        end
        subgraph Private["Private subnet: modelhub-private · 10.0.2.0/24"]
            Reserved["No workload placement evidenced<br/>B3 local route only"]
        end
    end

    IGW -->|public subnet internet route| SG
    Browser -->|TCP 80 tested after temporary /32 allow; rule then removed| SG
    Browser -. SSH TCP 22 allowed only from configured /32 .-> SG
    Internet -. TCP 5432 blocked in C2; no DB host port in C4 .-> Boundary["PostgreSQL remains internal"]
    EBS -. snapshot and one restore verified in C3 .-> Snapshot["EBS snapshot<br/>snap-09aa2c0f03c1f30fb"]
    Flask -. C3 sample objects verified; ModelHub S3 integration planned .-> S3["Private S3 bucket<br/>modelhub-c3-artifacts-7m4q2k<br/>Versioning + Block Public Access"]

    classDef verified fill:#e8f4ea,stroke:#27834a,color:#153d25;
    classDef limited fill:#fff4d6,stroke:#bb8712,color:#4a3500,stroke-dasharray:5 4;
    class User,Browser,Internet,IGW,VPC,Public,Private,SG,EC2,Compose,Flask,PG,EBS,Role,Snapshot,Boundary verified;
    class Reserved,S3 limited;
```

## Evidence and limits

- [B3](../milestone-b/B3/README.md) verifies the VPC, public/private subnet routes, Internet Gateway, EC2 placement, security group, instance checks, and SSH.
- [C2](../milestone-c/C2/README.md) records external TCP 80 success after temporarily adding the workstation `/32`, with TCP 22 and 5432 timing out from that source; the temporary ingress rule was removed and the original two `/32` rules restored. Coordinate the current approved demo source before presentation.
- [C3](../milestone-c/C3/README.md) documents IAM role identity, limited S3 access, EBS mount, EC2 stop/start persistence, and one snapshot restore. The S3 test objects were not uploaded by the ModelHub application.
- [C4](../milestone-c/C4/README.md) documents the deployed Compose services, app-only host port 80, internal PostgreSQL port 5432, EBS bind mount, service health, and container recreation persistence. Build measurements are in [C4 Docker measurements](../milestone-c/C4/docker-improvements.md).
- The checked-in [local Compose file](../../compose.yaml) binds the app to loopback and does not publish PostgreSQL. The EC2 deployment uses the documented Compose override. No RDS, second EC2, NAT Gateway, load balancer, or workload in the private subnet is evidenced.
- S3 upload/retrieval from the app and HTTPS are not implemented or evidenced. The dashed S3 flow is a future integration, not a working application data path.
