#!/usr/bin/env bash
set -euo pipefail

LOG_FILE="/var/log/cerberus-setup.log"
mkdir -p "$(dirname "$LOG_FILE")"
touch "$LOG_FILE"
chmod 0600 "$LOG_FILE"
exec > >(tee -a "$LOG_FILE") 2>&1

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

install_docker_repo() {
  apt-get update -y
  DEBIAN_FRONTEND=noninteractive apt-get install -y ca-certificates curl gnupg uidmap dbus-user-session slirp4netns fuse-overlayfs

  install -m 0755 -d /etc/apt/keyrings
  if [[ ! -f /etc/apt/keyrings/docker.asc ]]; then
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
    chmod a+r /etc/apt/keyrings/docker.asc
  fi

  local arch codename
  arch="$(dpkg --print-architecture)"
  codename="$(. /etc/os-release && echo "$VERSION_CODENAME")"

  cat > /etc/apt/sources.list.d/docker.list <<EOFREPO
deb [arch=${arch} signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu ${codename} stable
EOFREPO

  apt-get update -y
}

install_docker_packages() {
  DEBIAN_FRONTEND=noninteractive apt-get install -y \
    docker-ce \
    docker-ce-cli \
    containerd.io \
    docker-buildx-plugin \
    docker-compose-plugin \
    docker-ce-rootless-extras
}

setup_rootless_for_cerberus() {
  if ! id -u cerberus >/dev/null 2>&1; then
    echo "[ERROR] User cerberus does not exist. Run 01-hard-system.sh first."
    exit 1
  fi

  local subuid_line="cerberus:100000:65536"
  local subgid_line="cerberus:100000:65536"

  touch /etc/subuid /etc/subgid
  backup_once /etc/subuid
  backup_once /etc/subgid

  if ! grep -q '^cerberus:' /etc/subuid; then
    echo "$subuid_line" >> /etc/subuid
  fi
  if ! grep -q '^cerberus:' /etc/subgid; then
    echo "$subgid_line" >> /etc/subgid
  fi

  if su - cerberus -c 'dockerd-rootless-setuptool.sh check' >/dev/null 2>&1; then
    su - cerberus -c 'dockerd-rootless-setuptool.sh install -f'
    loginctl enable-linger cerberus || true
    echo "[INFO] Rootless Docker configured for cerberus"
  else
    echo "[WARN] Rootless Docker prerequisites not met; enabling standard Docker daemon fallback"
    usermod -aG docker cerberus
    systemctl enable --now docker
  fi
}

verify() {
  echo "[INFO] Verification"
  docker --version
  docker compose version

  if su - cerberus -c 'command -v docker >/dev/null 2>&1'; then
    su - cerberus -c 'docker ps' || true
  else
    docker ps || true
  fi
}

main() {
  require_root
  install_docker_repo
  install_docker_packages
  setup_rootless_for_cerberus
  verify
  echo "[INFO] Docker setup complete"
}

main "$@"
