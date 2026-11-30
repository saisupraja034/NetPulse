from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.repositories.device_repository import InMemoryDeviceRepository
from app.routes.devices import router as devices_router


def create_app(repository: InMemoryDeviceRepository | None = None) -> FastAPI:
    app = FastAPI(title="NetPulse Network Monitoring", version="1.1.0")
    app.state.repository = repository or InMemoryDeviceRepository()

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(devices_router)

    @app.get("/health")
    async def health_check() -> dict[str, str]:
        return {"status": "ok", "service": "netpulse"}

    return app


app = create_app()