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
  if [[ -e "$target" ]]; then
    local stamp="${target}.cerberus.bak"
    if [[ ! -e "$stamp" ]]; then
      cp -a "$target" "$stamp"
      echo "[INFO] Backup created: $stamp"
    fi
  fi
}

ensure_line() {
  local file="$1"
  local pattern="$2"
  local newline="$3"
  touch "$file"
  if grep -Eq "$pattern" "$file"; then
    sed -ri "s|$pattern|$newline|" "$file"
  else
    printf '%s\n' "$newline" >> "$file"
  fi
}

ensure_user() {
  if id -u cerberus >/dev/null 2>&1; then
    local current_uid
    current_uid="$(id -u cerberus)"
    if [[ "$current_uid" != "1337" ]]; then
      usermod -u 1337 cerberus
      echo "[INFO] Updated cerberus UID to 1337"
    fi
  else
    useradd -m -u 1337 -s /bin/bash cerberus
    echo "[INFO] Created user cerberus with UID 1337"
  fi

  passwd -l cerberus >/dev/null 2>&1 || true

  install -d -m 0700 -o cerberus -g cerberus /home/cerberus/.ssh
  if [[ ! -f /home/cerberus/.ssh/authorized_keys ]]; then
    install -m 0600 -o cerberus -g cerberus /dev/null /home/cerberus/.ssh/authorized_keys
    echo "[WARN] /home/cerberus/.ssh/authorized_keys is empty. Add SSH keys before disabling root access remotely."
  fi
}

harden_ssh() {
  backup_once /etc/ssh/sshd_config
  install -d -m 0755 /etc/ssh/sshd_config.d
  cat > /etc/ssh/sshd_config.d/99-cerberus-hardening.conf <<'SSHEOF'
PermitRootLogin no
PasswordAuthentication no
ChallengeResponseAuthentication no
UsePAM yes
PubkeyAuthentication yes
AllowUsers cerberus
SSHEOF

  if systemctl list-unit-files | grep -q '^ssh\.service'; then
    systemctl reload ssh || systemctl restart ssh
  elif systemctl list-unit-files | grep -q '^sshd\.service'; then
    systemctl reload sshd || systemctl restart sshd
  fi
}

configure_sysctl() {
  backup_once /etc/sysctl.conf
  local file="/etc/sysctl.d/99-cerberus.conf"
  cat > "$file" <<'SYSCTLEOF'
net.core.somaxconn = 65535
vm.swappiness = 10
SYSCTLEOF
  sysctl --system >/dev/null
}

configure_auditd() {
  apt-get update -y
  DEBIAN_FRONTEND=noninteractive apt-get install -y auditd audispd-plugins

  local rules="/etc/audit/rules.d/cerberus.rules"
  backup_once "$rules"
  cat > "$rules" <<'AUDITEOF'
-w /etc/passwd -p wa -k identity
-w /opt/cerberus -p wa -k cerberus-config
-a always,exit -F arch=b64 -S execve -F euid=0 -k privileged-cmd
-a always,exit -F arch=b32 -S execve -F euid=0 -k privileged-cmd
AUDITEOF

  augenrules --load
  systemctl enable --now auditd
}

configure_ufw() {
  DEBIAN_FRONTEND=noninteractive apt-get install -y ufw
  local ufw_conf="/opt/cerberus/config/ufw-rules.conf"
  if [[ ! -f "$ufw_conf" ]]; then
    echo "[ERROR] Missing UFW config file at $ufw_conf"
    exit 1
  fi

  local lan_cidr
  lan_cidr="$(awk -F= '/^LAN_CIDR=/{print $2}' "$ufw_conf")"
  [[ -z "$lan_cidr" ]] && lan_cidr="192.168.0.0/16"

  ufw --force reset
  ufw default deny incoming
  ufw default allow outgoing
  ufw allow from "$lan_cidr" to any port 22 proto tcp
  ufw allow 80/tcp
  ufw allow 443/tcp
  ufw --force enable
}

configure_fail2ban() {
  DEBIAN_FRONTEND=noninteractive apt-get install -y fail2ban
  backup_once /etc/fail2ban/jail.local

  if [[ -f /opt/cerberus/config/jail.local ]]; then
    install -m 0644 /opt/cerberus/config/jail.local /etc/fail2ban/jail.local
  elif [[ -f /workspace/asdfffhgfhgfhgfhffhhfgd/etc/fail2ban/jail.local ]]; then
    install -m 0644 /workspace/asdfffhgfhgfhgfhffhhfgd/etc/fail2ban/jail.local /etc/fail2ban/jail.local
  else
    echo "[ERROR] fail2ban jail.local not found"
    exit 1
  fi

  systemctl enable --now fail2ban
  systemctl restart fail2ban
}

main() {
  require_root
  echo "[INFO] Starting Cerberus hardening"

  ensure_user
  harden_ssh
  configure_sysctl
  configure_auditd
  configure_ufw
  configure_fail2ban

  echo "[INFO] Verification"
  ufw status verbose || true
  fail2ban-client status sshd || true
  auditctl -l || true
  echo "[INFO] Hardening complete"
}

main "$@"
