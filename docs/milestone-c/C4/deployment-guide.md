# C4 EC2 deployment guide

Use the instance and data volume listed in the [merged C3 handoff](../C3/README.md). The EC2 configuration layers [compose.ec2.yaml](../../../compose.ec2.yaml) over [compose.yaml](../../../compose.yaml). The local B2 workflow uses the base file alone.

## Identify the host and data volume

Connect to the authorized EC2 instance through the team-approved access path. Confirm the instance ID, region, Availability Zone, instance profile and role, and the existing security group. Confirm Docker Engine and Compose are installed. The override uses Compose 2.24.4 or later for the replacement of port and mount entries.

On the host, compare the device serial and filesystem UUID to the C3 handoff. On this Nitro instance, the EBS volume ID appears in the NVMe serial without the hyphen.

```sh
findmnt --mountpoint /mnt/modelhub-data -no SOURCE,FSTYPE,UUID,TARGET
lsblk -o NAME,SERIAL,FSTYPE,UUID,MOUNTPOINTS
sudo findmnt --verify
sudo sh scripts/check-ec2-storage.sh "$MODELHUB_EBS_UUID"
```

Set the shell variable `MODELHUB_EBS_UUID` to the filesystem UUID from C3. The check requires an explicit ext4 mount at `/mnt/modelhub-data` and verifies that the PostgreSQL directory resolves to the expected filesystem. [Actual mount and regular boot mount configuration](evidence/ec2-deployment.txt)

## Prepare the PostgreSQL directory

Inspect the actual image and check the existing directory as root before changing ownership.

```sh
sudo docker pull postgres:16-alpine
sudo docker run --rm --tmpfs /var/lib/postgresql/data \
  --entrypoint id postgres:16-alpine postgres
sudo stat -c 'mode=%a uid:gid=%u:%g' /mnt/modelhub-data/postgres
sudo find /mnt/modelhub-data/postgres -mindepth 1 -maxdepth 1 -printf '%f\n'
```

The C3 handoff assigns deployment ownership and permissions to C4. The EC2 image reported `postgres` UID/GID `70:70`. On this deployment the directory was empty, so ownership was set to `70:70` with mode `0700`. Apply ownership to the directory itself. If it contains data, record its `PG_VERSION` and ownership, then coordinate with Ghada before changing the directory or starting PostgreSQL.

After the mount check passes, place a root-owned marker named .modelhub-ebs-id in /mnt/modelhub-data. Its entire contents are the verified filesystem UUID followed by a newline. Keep it outside the PostgreSQL directory so a fresh PostgreSQL cluster can initialize. Verify an existing marker rather than rewriting it. The Compose guard checks this marker and verifies it resides on the same filesystem as PGDATA each time the database container starts, including automatic restarts.

## Validate and start Compose

Deploy a known C4 revision. C4 checked out `3e739c35a0ed0aef0b84a1c8b6fd09b7c0a3609b` under `/home/ubuntu/ModelHub-C4`. The remote prerequisites were the C3 merge and the previously published C4 configuration commit. The local merge commit was transferred as a Git bundle and verified before building.

Create a host-only .env owned by the deployment user with mode 0600. Supply POSTGRES_PASSWORD, SECRET_KEY and MODELHUB_EBS_UUID. Generate independent local secrets for a new database. Retain the credentials associated with an existing cluster.

```sh
sudo sh scripts/check-ec2-storage.sh "$MODELHUB_EBS_UUID"
sudo docker compose -f compose.yaml -f compose.ec2.yaml config --quiet
sudo docker compose -f compose.yaml -f compose.ec2.yaml up -d --build --wait --wait-timeout 180
sudo docker compose -f compose.yaml -f compose.ec2.yaml ps
```

Before starting, inspect the effective configuration locally on the host. Confirm the app publishes only IPv4 host TCP 80 to container TCP 8000, the db has no published ports, and the data mount is a bind from /mnt/modelhub-data/postgres to /var/lib/postgresql/data. Verify that the marker bind is read-only. Use filtered configuration output for evidence, since the full resolved model contains secrets.

## Deploy from a fresh clone

Use this sequence to rebuild the deployment on a host that already has Docker Engine, the Compose plugin and Git, and where the C3 EBS volume is mounted at `/mnt/modelhub-data`. Run it as the `ubuntu` user from the instance shell.

On a new Ubuntu 24.04 host, install Docker Engine and the Compose plugin from the Ubuntu archive first. This is the install command recorded in the instance's apt history on December 18. The Ubuntu package enables the Docker service at boot, which the `unless-stopped` restart policy relies on. [Install record](evidence/ec2-post-restart-check.txt)

