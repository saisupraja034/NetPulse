# Phase 4 Capstone

This repository contains three related projects:

- `fastapi_react/` - standalone FastAPI + React Items CRUD walkthrough.
- `netpluse_sql/` - NetPulse device-monitoring API backed by MySQL, with its React dashboard in `netpluse_sql/frontend/`.
- `netplusse_mongodb/` - NetPulse API with an in-memory default and optional MongoDB persistence.

NetPulse records device status supplied through the API. It does not ping or probe real devices. See each project's README for its complete API and architecture notes.

## NetPulse SQL + dashboard

Start the API in one terminal:

```bash
cd netpluse_sql
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

Set MySQL values in `netpluse_sql/.env` before applying migrations. Then start the dashboard in another terminal:

```bash
cd netpluse_sql/frontend
cp .env.example .env
npm install
npm run dev
```

Open `http://localhost:5173`; API docs are at `http://127.0.0.1:8000/docs`.

## FastAPI + React walkthrough

Start the API:

```bash
cd fastapi_react/backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

In a second terminal:

```bash
cd fastapi_react/frontend
cp .env.example .env
npm install
npm run dev
```

The Items UI supports create, list, and delete operations. Its API docs are at `http://127.0.0.1:8000/docs`.

## NetPulse MongoDB

The API uses memory by default, so it can run without MongoDB:

```bash
cd netplusse_mongodb
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --port 8002
```

To enable MongoDB, copy `netplusse_mongodb/.env.example` to `.env` in that directory and set `REPOSITORY_BACKEND=mongo` plus the connection settings before starting the API.

## Tests and builds

Run the API suites from each backend project root:

```bash
cd fastapi_react/backend && .venv/bin/python -m pytest -q
cd ../../netpluse_sql && .venv/bin/python -m pytest -q
cd ../netplusse_mongodb && .venv/bin/python -m pytest -q
```

Build the two frontends from their directories with `npm run build`; run `npm run lint` there for lint checks.# NetPulse

A small modular FastAPI network-device monitoring API. Device and alert state is
stored in MySQL and persists across application restarts. The API does not
contact or probe real devices.

## Run

Create and activate a virtual environment, then install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

Configure `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD` in the
ignored `.env` file. `DATABASE_URL` can optionally provide the complete
`mysql+pymysql` connection URL. Create or select the target database, then apply
the schema with `alembic upgrade head` before starting the API.

For a local database configuration, start from the example file:

```bash
cp .env.example .env
```

Open `http://127.0.0.1:8000/docs` for the six endpoints. FastAPI builds
`/openapi.json` from the route declarations, request/response models, examples,
and documented error responses.

## Run the frontend

After starting the API, use a second terminal:

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

Open `http://localhost:5173`. The dashboard uses the API URL in
`frontend/.env` and provides device registration, status updates, inventory
counts, and offline alerts.

The API provides `POST /devices` (201), `GET /devices`,
`GET /devices/{device_id}`, `PATCH /devices/{device_id}/status`, `GET /alerts`,
and `GET /health` (`{"status":"ok"}`). Duplicate IDs return 409 and unknown
device IDs return 404.

## Swagger Walkthrough

In `POST /devices`, register this device and expect HTTP 201:

```json
{
	"device_id": "RTR-101",
	"name": "Branch Router",
	"device_type": "router",
	"ip_address": "192.168.10.1",
	"status": "online"
}
```

In `PATCH /devices/{device_id}/status`, set `device_id` to `RTR-101` and send
`{"status":"offline"}`. Expect HTTP 200 and an offline response. Run
`GET /alerts`: it should contain one alert for `RTR-101`. Repeat the PATCH and
GET; the alert count remains one. Re-registering `RTR-101` returns HTTP 409.
Restart the server for a clean run because in-memory data resets on restart.

## Architecture

- Routes validate HTTP requests and translate service exceptions into HTTP errors.
- The service owns registration, lookup, and online-to-offline transition rules.
- The repository owns in-memory dictionaries/lists and returns copies of stored data.
- The event function creates and stores an alert through the repository interface.

The repository is passed into `DeviceService`, so the MySQL-backed repository
can replace the in-memory implementation without moving business rules into the
storage layer. NetPulse remains one deployable modular monolith: all layers run
in one application process and are packaged as one service.

## Tests

```bash
python -m pytest -q
```