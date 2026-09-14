import { useState } from 'react'
import { login } from '../api.js'

export default function Login({ onLogin }) {
  const [email, setEmail] = useState('staff@umbc.edu')
  const [password, setPassword] = useState('Staff123!')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(e) {
    e.preventDefault()
    setBusy(true)
    setError('')
    try {
      const user = await login(email, password)
      onLogin(user)
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="login-shell">
      <section className="login-card">
        <div className="brand-mark">RE</div>
        <p className="eyebrow">Retriever Essentials</p>
        <h1>Basic Needs Impact Dashboard</h1>
        <p className="muted">Sprint 1 secure prototype</p>

        <form onSubmit={submit} className="stack">
          <label>
            UMBC email
            <input value={email} onChange={(e) => setEmail(e.target.value)} type="email" required />
          </label>
          <label>
            Password
            <input value={password} onChange={(e) => setPassword(e.target.value)} type="password" required />
          </label>
          {error && <div className="error">{error}</div>}
          <button disabled={busy}>{busy ? 'Signing in…' : 'Sign in'}</button>
        </form>

        <div className="demo-box">
          <strong>Demo accounts</strong>
          <span>Admin: admin@umbc.edu / Admin123!</span>
          <span>Staff: staff@umbc.edu / Staff123!</span>
          <span>Viewer: viewer@umbc.edu / Viewer123!</span>
        </div>
      </section>
    </main>
  )
}
