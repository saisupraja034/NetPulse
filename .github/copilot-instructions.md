# NetPulse Project Guidance

## Architecture
- FastAPI backend and MySQL persistence live at the repository root.
- React + TypeScript + Vite frontend lives in `/frontend`.
- Backend API routes and Pydantic contracts live in `/app`.

## Frontend Rules
- Centralize HTTP calls in `frontend/src/api/` and use `VITE_API_BASE_URL`.
- Keep frontend request and response types aligned with `app/models.py`.
- Include loading and error states for API-driven views.
- Do not commit `.env` files; update `.env.example` when configuration changes.