# Architecture & ADR Index

## System Overview
Cerberus is split into backend API (FastAPI), frontend (Next.js), realtime service (Socket.io), data plane (Postgres/Redis/MinIO), and challenge orchestration services.

## ADR-001: API-first platform
- Decision: FastAPI OpenAPI-driven backend contract.
- Rationale: Client compatibility and contract testing.

## ADR-002: Edge routing with Traefik
- Decision: Traefik terminates TLS and routes app services.
- Rationale: Automatic certificates and simple compose migration.

## ADR-003: Progressive move to Kubernetes
- Decision: Maintain compose for MVP and K8s manifests for scale.
- Rationale: Incremental adoption and operational continuity.

## Diagrams
- Mermaid: `docs/diagrams/architecture.mmd`
- D2: `docs/diagrams/topology.d2`
