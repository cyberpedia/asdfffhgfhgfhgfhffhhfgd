# Backend Development

## Stack
- FastAPI + Pydantic
- SQLAlchemy + Alembic
- Domain/application layering with ports/adapters

## Local Workflow
```bash
cd /opt/cerberus/backend
make test
```

## API Docs Generation
```bash
cd /opt/cerberus/backend
python scripts/export_openapi.py
```
Generates `/opt/cerberus/docs/api/openapi.json`.

## Sphinx
Sphinx config is under `/opt/cerberus/docs/sphinx`.
Use:
```bash
make -C /opt/cerberus/docs/sphinx html
```
