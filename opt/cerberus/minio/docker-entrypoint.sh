#!/bin/sh
set -eu

MINIO_DATA_ROOT="/data"
LOOP_DIR="${MINIO_DATA_ROOT}/loopbacks"
DRIVE_DIR="${MINIO_DATA_ROOT}/drives"
DRIVE_SIZE_MB="${MINIO_LOOP_DRIVE_SIZE_MB:-4096}"

mkdir -p "$LOOP_DIR" "$DRIVE_DIR"

create_loop_drive() {
  idx="$1"
  img="$LOOP_DIR/drive${idx}.img"
  mnt="$DRIVE_DIR/drive${idx}"
  mkdir -p "$mnt"

  if [ ! -f "$img" ]; then
    dd if=/dev/zero of="$img" bs=1M count="$DRIVE_SIZE_MB" status=none
  fi

  if command -v losetup >/dev/null 2>&1 && command -v mkfs.xfs >/dev/null 2>&1; then
    loopdev="$(losetup -f --show "$img" || true)"
    if [ -n "$loopdev" ]; then
      if ! blkid "$loopdev" >/dev/null 2>&1; then
        mkfs.xfs -f "$loopdev" >/dev/null 2>&1 || true
      fi
      mountpoint -q "$mnt" || mount "$loopdev" "$mnt" || true
      echo "$mnt"
      return
    fi
  fi

  # Fallback when loop devices/capabilities are unavailable in container runtime.
  echo "[WARN] Loopback setup unavailable for drive${idx}, falling back to directory backend" >&2
  echo "$mnt"
}

D1="$(create_loop_drive 1)"
D2="$(create_loop_drive 2)"
D3="$(create_loop_drive 3)"
D4="$(create_loop_drive 4)"

export MINIO_KMS_SECRET_KEY="${MINIO_KMS_SECRET_KEY:-cerberus-default-key:changeme-32-byte-minimum-secret}"

exec minio server \
  --certs-dir /certs \
  --console-address ":9001" \
  "$D1" "$D2" "$D3" "$D4"
