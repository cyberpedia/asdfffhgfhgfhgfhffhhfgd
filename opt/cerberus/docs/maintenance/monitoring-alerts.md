# Monitoring & Alerts

## Core Metrics
- Availability (uptime)
- API latency p50/p95/p99
- HTTP 5xx and auth failures
- Queue lag and Redis memory
- DB replication lag

## Alert Priorities
- P1: Platform down, data loss risk, breach indicators
- P2: Partial outage, major latency, autoscaling failure
- P3: Minor degradations and warning thresholds

## Notification Paths
- PagerDuty / On-call rotation for P1-P2
- Slack/email for P3

## Dashboard Standards
- Include runbook links on each panel.
- Show SLO and error budget burn rate.
