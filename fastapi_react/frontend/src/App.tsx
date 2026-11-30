import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { checkHealth, createItem, deleteItem, listItems } from './api/client'
import type { Item } from './api/client'
import './App.css'
import './inventory.css'

function App() {
  const [items, setItems] = useState<Item[]>([])
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [health, setHealth] = useState<'checking' | 'online' | 'offline'>('checking')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [refreshToken, setRefreshToken] = useState(0)

  useEffect(() => {
    const controller = new AbortController()
    Promise.all([checkHealth(controller.signal), listItems(controller.signal)])
      .then(([healthResult, itemResult]) => {
        setHealth(healthResult.status === 'ok' ? 'online' : 'offline')
        setItems(itemResult)
      })
      .catch((caught: unknown) => {
        if (controller.signal.aborted) return
        setHealth('offline')
        setError(caught instanceof Error ? caught.message : 'Unable to reach the API')
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false)
      })

    return () => controller.abort()
  }, [refreshToken])

  function refresh() {
    setLoading(true)
    setError(null)
    setRefreshToken((token) => token + 1)
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setSaving(true)
    setError(null)
    try {
      const created = await createItem({
        name: name.trim(),
        description: description.trim() || undefined,
      })
      setItems((current) => [...current, created])
      setName('')
      setDescription('')
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Could not create item')
    } finally {
      setSaving(false)
    }
  }

  async function handleDelete(itemId: number) {
    setError(null)
    try {
      await deleteItem(itemId)
      setItems((current) => current.filter((item) => item.id !== itemId))
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Could not delete item')
    }
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="title-block">
          <p className="eyebrow">FASTAPI + REACT</p>
          <h1>Inventory</h1>
        </div>
        <div className="header-actions">
          <div className={`health health-${health}`} role="status">
            <span className="health-dot" />
            {health === 'checking' ? 'Checking API' : health === 'online' ? 'API online' : 'API offline'}
          </div>
          <button className="health-button" type="button" onClick={refresh} disabled={loading}>
            {loading ? 'Refreshing…' : 'Refresh'}
          </button>
        </div>
      </header>

      <main className="workspace">
        <aside className="create-panel">
          <h2>Add item</h2>
          <form onSubmit={handleSubmit}>
            <label>
              Name
              <input value={name} onChange={(event) => setName(event.target.value)} required maxLength={100} />
            </label>
            <label>
              Description
              <textarea value={description} onChange={(event) => setDescription(event.target.value)} maxLength={500} />
            </label>
            <button className="primary-button" type="submit" disabled={saving || !name.trim()}>
              {saving ? 'Adding…' : 'Add item'}
            </button>
          </form>
        </aside>

        <section className="items-panel" aria-labelledby="items-heading">
          <div className="section-heading">
            <h2 id="items-heading">Items</h2>
            <span>{items.length} total</span>
          </div>
          {error && <div className="error-state" role="alert">{error}</div>}
          {loading ? (
            <p className="empty-state" role="status">Loading items…</p>
          ) : items.length === 0 ? (
            <p className="empty-state">No items yet. Add the first one.</p>
          ) : (
            <div className="item-list">
              {items.map((item) => (
                <article className="item-row" key={item.id}>
                  <div>
                    <h3>{item.name}</h3>
                    <p>{item.description || 'No description'}</p>
                  </div>
                  <button className="delete-button" type="button" onClick={() => void handleDelete(item.id)}>
                    Delete
                  </button>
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
