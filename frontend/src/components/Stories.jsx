import { useEffect, useState } from 'react'
import { api } from '../api.js'

export default function Stories({ user }) {
  const [stories, setStories] = useState([])
  const [form, setForm] = useState({ title: '', theme: 'Food Security', narrative: '' })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState('')

  async function load() {
    try {
      setStories(await api('/stories'))
    } catch (err) {
      setError(err.message)
    }
  }

  useEffect(() => { load() }, [])

  async function submit(e) {
    e.preventDefault()
    setError('')
    setBusy(true)
    setMessage('')
    try {
      await api('/stories', { method: 'POST', body: JSON.stringify(form) })
      setForm({ title: '', theme: 'Food Security', narrative: '' })
      await load()
      setMessage('Story submitted for review.')
    } catch (err) {
      setError(err.message)
    } finally { setBusy(false) }
  }

  async function review(id, action) {
    setError('')
    setBusy(true)
    try {
      await api(`/stories/${id}/${action}`, { method: 'PATCH' })
      await load()
      setMessage('Review saved.')
    } catch (err) {
      setError(err.message)
    } finally { setBusy(false) }
  }

  return (
    <section className="panel">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">Qualitative impact</p>
          <h2>Student stories</h2>
        </div>
      </div>

      <div className="stories-list">
        {stories.length === 0 && <p className="muted">No stories yet.</p>}
        {stories.map((story) => (
          <article key={story.id} className="story-card">
            <div className="story-meta">
              <span className="pill">{story.theme}</span>
              <span className={story.approved ? 'status approved' : 'status pending'}>{story.approved ? 'Approved' : story.rejected ? 'Rejected' : 'Pending'}</span>
            </div>
            <h3>{story.title}</h3>
            {story.synthetic && <span className="sample-label">Fictional sample story</span>}
            <p>{story.narrative}</p>
            {user.role === 'admin' && !story.approved && !story.rejected && (
              <div className="actions"><button disabled={busy} className="secondary" onClick={() => review(story.id, 'approve')}>Approve story</button><button disabled={busy} className="secondary" onClick={() => review(story.id, 'reject')}>Reject story</button></div>
            )}
          </article>
        ))}
      </div>

      {['admin', 'staff'].includes(user.role) && (
        <form className="stack story-form" onSubmit={submit}>
          <h3>Add anonymized story</h3>
          <label>
            Title
            <input minLength={3} maxLength={140} value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required />
          </label>
          <label>
            Theme
            <input minLength={2} maxLength={80} value={form.theme} onChange={(e) => setForm({ ...form, theme: e.target.value })} required />
          </label>
          <label>
            Narrative
            <textarea rows="4" minLength={10} maxLength={4000} value={form.narrative} onChange={(e) => setForm({ ...form, narrative: e.target.value })} required />
          </label>
          <button type="submit" disabled={busy}>Submit story</button>
          <p className="privacy-note">Do not include names, IDs, email addresses, or other directly identifying details.</p>
        </form>
      )}
      {message && <div className="success" role="status">{message}</div>}
      {error && <div className="error" role="alert">{error}</div>}
    </section>
  )
}
