# NetPulse

A device monitoring dashboard backed by FastAPI and React + Vite. Register routers, switches, and servers; change their reported status; and review alerts when a device transitions offline. Device and alert data are held in memory and reset when the backend restarts.

## Requirements

- Python 3.10 or newer
- Node.js 20.19+ or 22.12+

## Run the backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The API health check is at `http://localhost:8000/health`; interactive API docs are at `http://localhost:8000/docs`.

## Run the frontend

In a second terminal, from the repository root:

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

Open `http://localhost:5173`. Set `VITE_API_BASE_URL` in `frontend/.env` to use a different backend URL.

## API

- `GET /devices` lists registered devices.
- `POST /devices` registers a router, switch, or server with an IPv4 address.
- `GET /devices/{device_id}` retrieves a device.
- `PATCH /devices/{device_id}/status` changes its reported status.
- `GET /alerts` lists alerts created when devices transition offline.

## Test

```bash
cd backend
.venv/bin/python -m pytest -q
```

## Versioning

The current version is recorded in `VERSION`. Update it using Semantic Versioning before preparing a release. Create annotated Git tags and push them only after a GitHub remote has been configured.