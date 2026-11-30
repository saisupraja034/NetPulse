const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

export type Item = {
  id: number
  name: string
  description: string | null
}

export type ItemCreate = {
  name: string
  description?: string
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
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

  if (response.status === 204) return undefined as T
  return response.json() as Promise<T>
}

export function listItems(signal?: AbortSignal) {
  return request<Item[]>('/items', { signal })
}

export function createItem(payload: ItemCreate) {
  return request<Item>('/items', { method: 'POST', body: JSON.stringify(payload) })
}

export function deleteItem(itemId: number) {
  return request<void>(`/items/${itemId}`, { method: 'DELETE' })
}

export function checkHealth(signal?: AbortSignal) {
  return request<{ status: string }>('/health', { signal })
}