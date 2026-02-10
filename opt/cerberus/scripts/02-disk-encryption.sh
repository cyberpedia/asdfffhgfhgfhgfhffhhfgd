#!/usr/bin/env bash
set -euo pipefail

LOG_FILE="/var/log/cerberus-setup.log"
mkdir -p "$(dirname "$LOG_FILE")"
touch "$LOG_FILE"
chmod 0600 "$LOG_FILE"
exec > >(tee -a "$LOG_FILE") 2>&1

DISK="/dev/nvme1n1"
MAPPER_NAME="cerberus-data"
CRYPTTAB_FILE="/etc/crypttab"

require_root() {
  if [[ "${EUID}" -ne 0 ]]; then
    echo "[ERROR] Must run as root"
    exit 1
  fi
}

backup_once() {
  local target="$1"
  if [[ -e "$target" && ! -e "${target}.cerberus.bak" ]]; then
    cp -a "$target" "${target}.cerberus.bak"
    echo "[INFO] Backup created: ${target}.cerberus.bak"
  fi
}

ensure_packages() {
  apt-get update -y
  DEBIAN_FRONTEND=noninteractive apt-get install -y cryptsetup systemd tpm2-tools
}

check_requirements() {
  if [[ ! -b "$DISK" ]]; then
    echo "[ERROR] Disk $DISK not found"
    exit 1
  fi

  if lsblk -n -o MOUNTPOINT "$DISK" | grep -q '/'; then
    echo "[ERROR] Refusing to encrypt $DISK because it appears mounted"
    exit 1
  fi

  if ! modprobe tpm_tis 2>/dev/null; then
    echo "[WARN] Could not load tpm_tis module; continuing with passphrase-only fallback"
  fi

  if ! command -v tpm2_getcap >/dev/null 2>&1 || ! tpm2_getcap properties-fixed >/dev/null 2>&1; then
    echo "[WARN] TPM2 device unavailable; passphrase-only unlock will be used"
    TPM_AVAILABLE=0
  else
    TPM_AVAILABLE=1
  fi
}

setup_luks() {
  if cryptsetup isLuks "$DISK"; then
    echo "[INFO] $DISK is already a LUKS device"
  else
    echo "[INFO] Initializing LUKS on $DISK (interactive passphrase prompt expected)"
    cryptsetup luksFormat "$DISK"
  fi

  if ! cryptsetup status "$MAPPER_NAME" >/dev/null 2>&1; then
    cryptsetup open "$DISK" "$MAPPER_NAME"
  fi

  backup_once "$CRYPTTAB_FILE"
  if ! grep -q "^${MAPPER_NAME}[[:space:]]" "$CRYPTTAB_FILE"; then
    echo "${MAPPER_NAME} ${DISK} none luks,discard" >> "$CRYPTTAB_FILE"
  fi

  if [[ "${TPM_AVAILABLE}" -eq 1 ]]; then
    if systemd-cryptenroll "$DISK" --wipe-slot=tpm2 --tpm2-device=auto; then
      echo "[INFO] TPM2 auto-unlock enrolled successfully"
    else
      echo "[WARN] TPM2 enrollment failed; passphrase unlock remains configured"
    fi
  fi
}

verify() {
  echo "[INFO] Verification"
  cryptsetup luksDump "$DISK" | sed -n '1,40p'
}

main() {
  require_root
  ensure_packages
  check_requirements
  setup_luks
  verify
  echo "[INFO] Disk encryption setup complete"
}

main "$@"
