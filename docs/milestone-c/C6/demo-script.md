# C6 demo script and real rehearsal record

Prepared for Ahmed Kamel on 2026-12-19. Target duration: 14 minutes, with all six members. This script is preparation, not proof that a meeting took place.

## Preflight

Ask Marwan to confirm the currently approved demo client and application address through the authorized team channel. The workstation-specific C2 rule was removed after its test. Do not assume the old public address or source remains authorized. Bassem confirms that the existing deployed checkout and local secret file are intact. Ghada confirms the expected EBS mount; Ahmed El Sayed confirms the permitted operations account. These confirmations are not recorded as completed by C6.

Open the [main evidence index](../README.md), [matrix](verification-matrix.md), [architecture diagram](../../architecture/modelhub-aws-architecture.md), [C4 runtime record](../C4/evidence/ec2-deployment.txt), [C3 storage index](../C3/README.md) and [C5 operations record](../C5/evidence/operations.json). Keep secret files, private keys, cookies and signed URLs off screen.

## Exact read-only EC2 checks

Run only inside the already authorized EC2 shell, using the documented existing deployment directory. These commands were prepared for the rehearsal and were not executed again by C6.

```sh
cd /home/ubuntu/ModelHub-C4
git rev-parse HEAD
sudo docker compose -p modelhub-ec2 -f compose.yaml -f compose.ec2.yaml ps -a
sudo docker inspect --format '{{.Name}} status={{.State.Status}} health={{.State.Health.Status}}' modelhub-ec2-app-1 modelhub-ec2-db-1
sudo docker exec modelhub-ec2-db-1 pg_isready -h 127.0.0.1 -U modelhub -d modelhub
curl --fail --silent --show-error --output /dev/null --write-out 'HTTP %{http_code}\n' http://127.0.0.1/
findmnt --mountpoint /mnt/modelhub-data -no SOURCE,FSTYPE,UUID,TARGET
sudo sh scripts/check-ec2-storage.sh f2b8ac4b-81cc-4cb9-ae0f-7580ee2bb1e9
sudo docker exec modelhub-ec2-db-1 psql -X -U modelhub -d modelhub -c "SELECT p.id AS project_id,e.id AS run_id,e.name,e.accuracy,e.loss FROM projects p JOIN experiments e ON e.project_id=p.id WHERE p.name='ModelHub C4 Persistence Demo' ORDER BY e.id;"
```

Expected: the two services healthy, PostgreSQL accepting connections, HTTP 200, the expected original filesystem mounted, and the recorded baseline/tuned rows. Record actual outcomes if they differ. Avoid full `docker inspect` or resolved Compose output in evidence because environment values may contain secrets. The mount UUID shown is the documented C3 filesystem; if the resource changed, confirm the new owner record before use rather than altering storage.

To start or stop the shared cloud stack, use Bassem's [deployment guide](../C4/deployment-guide.md) after owner coordination. C6 does not introduce a command to stop the shared environment during the presentation or rerun snapshot, failure, IAM, ingress or deletion operations.

## Local fallback setup

If current EC2 access is unavailable, explicitly label the fallback as local. Use the existing ignored `.env` for the original B6 named volume; do not generate a new password for that retained database. From a configured local repository root:

```powershell
$env:MODELHUB_PORT = '18086'
docker compose -p modelhub-b6-20261218 up -d --wait --wait-timeout 120
docker compose -p modelhub-b6-20261218 ps -a
```

Open `http://localhost:18086`. For a fresh isolated stack, follow the [B2 local guide](../../milestone-b/B2/local-run.md) with a distinct project name and new ignored secrets. Do not count a local fallback as fresh EC2 verification.

## Timed sequence

| Time | Speaker | What to show and explain |
| --- | --- | --- |
| 00:00–01:00 | Ahmed Kamel | Open C6 README/matrix. Explain that ModelHub logs supplied experiment metrics; training is external. Separate retained records, fresh rehearsal results and remaining items |
| 01:00–03:00 | Yehia Mohamed | Show the actual architecture and three C1 decisions. Explain single EC2 versus separate hosts, EBS versus object storage, internal-only DB access, and the single-host failure point |
| 03:00–05:30 | Bassem Ayman | Show the approved application URL and both service health states. Save/retrieve a synthetic run as below; compare with SQL ID. Show the 13.124 s versus 0.637 s build measurement as source evidence, not a new timing |
| 05:30–07:00 | Marwan Hossam | Present C2 HTTP success and blocked SSH/DB evidence. State the temporary source rule was removed and current demo access was separately coordinated. Do not alter rules or probe unapproved sources during the talk |
| 07:00–10:00 | Ghada Hamdy | Show S3 versions/old content, unsigned denial/authorized JSON, workload allowance/denial, original and recovered SQL rows. Explain standalone storage scope, null F1 fields and policy inspection limits |
| 10:00–12:00 | Ahmed El Sayed | Show the five C5 operation observations and reusable script, with the distinction that the latter was not run verbatim. Present controlled app recovery, matching ID hash, estimate versus account-wide actual and the untested cleanup checklist |
| 12:00–14:00 | Ahmed Kamel | Reconcile T1–T8, remaining automation/cleanup and artifact-scope issues, contribution/AI attribution, and the submission checklist. Record actual decisions and participant attendance |

## Fresh synthetic UI workflow

At the approved URL, choose Projects → New project. Enter name `ModelHub C6 Team Demo` and description `Synthetic final rehearsal; no real training data`. Save it, then choose Add experiment. Enter name `C6 synthetic classifier`, model `Synthetic CNN`, learning rate `0.001`, batch size `32`, epochs `10`, accuracy `0.87`, precision `0.86`, recall `0.84`, F1 `0.85` and loss `0.33`. Save, open the run from its project and reload. Record its actual URL/ID and compare the retrieved values. Do not invent that run before this sequence is executed.

For comparison, use the already recorded C4 baseline/tuned project, or add a second explicitly synthetic run in the new rehearsal project. Explain that C4's recorded SQL F1 fields are blank and must not be populated with B6's 0.85 value. Capture the fresh browser result only after it is visible.

After a local fallback, stop only the local B6 stack, retaining data:

```powershell
docker compose -p modelhub-b6-20261218 down
docker volume inspect --format '{{.Name}}' modelhub-b6-20261218_postgres-data
```

## Actual rehearsal record — pending

| Field | Actual result |
| --- | --- |
| Date, start time and duration | Not verified |
| Attendance: Ahmed Kamel, Yehia Mohamed, Marwan Hossam, Ghada Hamdy, Bassem Ayman, Ahmed El Sayed | Not verified |
| Approved URL/client and displayed Git revision | Not verified |
| New saved project/run IDs and retrieval result | Not verified |
| Fresh health/access checks | Not verified |
| Owner confirmations, accepted limitations and unresolved actions | Not verified |
| Final package/version and Ahmed Kamel's review | Not verified |

Append real outcomes after the session. A prepared speaking script, retrospective source review or a prior individual local run does not establish six-person attendance.
