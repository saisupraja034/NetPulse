from copy import deepcopy
from threading import RLock
from typing import Any


class InMemoryDeviceRepository:
    def __init__(self) -> None:
        self._devices: dict[str, dict[str, Any]] = {}
        self._alerts: list[dict[str, Any]] = []
        self._lock = RLock()

    def add_device(self, device: dict[str, Any]) -> dict[str, Any] | None:
        with self._lock:
            device_id = device["device_id"]
            if device_id in self._devices:
                return None
            self._devices[device_id] = deepcopy(device)
            return deepcopy(self._devices[device_id])

    def list_devices(self) -> list[dict[str, Any]]:
        with self._lock:
            return deepcopy(list(self._devices.values()))

    def get_device(self, device_id: str) -> dict[str, Any] | None:
        with self._lock:
            device = self._devices.get(device_id)
            return deepcopy(device) if device is not None else None

    def update_status(self, device_id: str, status: str) -> dict[str, Any] | None:
        with self._lock:
            device = self._devices.get(device_id)
            if device is None:
                return None
            device["status"] = status
            return deepcopy(device)

    def save_alert(self, alert: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            stored = deepcopy(alert)
            self._alerts.append(stored)
            return deepcopy(stored)

    def list_alerts(self) -> list[dict[str, Any]]:
        with self._lock:
            return deepcopy(self._alerts)