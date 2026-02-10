# Runbook: DDoS Attack

## Trigger
- Spike in inbound requests and degraded latency
- Edge saturation alarms from Traefik/Cloudflare

## Immediate Actions
1. Enable Cloudflare under-attack mode and WAF managed rules.
2. Increase strict rate limiting at edge and API middleware.
3. Block abusive ASNs/IP ranges.
4. Prioritize critical API paths and shed non-essential traffic.

## Validation
- p95 latency stabilizes below SLO threshold.
- Error rate drops below 5%.

## Follow-up
- Preserve traffic samples and rule changes.
- Tune baseline and burst quotas.
