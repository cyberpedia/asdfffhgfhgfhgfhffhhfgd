# Runbook: Flag Leakage (Rotation Procedures)

## Trigger
- Public leak, accidental exposure, or suspected compromise of challenge flag material

## Response
1. Freeze affected challenge scoring.
2. Generate and deploy new flags for impacted challenges.
3. Invalidate leaked submissions and recompute scoreboard if required.
4. Notify players with transparent incident statement.

## Preventive Controls
- Reduce plaintext flag exposure in logs.
- Enforce secret scanning in CI.
- Add challenge-specific leak canaries.
