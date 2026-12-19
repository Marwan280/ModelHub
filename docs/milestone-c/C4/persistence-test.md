# C4 PostgreSQL persistence on EC2

**Result:** PASS for app restart and Compose container recreation on December 19, 2026. The EC2 instance and EBS volume stayed running and attached.

The deployed HTTP application created `ModelHub C4 Persistence Demo` through its normal form endpoints, with synthetic records for the baseline and tuned classifiers. The project, both experiment pages and the Accuracy comparison returned HTTP 200 through the authorized Session Manager shell on the EC2 host.

| Run | Accuracy | Loss |
| --- | ---: | ---: |
| C4 baseline classifier | 82.0% | 0.48 |
| C4 tuned classifier | 91.0% | 0.29 |

To repeat, first verify the expected EBS filesystem and inspect the current `db` mounts. After selecting the C4 project and saving the runs, capture the database rows with a query like this one.

```sql
SELECT p.id, e.id, e.name, e.accuracy, e.loss
FROM projects p JOIN experiments e ON e.project_id = p.id
WHERE p.id = '7e3507ff99d3446fa6bf3904b7b08b2e'
ORDER BY e.name;
```

Run against the active `modelhub` database in the Compose `db` service, using `psql -XAt -U modelhub -d modelhub`. Save the result, then perform the two checks below. For a newly created project, use its ID in the query.

```sh
sudo docker compose -f compose.yaml -f compose.ec2.yaml restart app
sudo docker compose -f compose.yaml -f compose.ec2.yaml up -d --wait --wait-timeout 100
sudo sh scripts/check-ec2-storage.sh "$MODELHUB_EBS_UUID"
sudo docker compose -f compose.yaml -f compose.ec2.yaml up -d --force-recreate --wait --wait-timeout 140
```

The app-only restart retained both container IDs. Full recreation replaced both containers, both services became healthy, and PostgreSQL skipped initialization because the existing data directory was present. The ordered SQL results before and after were byte-identical. The recreated database retained its EBS bind mount, and the same project, runs and comparison remained accessible over HTTP from the host.

[Actual persistence evidence](evidence/ec2-persistence.txt) · [Comparison after recreation](screenshots/03-ec2-comparison-after-recreation.png) · [Screenshot provenance](evidence/screenshot-provenance.txt)

Ghada later completed the EC2 stop/start portion of T3 and the T5 snapshot recovery with these same rows. The project ID, run IDs and values matched after the restart and from the restored volume. [C3 persistence and recovery evidence](../C3/evidence/postgres-persistence-recovery.txt) The existing security group allows TCP 80 from the approved `/32`. Public HTTP timed out from this workstation and still needs verification from the approved source.
