from copy import deepcopy
from typing import Any

from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from app.config import ALERTS_COLLECTION, DEVICES_COLLECTION


class MongoDeviceRepository:
    def __init__(self, database: Any) -> None:
        self._devices = database[DEVICES_COLLECTION]
        self._alerts = database[ALERTS_COLLECTION]

    def add_device(self, device: dict[str, Any]) -> dict[str, Any] | None:
        payload = deepcopy(device)
        try:
            self._devices.insert_one(payload)
        except DuplicateKeyError:
            return None
        return payload

    def list_devices(self) -> list[dict[str, Any]]:
        return [self._without_object_id(row) for row in self._devices.find().sort("device_id", 1)]

    def get_device(self, device_id: str) -> dict[str, Any] | None:
        row = self._devices.find_one({"device_id": device_id})
        return self._without_object_id(row) if row is not None else None

    def update_status(self, device_id: str, device_status: str) -> dict[str, Any] | None:
        row = self._devices.find_one_and_update(
            {"device_id": device_id},
            {"$set": {"status": device_status}},
            return_document=ReturnDocument.AFTER,
        )
        return self._without_object_id(row) if row is not None else None

    def save_alert(self, alert: dict[str, Any]) -> dict[str, Any]:
        payload = deepcopy(alert)
        self._alerts.insert_one(payload)
        return payload

    def list_alerts(self) -> list[dict[str, Any]]:
        rows = self._alerts.find().sort("timestamp", 1)
        return [self._without_object_id(row) for row in rows]

    @staticmethod
    def _without_object_id(document: dict[str, Any]) -> dict[str, Any]:
        payload = dict(document)
        payload.pop("_id", None)
        return payload