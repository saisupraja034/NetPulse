from __future__ import annotations

from typing import Any

from app.events import create_offline_alert
from app.models import DeviceCreate, StatusUpdate


class DeviceAlreadyExistsError(Exception):
    pass


class DeviceNotFoundError(Exception):
    pass


class DeviceService:
    def __init__(self, repository: Any) -> None:
        self.repository = repository

    def register(self, device: DeviceCreate) -> dict[str, Any]:
        stored = self.repository.add_device(device.model_dump())
        if stored is None:
            raise DeviceAlreadyExistsError(device.device_id)
        return stored

    def list(self) -> list[dict[str, Any]]:
        return self.repository.list_devices()

    def get(self, device_id: str) -> dict[str, Any]:
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(device_id)
        return device

    def update_status(self, device_id: str, update: StatusUpdate) -> dict[str, Any]:
        current = self.get(device_id)
        updated = self.repository.update_status(device_id, update.status)
        if updated is None:
            raise DeviceNotFoundError(device_id)
        if current["status"] == "online" and update.status == "offline":
            create_offline_alert(self.repository, device_id)
        return updated

    def list_alerts(self) -> list[dict[str, Any]]:
        return self.repository.list_alerts()