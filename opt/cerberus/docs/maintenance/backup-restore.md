# Backup and Restore

## Backup Policy
- Postgres base backup daily + WAL archival every 5 minutes.
- Redis snapshot daily.
- MinIO bucket versioning enabled.

## Restore Drill (Quarterly)
1. Provision isolated restore environment.
2. Restore latest full backup and replay WAL.
3. Verify application-level consistency checks.
4. Record RTO/RPO metrics.

## Validation Checklist
- [ ] Critical tables restored
- [ ] Admin auth works
- [ ] Scoreboard integrity checks pass
