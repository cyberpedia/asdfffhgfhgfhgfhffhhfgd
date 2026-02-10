# Security Operations Guide

## Baseline Controls
- TLS termination at Traefik with ACME certificate automation.
- API rate limiting and request signing middleware.
- Redis ACL and authenticated access.
- Container isolation via dedicated internal network.

## GDPR Data Retention Automation
- Data retention windows are enforced by scheduled jobs (see `report.sh` and retention notes in maintenance docs).
- Expired personal data should be deleted or pseudonymized automatically.
- Admins must validate retention execution weekly and preserve deletion logs.

## SOC2 Evidence Collection
Collect and archive:
- Daily health-check outputs.
- Weekly update logs and rollback test logs.
- Access logs and incident timelines.
- Dashboard screenshots (uptime, response latency, error rate).

Store evidence in immutable object storage with 1-year minimum retention.

## Vulnerability Disclosure
See root `SECURITY.md` for contact, SLA, and coordinated disclosure workflow.

## Pre-Production Penetration Testing Checklist
- [ ] Authentication bypass tests
- [ ] Rate-limit and brute-force test
- [ ] SSRF and command-injection checks
- [ ] Sandbox escape attempt in challenge container
- [ ] Privilege escalation checks (admin endpoints)
- [ ] Sensitive data exposure checks (logs, backups, metrics)
- [ ] Dependency vulnerability scan and remediation sign-off