```sh
sudo apt-get update
sudo apt-get install -y -q --no-install-recommends docker.io docker-compose-v2
systemctl is-enabled docker
sudo docker compose version
```

The deployed revision `3e739c3` will be on GitHub only after the C4 branch is published with team approval. Until then, use the Git bundle path described above. After publication, clone the repository and check out the C4 branch or the merged `main`.

```sh
git clone https://github.com/Marwan280/ModelHub.git ~/ModelHub
cd ~/ModelHub
git checkout feature/C4-ec2-deployment
git log -1 --oneline
```

Set the expected filesystem UUID from the C3 handoff and run the storage check before anything else.

```sh
export MODELHUB_EBS_UUID=f2b8ac4b-81cc-4cb9-ae0f-7580ee2bb1e9
sudo sh scripts/check-ec2-storage.sh "$MODELHUB_EBS_UUID"
```

Create `.env` **only for a new, empty PostgreSQL directory**. If the EBS directory already holds the ModelHub cluster, reuse the existing host `.env`. PostgreSQL reads `POSTGRES_PASSWORD` only when it initializes an empty directory, and a new password does not match an existing cluster.

```sh
umask 077
cat > .env <<EOF
POSTGRES_PASSWORD=$(openssl rand -hex 24)
SECRET_KEY=$(openssl rand -hex 32)
MODELHUB_EBS_UUID=$MODELHUB_EBS_UUID
EOF
chmod 600 .env
```

Prepare the data directory and the EBS marker. The `chown` runs only when the directory is empty, and an existing marker is checked rather than rewritten.

```sh
pgdata=/mnt/modelhub-data/postgres
marker=/mnt/modelhub-data/.modelhub-ebs-id
if [ -z "$(sudo find "$pgdata" -mindepth 1 -print -quit)" ]; then
  sudo chown 70:70 "$pgdata"
  sudo chmod 0700 "$pgdata"
else
  echo "PGDATA is not empty: keep the existing ownership and coordinate with the C3 owner."
fi
if sudo test -e "$marker"; then
  sudo cat "$marker"
else
  printf '%s\n' "$MODELHUB_EBS_UUID" | sudo tee "$marker" >/dev/null
  sudo chmod 0644 "$marker"
fi
sudo stat -c '%n mode=%a uid:gid=%u:%g' "$pgdata" "$marker"
```

Validate, start and check the stack. The final command should print `200`.

```sh
sudo docker compose -f compose.yaml -f compose.ec2.yaml config --quiet
sudo docker compose -f compose.yaml -f compose.ec2.yaml up -d --build --wait --wait-timeout 180
sudo docker compose -f compose.yaml -f compose.ec2.yaml ps
curl -sS -o /dev/null -w '%{http_code}\n' http://127.0.0.1/
```

## Verify and preserve data

Check both service health states, migrations, logs, the application response at the authorized HTTP address, and the PostgreSQL mount shown by `docker inspect`. Record the project and experiment IDs and metrics before and after a non-destructive container recreation. Keep the existing security group and keep PostgreSQL on the Compose network. The `/32` HTTP rule requires an approved client source for public endpoint verification. [Results on the EC2 host](persistence-test.md)

To pause both services while retaining their containers and EBS data, use docker compose -f compose.yaml -f compose.ec2.yaml stop. Verify the expected filesystem again before resuming with up -d --wait. If the disk is unavailable, restore the intended mount with the C3 owner before resuming. Coordinate any EC2 stop/start or snapshot recovery with Ghada and Marwan.

## Safe shutdown and resume

| Goal | Command or action | Effect on data |
| --- | --- | --- |
| Pause the services | `sudo docker compose -f compose.yaml -f compose.ec2.yaml stop` | Containers and EBS data are kept. |
| Remove the containers | `sudo docker compose -f compose.yaml -f compose.ec2.yaml down` | The EC2 data stays on EBS because the override uses a bind mount, not a named volume. |
| Resume | Run `scripts/check-ec2-storage.sh`, then `up -d --wait --wait-timeout 180` | The existing cluster is reused. PostgreSQL skips initialization. |

Before an EC2 stop or an EBS snapshot, stop the application first and the database second. Then confirm a clean PostgreSQL shutdown in the log.

```sh
sudo docker compose -f compose.yaml -f compose.ec2.yaml stop app
sudo docker compose -f compose.yaml -f compose.ec2.yaml stop db
sudo docker compose -f compose.yaml -f compose.ec2.yaml logs --tail 20 db
```

