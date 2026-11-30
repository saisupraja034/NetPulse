const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

export type DeviceType = 'router' | 'switch' | 'server'
export type DeviceStatus = 'online' | 'offline'

export type Device = {
  device_id: string
  name: string
  device_type: DeviceType
  ip_address: string
  status: DeviceStatus
  location: string | null
}

export type DeviceCreate = Omit<Device, 'location'> & { location?: string | null }

export type Alert = {
  device_id: string
  message: string
  timestamp: string
}

type HealthResponse = { status: string; service: string }

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    credentials: 'include',
    ...options,
  })

  if (!response.ok) {
    let message = `Request failed with status ${response.status}`
    try {
      const body: { detail?: unknown } = await response.json()
      if (typeof body.detail === 'string') message = body.detail
    } catch {
      message = `Request failed with status ${response.status}`
    }
    throw new Error(message)
  }

  return response.json() as Promise<T>
}

export const api = {
  health: (signal?: AbortSignal) => request<HealthResponse>('/health', { signal }),
  listDevices: (signal?: AbortSignal) => request<Device[]>('/devices', { signal }),
  listAlerts: (signal?: AbortSignal) => request<Alert[]>('/alerts', { signal }),
  registerDevice: (device: DeviceCreate) =>
    request<Device>('/devices', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(device),
    }),
  updateStatus: (deviceId: string, status: DeviceStatus) =>
    request<Device>(`/devices/${encodeURIComponent(deviceId)}/status`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status }),
    }),
}