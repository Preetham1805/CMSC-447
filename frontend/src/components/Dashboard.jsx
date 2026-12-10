import { useEffect, useState } from 'react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from '../api.js'
import ServiceForm from './ServiceForm.jsx'
import Stories from './Stories.jsx'
import Records from './Records.jsx'
import Users from './Users.jsx'

const emptyFilters = { start_date: '', end_date: '', service_type: '' }

function queryString(filters) {
  const params = new URLSearchParams()
  Object.entries(filters).forEach(([key, value]) => { if (value) params.set(key, value) })
  const result = params.toString()
  return result ? `?${result}` : ''
}

export default function Dashboard({ user, onLogout }) {
  const [filters, setFilters] = useState(emptyFilters)
  const [options, setOptions] = useState({ categories: [], entry_categories: [], first_date: null, last_date: null })
  const [summary, setSummary] = useState(null)
  const [usage, setUsage] = useState([])
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)
  const [revision, setRevision] = useState(0)

  useEffect(() => {
    let active = true
    api('/metrics/filters').then(data => { if (active) setOptions(data) })
      .catch(err => { if (active) setError(err.message) })
    return () => { active = false }
  }, [revision])

  useEffect(() => {
    let active = true
    setLoading(true)
    setError('')
    const query = queryString(filters)
    Promise.all([api(`/metrics/summary${query}`), api(`/metrics/service-usage${query}`)])
      .then(([nextSummary, nextUsage]) => {
        if (active) { setSummary(nextSummary); setUsage(nextUsage) }
      })
      .catch(err => { if (active) { setSummary(null); setUsage([]); setError(err.message) } })
      .finally(() => { if (active) setLoading(false) })
    return () => { active = false }
  }, [filters, revision])

  const filtersActive = Object.values(filters).some(Boolean)
  const usageByDay = Object.values(usage.reduce((acc, point) => {
    if (!acc[point.date]) acc[point.date] = { date: point.date, units: 0 }
    acc[point.date].units += point.total_units
    return acc
  }, {})).sort((a, b) => a.date.localeCompare(b.date))

  return (
    <div className="app-shell">
      <a className="skip-link" href="#overview">Skip to dashboard</a>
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
      <nav className="dashboard-nav" aria-label="Dashboard sections">
        <a href="#overview">Overview</a>
        <a href="#filters">Filters</a>
        <a href="#usage">Service usage</a>
        <a href="#records">Recent records</a>
        <a href="#all-records">Manage / view records</a>
        {['admin', 'staff'].includes(user.role) && <a href="#add-service">Add service</a>}
        <a href="#stories">Student stories</a>
        {user.role === 'admin' && <a href="#users">User management</a>}
      </nav>

      <main className="content" id="overview">
        <section className="hero-note">
          <div>
            <p className="eyebrow">Sprint 3 · Final academic prototype</p>
            <h2>One secure view of basic-needs impact</h2>
            <p>Explore aggregated service usage, filter the results, and record interactions with role-based access.</p>
          </div>
          <span className="role-badge">Role: {user.role}</span>
        </section>

        <p className="sample-notice" role="note">Academic prototype — bundled records and stories are synthetic examples, not verified student outcomes. Totals are for system evaluation.</p>
        <section className="panel" id="filters" aria-label="Dashboard filters">
          <div className="panel-heading"><div><p className="eyebrow">Explore the data</p><h2>Dashboard filters</h2></div></div>
          <div className="filter-grid">
            <label>From date
              <input type="date" value={filters.start_date} max={filters.end_date || undefined}
                onChange={e => setFilters(prev => ({ ...prev, start_date: e.target.value }))} />
            </label>
            <label>To date
              <input type="date" value={filters.end_date} min={filters.start_date || undefined}
                onChange={e => setFilters(prev => ({ ...prev, end_date: e.target.value }))} />
            </label>
            <label>Service category
              <select value={filters.service_type} onChange={e => setFilters(prev => ({ ...prev, service_type: e.target.value }))}>
                <option value="">All categories</option>
                {options.categories.map(category => <option key={category} value={category}>{category}</option>)}
              </select>
            </label>
            <button type="button" className="secondary" disabled={!filtersActive}
              onClick={() => setFilters({ ...emptyFilters })}>Reset filters</button>
          </div>
          <p className="privacy-note">Results update as filters change. Dates are inclusive and evaluated in UTC.</p>
        </section>

        {error && <div className="error" role="alert">{error}</div>}
        {loading ? <div className="panel" role="status">Loading dashboard…</div> : summary && (
          <>
            <section className="metric-grid" aria-label="Summary metrics">
              <article className="metric-card"><span>Total units delivered</span><strong>{summary.total_units}</strong></article>
              <article className="metric-card"><span>Service interactions</span><strong>{summary.total_interactions}</strong></article>
              <article className="metric-card"><span>Unique students*</span><strong>{summary.unique_students}</strong></article>
            </section>
            <p className="footnote">*Calculated from hashed references when provided, not from raw student identifiers.</p>

            {summary.total_interactions === 0 ? (
              <section className="panel empty-state" id="usage" role="status">
                <h2>No service interactions match these filters</h2>
                <p>Try another date range or category{filtersActive ? ', or reset the filters.' : '.'}</p>
                {filtersActive && <button onClick={() => setFilters({ ...emptyFilters })}>Show all records</button>}
                <p id="records">No recent service records to display.</p>
              </section>
            ) : (
              <>
                <section className="panel" id="usage">
                  <div className="panel-heading"><div><p className="eyebrow">Quantitative impact</p><h2>Units by service category</h2></div></div>
                  <div className="chart-wrap" aria-label="Bar chart of delivered units by service category" role="img">
                    <ResponsiveContainer width="100%" height={300}>
                      <BarChart data={summary.categories} margin={{ top: 10, right: 10, left: 0, bottom: 40 }}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="service_type" angle={-18} textAnchor="end" interval={0} height={80} />
                        <YAxis allowDecimals={false} />
                        <Tooltip />
                        <Bar dataKey="total_units" name="Units" fill="#8a6814" radius={[6, 6, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                  <h3>Service usage by day</h3>
                  <div className="chart-wrap" aria-label="Daily service usage" role="img">
                    <ResponsiveContainer width="100%" height={230}>
                      <BarChart data={usageByDay} margin={{ top: 10, right: 15, left: 0, bottom: 10 }}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="date" />
                        <YAxis allowDecimals={false} />
                        <Tooltip />
                        <Bar dataKey="units" name="Units" fill="#373737" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                  <details><summary>Accessible chart data</summary><div className="table-wrap"><table><caption>Units by service category</caption><thead><tr><th>Category</th><th>Units</th><th>Interactions</th></tr></thead><tbody>{summary.categories.map(r => <tr key={r.service_type}><td>{r.service_type}</td><td>{r.total_units}</td><td>{r.interactions}</td></tr>)}</tbody></table><table><caption>Units by day</caption><thead><tr><th>Date</th><th>Units</th></tr></thead><tbody>{usageByDay.map(r => <tr key={r.date}><td>{r.date}</td><td>{r.units}</td></tr>)}</tbody></table></div></details>
                  <p className="privacy-note">Daily totals are aggregated by service type; no student references are shown.</p>
                </section>

                <section className="panel" id="records">
                  <div className="panel-heading"><div><p className="eyebrow">Latest activity</p><h2>Recent service interactions</h2></div></div>
                  <div className="table-wrap">
                    <table><thead><tr><th>Service</th><th>Units</th><th>Date</th><th>Source</th></tr></thead>
                      <tbody>{summary.recent_records.map(r => (
                        <tr key={r.id}><td>{r.service_type}</td><td>{r.units}</td>
                          <td>{new Date(r.served_at).toLocaleString()}</td><td>{r.source}</td></tr>
                      ))}</tbody>
                    </table>
                  </div>
                </section>
              </>
            )}
          </>
        )}
        {['admin', 'staff'].includes(user.role) && (
          <section id="add-service"><ServiceForm categories={options.entry_categories} onCreated={() => setRevision(v => v + 1)} /></section>
        )}
        <section id="all-records"><Records user={user} revision={revision} categories={options.entry_categories} onChanged={() => setRevision(v => v + 1)} /></section>
        <section id="stories"><Stories user={user} /></section>
        {user.role === 'admin' && <section id="users"><Users currentUser={user} /></section>}
      </main>
    </div>
  )
}
