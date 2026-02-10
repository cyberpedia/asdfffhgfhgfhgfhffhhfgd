# Challenge Creation Guide

## Required Metadata
- Title, category, difficulty, points
- Description and solve criteria
- Deployment profile (docker/firecracker/terraform)

## Security Best Practices
- Avoid embedding live credentials.
- Add resource limits and timeouts.
- Provide deterministic health checks.

## Flag Management
- Use per-instance or rotating flags for high-risk challenges.
- Never log raw flags in plaintext.
