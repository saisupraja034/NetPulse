# Project Architecture & Coding Standards

## Stack
- Backend: Python FastAPI located in `/backend` (runs on port `8000`).
- Frontend: React + Vite located in `/frontend` (runs on port `5173`).
- Product: NetPulse device inventory and status dashboard.

## Frontend Conventions
- Keep all API calls centralized in `frontend/src/api/` using `import.meta.env.VITE_API_BASE_URL`.
- Match device and alert payloads strictly to the Pydantic models in `backend/app/models.py`.
- Use functional components, React hooks, and explicit loading/error states for every API call.
- Never hardcode `http://localhost:8000` inside UI components.
- Never commit `.env` files; always update `.env.example` when adding environment variables.