from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import MONGODB_DB_NAME, REPOSITORY_BACKEND
from app.db.collections import ensure_indexes
from app.db.mongo import create_mongo_client
from app.repositories.device_repository import InMemoryDeviceRepository
from app.repositories.mongo_device_repository import MongoDeviceRepository
from app.routes.devices import router


def create_app(repository: Any | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        mongo_client = None
        if repository is not None:
            app.state.repository = repository
        elif REPOSITORY_BACKEND == "memory":
            app.state.repository = InMemoryDeviceRepository()
        elif REPOSITORY_BACKEND == "mongo":
            mongo_client = create_mongo_client()
            database = mongo_client[MONGODB_DB_NAME]
            database.command("ping")
            ensure_indexes(database)
            app.state.repository = MongoDeviceRepository(database)
        else:
            raise RuntimeError("REPOSITORY_BACKEND must be 'memory' or 'mongo'")

        try:
            yield
        finally:
            if mongo_client is not None:
                mongo_client.close()

    app = FastAPI(title="NetPulse MongoDB", version="1.0.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:5174",
            "http://127.0.0.1:5174",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(router)
    return app


app = create_app()