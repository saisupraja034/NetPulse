from datetime import datetime
from ipaddress import IPv4Address, ip_address
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

DeviceType = Literal["router", "switch", "server"]
DeviceStatus = Literal["online", "offline"]


class DeviceCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    device_id: str = Field(min_length=1, max_length=100)
    name: str = Field(min_length=1, max_length=255)
    device_type: DeviceType
    ip_address: str
    status: DeviceStatus = "online"
    location: str | None = Field(default=None, max_length=255)

    @field_validator("ip_address")
    @classmethod
    def validate_ipv4(cls, value: str) -> str:
        try:
            address = ip_address(value)
        except ValueError as exc:
            raise ValueError("ip_address must be a valid IPv4 address") from exc
        if not isinstance(address, IPv4Address):
            raise ValueError("ip_address must be a valid IPv4 address")
        return str(address)


class DeviceResponse(BaseModel):
    device_id: str
    name: str
    device_type: DeviceType
    ip_address: str
    status: DeviceStatus
    location: str | None = None


class StatusUpdate(BaseModel):
    status: DeviceStatus


class AlertResponse(BaseModel):
    device_id: str
    message: str
    timestamp: datetime