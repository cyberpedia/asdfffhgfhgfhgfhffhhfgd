# Testing Strategy

## Backend
- Unit tests for domain and application services.
- API tests for auth, challenge, submission, and admin routes.
- Security tests for rate limiting and request-signing enforcement.

## Frontend
- Component tests (Jest/RTL)
- E2E smoke tests (Cypress)

## Ops Validation
- Compose config lint and dry-run checks
- Kubernetes schema validation
- Chaos drills for DB failover and realtime disruption
