from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.models import AlertResponse, DeviceCreate, DeviceResponse, StatusUpdate
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)

router = APIRouter()


def get_service(request: Request) -> DeviceService:
    return DeviceService(request.app.state.repository)


@router.post(
    "/devices",
    response_model=DeviceResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_device(
    payload: DeviceCreate,
    service: DeviceService = Depends(get_service),
) -> DeviceResponse:
    try:
        return service.register(payload.model_dump())
    except DeviceAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f'Device {exc} is already registered',
        ) from exc


@router.get("/devices", response_model=list[DeviceResponse])
def list_devices(
    service: DeviceService = Depends(get_service),
) -> list[DeviceResponse]:
    return service.list_devices()


@router.get("/devices/{device_id}", response_model=DeviceResponse)
def get_device(
    device_id: str,
    service: DeviceService = Depends(get_service),
) -> DeviceResponse:
    try:
        return service.get_device(device_id)
    except DeviceNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'Device {device_id} was not found',
        ) from exc


@router.patch("/devices/{device_id}/status", response_model=DeviceResponse)
def update_device_status(
    device_id: str,
    payload: StatusUpdate,
    service: DeviceService = Depends(get_service),
) -> DeviceResponse:
    try:
        return service.update_status(device_id, payload.status)
    except DeviceNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'Device {device_id} was not found',
        ) from exc


@router.get("/alerts", response_model=list[AlertResponse])
def list_alerts(
    service: DeviceService = Depends(get_service),
) -> list[AlertResponse]:
    return service.list_alerts()