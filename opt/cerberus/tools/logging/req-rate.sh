#!/usr/bin/env bash
set -euo pipefail
LOG_FILE="${1:-/var/log/nginx/access.log}"
awk '{print $4}' "$LOG_FILE" | cut -d: -f1,2,3 | tr -d '[' | sort | uniq -c | sort -nr | head -n 20
