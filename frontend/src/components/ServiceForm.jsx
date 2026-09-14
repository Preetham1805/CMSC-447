import { useState } from 'react'
import { api } from '../api.js'

const initial = {
  service_type: 'Food Support',
  units: 1,
  served_at: new Date().toISOString().slice(0, 16),
  student_reference: '',
  source: 'manual'
}

export default function ServiceForm({ onCreated }) {
  const [form, setForm] = useState(initial)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  function update(key, value) {
    setForm((prev) => ({ ...prev, [key]: value }))
  }

  async function submit(e) {
    e.preventDefault()
    setError('')
    setMessage('')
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
      setForm((prev) => ({ ...initial, service_type: prev.service_type, served_at: new Date().toISOString().slice(0, 16) }))
      onCreated()
    } catch (err) {
      setError(err.message)
    }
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
            <option>Food Support</option>
            <option>Housing Support</option>
            <option>Emergency Aid</option>
            <option>Transportation</option>
            <option>Hygiene / Supplies</option>
            <option>Other</option>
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
          <input value={form.student_reference} onChange={(e) => update('student_reference', e.target.value)} placeholder="Not stored in raw form" />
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
          <button type="submit">Save interaction</button>
        </div>
      </form>
      <p className="privacy-note">Privacy: the backend hashes any student reference before storage; raw identifiers are not retained.</p>
      {message && <div className="success">{message}</div>}
      {error && <div className="error">{error}</div>}
    </section>
  )
}
