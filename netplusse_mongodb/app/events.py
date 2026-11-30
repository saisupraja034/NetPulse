from datetime import datetime, timezone
from typing import Any

from app.models import AlertResponse


def create_offline_alert(repository: Any, device_id: str) -> None:
    repository.save_alert(
        AlertResponse(
            device_id=device_id,
            message=f"Device {device_id} changed from online to offline.",
            timestamp=datetime.now(timezone.utc),
        ).model_dump()
    )