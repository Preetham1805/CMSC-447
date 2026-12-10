import { useState } from 'react'
import { api } from '../api.js'

const FALLBACK_CATEGORIES = ['Food Support', 'Housing Support', 'Emergency Aid', 'Transportation', 'Hygiene / Supplies', 'Other']

const localDateTime = () => {
  const now = new Date()
  return new Date(now.getTime() - now.getTimezoneOffset() * 60000).toISOString().slice(0, 16)
}

const initial = {
  service_type: 'Food Support',
  units: 1,
  served_at: localDateTime(),
  student_reference: '',
  source: 'manual'
}

export default function ServiceForm({ onCreated, categories = [] }) {
  const [form, setForm] = useState(initial)
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  function update(key, value) {
    setForm((prev) => ({ ...prev, [key]: value }))
  }

  async function submit(e) {
    e.preventDefault()
    setError('')
    setMessage('')
    setBusy(true)
    try {
      await api('/services', {
        method: 'POST',
        body: JSON.stringify({
          ...form,
          units: Number(form.units),
          served_at: new Date(form.served_at).toISOString(),
          student_reference: form.student_reference || null
        })
      })
      setMessage('Service interaction saved.')
      setForm((prev) => ({ ...initial, service_type: prev.service_type, served_at: localDateTime() }))
      onCreated()
    } catch (err) {
      setError(err.message)
    } finally { setBusy(false) }
  }

  return (
    <section className="panel">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">Staff workflow</p>
          <h2>Add service interaction</h2>
        </div>
      </div>
      <form onSubmit={submit} className="form-grid">
        <label>
          Service type
          <select value={form.service_type} onChange={(e) => update('service_type', e.target.value)}>
            {(categories.length ? categories : FALLBACK_CATEGORIES).map(category => (
              <option key={category} value={category}>{category}</option>
            ))}
          </select>
        </label>
        <label>
          Units
          <input type="number" min="1" max="10000" value={form.units} onChange={(e) => update('units', e.target.value)} required />
        </label>
        <label>
          Date / time served
          <input type="datetime-local" value={form.served_at} onChange={(e) => update('served_at', e.target.value)} required />
        </label>
        <label>
          Student reference (optional)
          <input value={form.student_reference} onChange={(e) => update('student_reference', e.target.value)} maxLength={200} placeholder="Not stored in raw form" />
        </label>
        <label>
          Source
          <select value={form.source} onChange={(e) => update('source', e.target.value)}>
            <option value="manual">Manual entry</option>
            <option value="spreadsheet-import">Spreadsheet import</option>
            <option value="partner-office">Partner office</option>
          </select>
        </label>
        <div className="form-actions">
          <button type="submit" disabled={busy}>Save interaction</button>
        </div>
      </form>
      <p className="privacy-note">Privacy: the backend hashes any student reference before storage; raw identifiers are not retained.</p>
      {message && <div className="success" role="status">{message}</div>}
      {error && <div className="error" role="alert">{error}</div>}
    </section>
  )
}
