# NetPulse MongoDB

FastAPI device-monitoring API with an in-memory default and an optional MongoDB repository. It does not ping or probe devices; status changes are explicit API requests.

## Run

From this directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8002
```

By default, the API uses isolated in-memory storage. To use MongoDB, start a local MongoDB server and set `REPOSITORY_BACKEND=mongo` in `.env`. The app checks connectivity and creates a unique index on `device_id` at startup. Device and alert state resets after restart when using memory storage.

Open `http://127.0.0.1:8002/docs` for the interactive API contract.

## API

- `GET /health`
- `POST /devices`
- `GET /devices`
- `GET /devices/{device_id}`
- `PATCH /devices/{device_id}/status`
- `GET /alerts`

An alert is recorded only when a device changes from online to offline. Repeating the offline status does not create duplicate alerts.

## Tests

The API tests use the in-memory repository and do not require MongoDB:

```bash
python -m pytest -q
```

## MongoDB verification

After selecting `REPOSITORY_BACKEND=mongo`, start the server and register a device through Swagger. Restart the server and verify it remains in `GET /devices`. Never point destructive integration tests at a non-test database.