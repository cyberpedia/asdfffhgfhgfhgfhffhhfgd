#!/usr/bin/env bash
set -euo pipefail

OUT_DIR="/opt/cerberus/reports"
mkdir -p "$OUT_DIR"
REPORT="$OUT_DIR/weekly-$(date +%Y%m%d).txt"

echo "Cerberus Weekly Report $(date -u)" > "$REPORT"
echo "" >> "$REPORT"
echo "## Container Status" >> "$REPORT"
docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Image}}' >> "$REPORT"

echo "" >> "$REPORT"
echo "## Disk Usage" >> "$REPORT"
df -h >> "$REPORT"

echo "" >> "$REPORT"
echo "## Data Retention Checks" >> "$REPORT"
echo "- Verify GDPR deletion jobs succeeded this week" >> "$REPORT"
echo "- Verify backup retention policy compliance" >> "$REPORT"

echo "Wrote $REPORT"
