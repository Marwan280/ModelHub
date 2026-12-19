#!/bin/sh
set -eu

mount_dir=/mnt/modelhub-data
data_dir=$mount_dir/postgres

fail() {
    printf '%s\n' "$*" >&2
    exit 1
}

[ "$#" -eq 1 ] && [ -n "$1" ] || fail 'Usage: sh scripts/check-ec2-storage.sh EXPECTED_FILESYSTEM_UUID'
expected_uuid=$1

mount_uuid=$(findmnt --mountpoint "$mount_dir" --noheadings --output UUID) ||
    fail "$mount_dir must be mounted before starting ModelHub."
[ "$mount_uuid" = "$expected_uuid" ] ||
    fail "$mount_dir is not mounted from the expected filesystem UUID."
mount_type=$(findmnt --mountpoint "$mount_dir" --noheadings --output FSTYPE)
[ "$mount_type" = ext4 ] || fail "$mount_dir is not an ext4 filesystem."

[ -d "$data_dir" ] && [ "$(realpath -e "$data_dir")" = "$data_dir" ] ||
    fail "$data_dir must exist as a directory beneath the EBS mount."
data_uuid=$(findmnt --target "$data_dir" --noheadings --output UUID)
[ "$data_uuid" = "$expected_uuid" ] ||
    fail "$data_dir must be on the expected EBS filesystem."

printf 'Verified ext4 mount: %s (UUID %s); PostgreSQL directory: %s\n' "$mount_dir" "$mount_uuid" "$data_dir"