Look for `database system is shut down` before you continue.

Do not run `down -v` on the local B2 stack, because it deletes the named PostgreSQL volume. On EC2, do not delete or rewrite `/mnt/modelhub-data/postgres`. Do not unmount `/mnt/modelhub-data` while the database runs.

After an EC2 start, including a Learner Lab session restart, the instance normally receives a new public IPv4. Confirm the mount, then check Docker and the stack, and send the new address to the C2 owner.

```sh
findmnt --mountpoint /mnt/modelhub-data
systemctl is-active docker
sudo docker compose -f compose.yaml -f compose.ec2.yaml ps
```

If either service is missing or unhealthy, run the storage check and then `up -d --wait --wait-timeout 180`. Compose applies the `service_healthy` dependency during `up`. Automatic restarts by the Docker daemon after boot rely on the restart policy instead.

Containers stopped with `compose stop` before the EC2 stop stay stopped after boot, because `unless-stopped` respects a manual stop. Use `up -d --wait` to bring them back. `docker compose start` does not accept `--wait`. The C3 stop/start test hit this error and started the containers manually instead. [C3 screenshot](../C3/screenshots/21-compose-start-wait-flag-error.png) A later read-only check confirmed both services healthy, HTTP `200` on the host, and the same C4 rows after that restart. [Post-restart check](evidence/ec2-post-restart-check.txt)

## Troubleshooting on EC2

| Symptom | Likely cause | Check and fix |
| --- | --- | --- |
| `db` exits with `Expected ModelHub EBS filesystem is unavailable; refusing to start PostgreSQL.` | The EBS filesystem is not mounted, or the marker is missing or does not match `MODELHUB_EBS_UUID`. | Run `findmnt --mountpoint /mnt/modelhub-data` and `scripts/check-ec2-storage.sh`. Restore the mount with the C3 owner. Do not create the directory on the root disk. |
| `up` fails because a bind source path does not exist | `/mnt/modelhub-data` is not mounted, so the PostgreSQL directory or the marker is absent. | The fstab entry uses `nofail`, so boot continues without the disk. Mount it, run the storage check, then retry `up`. |
| `config` reports an unknown `!override` or `!reset` tag | The Compose plugin is too old for the merge tags. | Run `docker compose version`. This deployment used Compose 2.40.3. |
| The app cannot connect and the db log shows `password authentication failed` | `.env` was regenerated for an existing cluster. | Restore the original host `.env`. Do not reinitialize the data directory. |
| The db log reports wrong ownership or permission denied on the data directory | `/mnt/modelhub-data/postgres` is not owned by `70:70` with mode `0700`. | Inspect it with `sudo stat`. Change ownership only on that directory, and coordinate first if it contains data. |
| The app stays `starting` or `unhealthy` | The database is not ready, or Alembic or Gunicorn failed. | Run `ps -a` and `logs --tail 100 app db` with both Compose files. |
| `curl http://127.0.0.1/` returns `200` on the host, but the public address times out | The client is outside the `/32` source in the security group, or the public IPv4 changed after a stop/start. | Check the current public IPv4 in the console, then verify from the approved source with the C2 owner. Do not widen the security group without agreement. |
| `unknown flag: --wait` | `--wait` was passed to `compose start`, which does not support it. | Use `compose up -d --wait --wait-timeout 180` with both Compose files. |
| Services are missing after an EC2 restart | The Docker daemon or the EBS mount was not ready at boot. | Run `systemctl status docker` and `findmnt`, then the storage check and `up -d --wait`. |

## Container storage, Docker volumes and EBS

| Storage | Where it lives | Lifetime | ModelHub use |
| --- | --- | --- | --- |
| Container writable layer | Inside one container | Deleted with the container | Nothing persistent. Both containers can be recreated. |
| Docker named volume | Docker-managed storage on the Docker host | Survives container recreation and is removed by `down -v` | Local B2 `postgres-data` |
| Bind mount on EBS | A directory on a separate EBS volume mounted on the host | Survives container recreation and EC2 stop/start, independent of the root disk, and can be snapshotted | EC2 `/mnt/modelhub-data/postgres` |

The EBS bind mount keeps the database outside Docker's storage and outside the instance root disk. The data can then be snapshotted, restored, or attached to another instance in the same Availability Zone.

[Docker Compose merge rules](https://docs.docker.com/reference/compose-file/merge/) · [AWS EBS device identification](https://docs.aws.amazon.com/ebs/latest/userguide/identify-nvme-ebs-device.html)
