#!/usr/bin/env bash
set -euo pipefail
LOG_FILE="${1:-/var/log/syslog}"
awk '/ERROR|CRITICAL|Exception/ {print}' "$LOG_FILE" | sed 's/^[[:space:]]*//' | sort | uniq -c | sort -nr | head -n 50
