# C4 EC2 deployment and Docker measurements

**Owner** Bassem Ayman · **Local checks** December 19, 2026

The local C4 checkout includes merged C3 and preserves the EC2 override and filesystem guard. The live deployment awaits authentication to the team Learner Lab.

| Check | Status |
| --- | --- |
| Effective EC2 configuration | PASS locally. Application TCP 80 maps to 8000. PostgreSQL has no published port. The database mounts use bind sources with automatic host-path creation disabled. |
| Database startup guard | PASS in isolated Alpine containers. Confirmed matching-marker acceptance and refusal on missing marker, wrong marker, and wrong filesystem. |
| Local B2 regression and PostgreSQL tests | PASS. Both B2 services healthy, HTTP 200, and 30 pytest tests passing against a disposable PostgreSQL database. |
| Deployment transport | PASS locally. Reconstructed the exact deployment SHA in a separate checkout using a Git bundle and the already published prerequisites. |
| Build comparison | Measured locally. No-cache build 15.775 s, cached median 1.150 s across three runs. [Method and results](docker-improvements.md) |
| Live EC2 checks | Pending renewed Learner Lab access. Includes the image UID/GID, running bind mount, HTTP workflow, health checks, persistence and screenshots. |

[Local verification record](evidence/local-verification.txt) · [EC2 deployment guide](deployment-guide.md) · [Team handoff notes](handoff.md)

[B2 local Docker baseline](../../milestone-b/B2/README.md) · [C3 storage handoff](../C3/README.md)
