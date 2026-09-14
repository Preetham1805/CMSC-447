import { useEffect, useState } from 'react'
import { api } from '../api.js'

export default function Stories({ user }) {
  const [stories, setStories] = useState([])
  const [form, setForm] = useState({ title: '', theme: 'Food Security', narrative: '' })
  const [error, setError] = useState('')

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
    try {
      await api('/stories', { method: 'POST', body: JSON.stringify(form) })
      setForm({ title: '', theme: 'Food Security', narrative: '' })
      await load()
    } catch (err) {
      setError(err.message)
    }
  }

  async function approve(id) {
    try {
      await api(`/stories/${id}/approve`, { method: 'PATCH' })
      await load()
    } catch (err) {
      setError(err.message)
    }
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
              <span className={story.approved ? 'status approved' : 'status pending'}>{story.approved ? 'Approved' : 'Pending'}</span>
            </div>
            <h3>{story.title}</h3>
            <p>{story.narrative}</p>
            {user.role === 'admin' && !story.approved && (
              <button className="secondary" onClick={() => approve(story.id)}>Approve story</button>
            )}
          </article>
        ))}
      </div>

      {['admin', 'staff'].includes(user.role) && (
        <form className="stack story-form" onSubmit={submit}>
          <h3>Add anonymized story</h3>
          <label>
            Title
            <input value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required />
          </label>
          <label>
            Theme
            <input value={form.theme} onChange={(e) => setForm({ ...form, theme: e.target.value })} required />
          </label>
          <label>
            Narrative
            <textarea rows="4" value={form.narrative} onChange={(e) => setForm({ ...form, narrative: e.target.value })} required />
          </label>
          <button type="submit">Submit story</button>
          <p className="privacy-note">Do not include names, IDs, email addresses, or other directly identifying details.</p>
        </form>
      )}
      {error && <div className="error">{error}</div>}
    </section>
  )
}
