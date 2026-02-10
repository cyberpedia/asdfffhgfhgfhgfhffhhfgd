# Cerberus Installation Guide (Admin)

## Prerequisites
- Ubuntu 22.04+ host with Docker Engine and Compose plugin.
- Domain and DNS control for `frontend`, `api`, and `realtime` subdomains.
- Outbound network access for image pulls and ACME certificate issuance.

## Single-Node Production Deployment
1. Copy production env file:
   ```bash
   cp .env.example .env
   ```
2. Set required variables:
   - `LE_EMAIL`
   - `BACKEND_HOST`
   - `FRONTEND_HOST`
   - `REALTIME_HOST`
   - `POSTGRES_PASSWORD`
   - `JWT_SECRET`
   - `MINIO_ROOT_USER` / `MINIO_ROOT_PASSWORD`
3. Launch stack:
   ```bash
   docker compose -f /opt/cerberus/production/docker-compose.yml up -d
   ```
4. Verify health:
   ```bash
   /opt/cerberus/scripts/health-check.sh
   ```

## Kubernetes Deployment (Future Phase)
- Apply base manifests:
  ```bash
  kubectl apply -f /opt/cerberus/k8s/base/
  ```
- Confirm namespace, pods, and HPA are healthy before enabling traffic.

## Post-Install Hardening
- Apply firewall rules from `/opt/cerberus/config/ufw-rules.conf`.
- Enable fail2ban using `/etc/fail2ban/jail.local`.
- Rotate all bootstrap credentials after first login.
