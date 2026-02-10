# Troubleshooting Guide

## Service Won't Start
- Inspect compose service logs:
  ```bash
  docker compose -f /opt/cerberus/production/docker-compose.yml logs <service>
  ```
- Validate environment variables and image tags.

## Database Connectivity Errors
- Verify Postgres container readiness.
- Check credentials in env or secret provider.
- Run network test from backend container:
  ```bash
  docker exec -it <backend_container> nc -zv postgres-primary 5432
  ```

## High Latency / Timeouts
- Check Traefik and backend logs for 5xx bursts.
- Inspect Redis health and memory pressure.
- Confirm autoscaling thresholds and resource limits.

## ACME/TLS Issues
- Ensure DNS records point to correct host.
- Verify port 80/443 reachability.
- Inspect `traefik_letsencrypt` volume permissions.
