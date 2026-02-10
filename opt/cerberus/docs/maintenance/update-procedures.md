# Update Procedures (Zero Downtime)

## Pre-Update
- Confirm backups are recent.
- Run smoke tests and dependency scan.
- Announce maintenance window if needed.

## Deployment
```bash
/opt/cerberus/scripts/update.sh
```
- Pull latest signed images.
- Perform rolling service updates.
- Monitor health gates and auto-rollback on failure.

## Post-Update
- Verify all health checks and user login flow.
- Archive deployment report.
