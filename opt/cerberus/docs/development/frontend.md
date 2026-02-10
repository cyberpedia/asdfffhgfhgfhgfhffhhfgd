# Frontend Development

## Stack
- Next.js App Router
- TypeScript
- Tailwind

## Local Commands
```bash
cd /opt/cerberus/frontend
npm ci
npm run dev
npm run test
```

## Typed Client Contract
- Consume backend endpoints from `openapi.json` generated artifact.
- Keep `src/types` synchronized with API changes.

## TypeDoc
Run:
```bash
cd /opt/cerberus/frontend
npx typedoc --options typedoc.json
```
