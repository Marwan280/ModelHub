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

## Verify and preserve data

Check both service health states, migrations, logs, the application response at the authorized HTTP address, and the PostgreSQL mount shown by `docker inspect`. Record the project and experiment IDs and metrics before and after a non-destructive container recreation. Keep the existing security group and keep PostgreSQL on the Compose network. The `/32` HTTP rule requires an approved client source for public endpoint verification. [Results on the EC2 host](persistence-test.md)

To pause both services while retaining their containers and EBS data, use docker compose -f compose.yaml -f compose.ec2.yaml stop. Verify the expected filesystem again before resuming with up -d --wait. If the disk is unavailable, restore the intended mount with the C3 owner before resuming. Coordinate any EC2 stop/start or snapshot recovery with Ghada and Marwan.

[Docker Compose merge rules](https://docs.docker.com/reference/compose-file/merge/) · [AWS EBS device identification](https://docs.aws.amazon.com/ebs/latest/userguide/identify-nvme-ebs-device.html)
