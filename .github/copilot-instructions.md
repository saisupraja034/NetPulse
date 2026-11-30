# NetPulse Project Guidance

## Architecture
- `fastapi_react/` contains the standalone Items CRUD sample, split into backend and frontend.
- `netpluse_sql/` contains the NetPulse MySQL API, migrations, tests, and dashboard.
- `netplusse_mongodb/` contains the NetPulse API with memory and MongoDB repository adapters.

## Frontend Rules
- Centralize HTTP calls under each frontend's `src/api/` and use `VITE_API_BASE_URL`.
- Keep frontend request and response types aligned with the corresponding backend Pydantic models.
- Include loading and error states for API-driven views.
- Do not commit `.env` files; update `.env.example` when configuration changes.