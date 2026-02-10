# Runbook: Database Outage (Failover to Replica)

## Trigger
- Primary Postgres unavailable > 60s
- Backend error rate > 20% with DB connection failures

## Immediate Actions
1. Confirm outage scope via health checks and DB logs.
2. Stop write traffic (maintenance mode / read-only flag).
3. Promote replica (Patroni or manual process).
4. Repoint `CERBERUS_DATABASE_URL` to promoted node.
5. Restart backend replicas rolling.

## Validation
- Health endpoint returns OK.
- Can read/write test transaction successfully.
- Replication reconfigured for new standby.

## Post-Incident
- Capture timeline and root cause.
- Schedule failback window.
- File corrective actions and update this runbook.
