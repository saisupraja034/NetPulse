from datetime import datetime, timezone
from typing import Any

from app.repositories.device_repository import InMemoryDeviceRepository


class DeviceAlreadyExistsError(Exception):
    pass


class DeviceNotFoundError(Exception):
    pass


class DeviceService:
    def __init__(self, repository: InMemoryDeviceRepository) -> None:
        self.repository = repository

    def register(self, device: dict[str, Any]) -> dict[str, Any]:
        saved = self.repository.add_device(device)
        if saved is None:
            raise DeviceAlreadyExistsError(device["device_id"])
        return saved

    def list_devices(self) -> list[dict[str, Any]]:
        return self.repository.list_devices()

    def get_device(self, device_id: str) -> dict[str, Any]:
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(device_id)
        return device

    def update_status(self, device_id: str, status: str) -> dict[str, Any]:
        device = self.get_device(device_id)
        updated = self.repository.update_status(device_id, status)
        if updated is None:
            raise DeviceNotFoundError(device_id)
        if device["status"] == "online" and status == "offline":
            self.repository.save_alert(
                {
                    "device_id": device_id,
                    "message": f'{device["name"]} changed to offline.',
                    "timestamp": datetime.now(timezone.utc),
                }
            )
        return updated

    def list_alerts(self) -> list[dict[str, Any]]:
        return self.repository.list_alerts()