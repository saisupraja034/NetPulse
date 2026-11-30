from app.config import ALERTS_COLLECTION, DEVICES_COLLECTION


def ensure_indexes(database) -> None:
    database[DEVICES_COLLECTION].create_index(
        "device_id",
        unique=True,
        name="device_id_unique",
    )
    database[ALERTS_COLLECTION].create_index(
        [("device_id", 1), ("timestamp", 1)],
        name="device_alert_timeline",
    )