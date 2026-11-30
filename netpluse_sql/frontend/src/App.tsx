import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { api } from './api/client'
import type { Alert, Device, DeviceCreate, DeviceStatus } from './api/client'
import './App.css'

const emptyForm: DeviceCreate = {
  device_id: '',
  name: '',
  device_type: 'router',
  ip_address: '',
  status: 'online',
  location: '',
}

type ApiHealth = 'checking' | 'ok' | 'offline'

function App() {
  const [devices, setDevices] = useState<Device[]>([])
  const [alerts, setAlerts] = useState<Alert[]>([])
  const [health, setHealth] = useState<ApiHealth>('checking')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [form, setForm] = useState<DeviceCreate>(emptyForm)
  const [refreshToken, setRefreshToken] = useState(0)

  useEffect(() => {
    const controller = new AbortController()

    Promise.all([
      api.health(controller.signal),
      api.listDevices(controller.signal),
      api.listAlerts(controller.signal),
    ])
      .then(([healthResult, deviceResult, alertResult]) => {
        if (controller.signal.aborted) return
        setHealth(healthResult.status === 'ok' ? 'ok' : 'offline')
        setDevices(deviceResult)
        setAlerts(alertResult)
        setError('')
      })
      .catch((caught: unknown) => {
        if (controller.signal.aborted) return
        setHealth('offline')
        setError(caught instanceof Error ? caught.message : 'Unable to reach NetPulse')
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false)
      })

    return () => controller.abort()
  }, [refreshToken])

  const onlineCount = devices.filter((device) => device.status === 'online').length
  const offlineCount = devices.length - onlineCount

  function refresh() {
    setLoading(true)
    setError('')
    setRefreshToken((token) => token + 1)
  }

  function updateForm<K extends keyof DeviceCreate>(field: K, value: DeviceCreate[K]) {
    setForm((current) => ({ ...current, [field]: value }))
  }

  async function registerDevice(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setSaving(true)
    setError('')
    try {
      await api.registerDevice({
        ...form,
        location: form.location?.trim() || null,
      })
      setForm({ ...emptyForm })
      setLoading(true)
      setRefreshToken((token) => token + 1)
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Unable to register device')
    } finally {
      setSaving(false)
    }
  }

  async function updateDeviceStatus(device: Device) {
    const nextStatus: DeviceStatus = device.status === 'online' ? 'offline' : 'online'
    setError('')
    try {
      await api.updateStatus(device.device_id, nextStatus)
      setLoading(true)
      setRefreshToken((token) => token + 1)
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Unable to update device status')
    }
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <span className="brand-mark" aria-hidden="true">N</span>
          <span>NetPulse</span>
        </div>
        <span className="topbar-label">NETWORK OPERATIONS</span>
        <div className={`health health-${health}`} role="status">
          <span className="health-dot" />
          {health === 'checking' ? 'Checking API' : health === 'ok' ? 'API online' : 'API offline'}
        </div>
      </header>

      <main className="content">
        <div className="page-heading">
          <div>
            <p className="eyebrow">OPERATIONS OVERVIEW</p>
            <h1>Device monitoring</h1>
          </div>
          <button className="secondary-button" type="button" onClick={refresh} disabled={loading}>
            {loading ? 'Refreshing…' : 'Refresh'}
          </button>
        </div>

        {error && <div className="error-banner" role="alert">{error}</div>}

        <section className="metrics" aria-label="Device summary">
          <article><span>Registered</span><strong>{devices.length}</strong></article>
          <article><span>Online</span><strong>{onlineCount}</strong></article>
          <article><span>Offline</span><strong>{offlineCount}</strong></article>
          <article><span>Alerts</span><strong>{alerts.length}</strong></article>
        </section>

        <div className="workspace">
          <section className="panel devices-panel" aria-labelledby="devices-heading">
            <div className="panel-heading">
              <h2 id="devices-heading">Devices</h2>
              <span>{devices.length} total</span>
            </div>

            {loading ? (
              <div className="empty-state" role="status">Loading devices…</div>
            ) : devices.length === 0 ? (
              <div className="empty-state">No devices registered</div>
            ) : (
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th scope="col">Device</th>
                      <th scope="col">Type</th>
                      <th scope="col">IP address</th>
                      <th scope="col">Location</th>
                      <th scope="col">Status</th>
                      <th scope="col"><span className="sr-only">Action</span></th>
                    </tr>
                  </thead>
                  <tbody>
                    {devices.map((device) => (
                      <tr key={device.device_id}>
                        <td>
                          <strong>{device.name}</strong>
                          <span>{device.device_id}</span>
                        </td>
                        <td className="capitalize">{device.device_type}</td>
                        <td className="mono">{device.ip_address}</td>
                        <td>{device.location || '—'}</td>
                        <td><span className={`status status-${device.status}`}>{device.status}</span></td>
                        <td>
                          <button
                            className="status-button"
                            type="button"
                            aria-label={`Mark ${device.name} ${device.status === 'online' ? 'offline' : 'online'}`}
                            onClick={() => void updateDeviceStatus(device)}
                          >
                            Mark {device.status === 'online' ? 'offline' : 'online'}
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>

          <aside className="panel register-panel" aria-labelledby="register-heading">
            <div className="panel-heading">
              <h2 id="register-heading">Register device</h2>
            </div>
            <form onSubmit={registerDevice}>
              <label>
                Device ID
                <input
                  required
                  maxLength={64}
                  value={form.device_id}
                  onChange={(event) => updateForm('device_id', event.target.value)}
                  placeholder="RTR-101"
                />
              </label>
              <label>
                Name
                <input
                  required
                  maxLength={120}
                  value={form.name}
                  onChange={(event) => updateForm('name', event.target.value)}
                  placeholder="Branch router"
                />
              </label>
              <label>
                Type
                <select
                  value={form.device_type}
                  onChange={(event) => updateForm('device_type', event.target.value as DeviceCreate['device_type'])}
                >
                  <option value="router">Router</option>
                  <option value="switch">Switch</option>
                  <option value="server">Server</option>
                </select>
              </label>
              <label>
                IPv4 address
                <input
                  required
                  inputMode="decimal"
                  value={form.ip_address}
                  onChange={(event) => updateForm('ip_address', event.target.value)}
                  placeholder="192.168.10.1"
                />
              </label>
              <label>
                Location <span className="optional">OPTIONAL</span>
                <input
                  maxLength={120}
                  value={form.location ?? ''}
                  onChange={(event) => updateForm('location', event.target.value)}
                  placeholder="North office"
                />
              </label>
              <button className="primary-button" type="submit" disabled={saving}>
                {saving ? 'Registering…' : 'Register device'}
              </button>
            </form>
          </aside>
        </div>

        <section className="panel alerts-panel" aria-labelledby="alerts-heading">
          <div className="panel-heading">
            <h2 id="alerts-heading">Recent alerts</h2>
            <span>{alerts.length} total</span>
          </div>
          {loading ? (
            <div className="empty-state">Loading alerts…</div>
          ) : alerts.length === 0 ? (
            <div className="empty-state">No alerts recorded</div>
          ) : (
            <div className="alert-list">
              {[...alerts].reverse().map((alert) => (
                <article key={`${alert.device_id}-${alert.timestamp}`}>
                  <span className="alert-mark" aria-hidden="true">!</span>
                  <div>
                    <strong>{alert.device_id}</strong>
                    <p>{alert.message}</p>
                  </div>
                  <time dateTime={alert.timestamp}>{new Date(alert.timestamp).toLocaleString()}</time>
                </article>
              ))}
            </div>
          )}
        </section>
      </main>
    </div>
  )
}

export default App
