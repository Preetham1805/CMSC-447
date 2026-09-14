import { useEffect, useState } from 'react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from '../api.js'
import ServiceForm from './ServiceForm.jsx'
import Stories from './Stories.jsx'

export default function Dashboard({ user, onLogout }) {
  const [summary, setSummary] = useState(null)
  const [error, setError] = useState('')

  async function loadSummary() {
    setError('')
    try {
      setSummary(await api('/metrics/summary'))
    } catch (err) {
      setError(err.message)
    }
  }

  useEffect(() => { loadSummary() }, [])

  return (
    <div className="app-shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">Retriever Essentials</p>
          <h1>Basic Needs Impact Dashboard</h1>
        </div>
        <div className="user-block">
          <div>
            <strong>{user.full_name}</strong>
            <span>{user.email} · {user.role}</span>
          </div>
          <button className="secondary" onClick={onLogout}>Sign out</button>
        </div>
      </header>

      <main className="content">
        {error && <div className="error">{error}</div>}

        <section className="hero-note">
          <div>
            <p className="eyebrow">Sprint 1 vertical slice</p>
            <h2>One secure view of basic-needs impact</h2>
            <p>Authenticated users can see aggregated service metrics. Staff can record interactions; administrators control story approval.</p>
          </div>
          <span className="role-badge">Role: {user.role}</span>
        </section>

        {summary ? (
          <>
            <section className="metric-grid">
              <article className="metric-card">
                <span>Total units delivered</span>
                <strong>{summary.total_units}</strong>
              </article>
              <article className="metric-card">
                <span>Service interactions</span>
                <strong>{summary.total_interactions}</strong>
              </article>
              <article className="metric-card">
                <span>Unique students*</span>
                <strong>{summary.unique_students}</strong>
              </article>
            </section>
            <p className="footnote">*Calculated from privacy-preserving hashed references when a reference is provided.</p>

            <section className="panel">
              <div className="panel-heading">
                <div>
                  <p className="eyebrow">Quantitative impact</p>
                  <h2>Units by service type</h2>
                </div>
              </div>
              <div className="chart-wrap" aria-label="Bar chart of units by service type">
                <ResponsiveContainer width="100%" height={320}>
                  <BarChart data={summary.categories} margin={{ top: 10, right: 10, left: 0, bottom: 40 }}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="service_type" angle={-18} textAnchor="end" interval={0} height={70} />
                    <YAxis allowDecimals={false} />
                    <Tooltip />
                    <Bar dataKey="total_units" name="Units" fill="currentColor" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </section>

            <section className="panel">
              <div className="panel-heading">
                <div>
                  <p className="eyebrow">Latest activity</p>
                  <h2>Recent service interactions</h2>
                </div>
              </div>
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr><th>Service</th><th>Units</th><th>Date</th><th>Source</th></tr>
                  </thead>
                  <tbody>
                    {summary.recent_records.map((r) => (
                      <tr key={r.id}>
                        <td>{r.service_type}</td>
                        <td>{r.units}</td>
                        <td>{new Date(r.served_at).toLocaleString()}</td>
                        <td>{r.source}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          </>
        ) : (
          <div className="panel">Loading dashboard…</div>
        )}

        {['admin', 'staff'].includes(user.role) && <ServiceForm onCreated={loadSummary} />}
        <Stories user={user} />
      </main>
    </div>
  )
}
