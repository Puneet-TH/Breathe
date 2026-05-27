import { useEffect, useMemo, useState } from 'react'
import { NavLink, Route, Routes, useParams } from 'react-router-dom'

import { apiRequest } from './api.js'

const navItems = [
  { to: '/', label: 'Dashboard' },
  { to: '/upload', label: 'Upload' },
  { to: '/jobs', label: 'Jobs' },
  { to: '/jobs/1', label: 'Job Detail' },
  { to: '/review', label: 'Review Queue' },
  { to: '/approved', label: 'Approved Records' },
]

function App() {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">BE</div>
          <div>
            <p className="brand-name">Breathe ESG</p>
            <p className="brand-sub">Analyst Console</p>
          </div>
        </div>
        <nav className="nav">
          {navItems.map((item) => (
            <NavLink key={item.to} to={item.to} className="nav-link">
              {item.label}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-footer">
          <p>Client: Indigo Manufacturing</p>
          <span className="pill">FY 2024</span>
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div>
            <h1>ESG Emissions Review</h1>
            <p>Track ingestion, validate anomalies, and approve records before audit.</p>
          </div>
          <div className="topbar-actions">
            <button className="btn ghost">Export summary</button>
            <button className="btn primary">New upload</button>
          </div>
        </header>

        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/upload" element={<UploadPage />} />
          <Route path="/jobs" element={<JobsPage />} />
          <Route path="/jobs/:jobId" element={<JobDetailPage />} />
          <Route path="/review" element={<ReviewQueue />} />
          <Route path="/approved" element={<ApprovedRecords />} />
        </Routes>
      </main>
    </div>
  )
}

function Dashboard() {
  const [summary, setSummary] = useState(null)
  const [jobs, setJobs] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    let isMounted = true
    const loadData = async () => {
      try {
        const [summaryData, jobsData] = await Promise.all([
          apiRequest('/api/emissions/summary/'),
          apiRequest('/api/ingest/jobs/'),
        ])
        if (!isMounted) {
          return
        }
        setSummary(summaryData)
        setJobs(jobsData)
      } catch (err) {
        if (isMounted) {
          setError('Unable to load dashboard data. Check the API URL and CORS settings.')
        }
      }
    }
    loadData()
    return () => {
      isMounted = false
    }
  }, [])

  const summaryCards = useMemo(() => {
    if (!summary) {
      return [
        { label: 'Scope 1', value: '—', unit: 'kg CO2e', trend: '—' },
        { label: 'Scope 2', value: '—', unit: 'kg CO2e', trend: '—' },
        { label: 'Scope 3', value: '—', unit: 'kg CO2e', trend: '—' },
      ]
    }
    return [
      { label: 'Scope 1', value: formatNumber(summary.scope_1_total), unit: 'kg CO2e', trend: '—' },
      { label: 'Scope 2', value: formatNumber(summary.scope_2_total), unit: 'kg CO2e', trend: '—' },
      { label: 'Scope 3', value: formatNumber(summary.scope_3_total), unit: 'kg CO2e', trend: '—' },
    ]
  }, [summary])

  const recentJobs = jobs.slice(0, 5).map((job) => ({
    id: job.id,
    source: job.source_type,
    status: job.status,
    rows: job.row_count,
    errors: job.error_count,
    uploaded: new Date(job.uploaded_at).toISOString().slice(0, 10),
  }))

  return (
    <section className="page">
      {error && <div className="alert">{error}</div>}
      <div className="card-grid">
        {summaryCards.map((card) => (
          <div key={card.label} className="card">
            <div className="card-header">
              <span>{card.label}</span>
              <span className="trend">{card.trend}</span>
            </div>
            <div className="card-value">
              <strong>{card.value}</strong>
              <span>{card.unit}</span>
            </div>
          </div>
        ))}
      </div>

      <div className="panel">
        <div className="panel-header">
          <h2>Recent ingestion jobs</h2>
          <span className="pill">{recentJobs.length} active</span>
        </div>
        <table>
          <thead>
            <tr>
              <th>Job ID</th>
              <th>Source</th>
              <th>Status</th>
              <th>Rows</th>
              <th>Errors</th>
              <th>Uploaded</th>
            </tr>
          </thead>
          <tbody>
            {recentJobs.map((job) => (
              <tr key={job.id}>
                <td>#{job.id}</td>
                <td>{job.source}</td>
                <td><StatusBadge status={job.status} /></td>
                <td>{job.rows}</td>
                <td>{job.errors}</td>
                <td>{job.uploaded}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}

function UploadPage() {
  const [clients, setClients] = useState([])
  const [clientId, setClientId] = useState('')
  const [sourceType, setSourceType] = useState('sap')
  const [file, setFile] = useState(null)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    let isMounted = true
    const loadClients = async () => {
      try {
        const data = await apiRequest('/api/clients/')
        if (isMounted) {
          setClients(data)
          if (data[0]) {
            setClientId(String(data[0].id))
          }
        }
      } catch (err) {
        if (isMounted) {
          setError('Unable to load clients. Create a client first in the API.')
        }
      }
    }
    loadClients()
    return () => {
      isMounted = false
    }
  }, [])

  const handleUpload = async () => {
    setError('')
    setMessage('')
    if (!clientId || !file) {
      setError('Select a client and choose a CSV file before uploading.')
      return
    }
    const formData = new FormData()
    formData.append('client_id', clientId)
    formData.append('source_type', sourceType)
    formData.append('file', file)
    try {
      const job = await apiRequest('/api/ingest/upload/', {
        method: 'POST',
        body: formData,
      })
      setMessage(`Upload successful. Job #${job.id} created.`)
    } catch (err) {
      setError('Upload failed. Check the CSV format and try again.')
    }
  }

  return (
    <section className="page">
      <div className="panel split">
        <div>
          <h2>Upload data</h2>
          <p>Choose the client, source type, and CSV file to ingest.</p>
          {error && <div className="alert">{error}</div>}
          {message && <div className="alert">{message}</div>}
          <div className="form-grid">
            <label>
              Client
              <select value={clientId} onChange={(event) => setClientId(event.target.value)}>
                {clients.length === 0 && <option value="">No clients yet</option>}
                {clients.map((client) => (
                  <option key={client.id} value={client.id}>
                    {client.name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Source type
              <select value={sourceType} onChange={(event) => setSourceType(event.target.value)}>
                <option value="sap">SAP Fuel & Procurement</option>
                <option value="utility">Utility Electricity</option>
                <option value="travel">Corporate Travel</option>
              </select>
            </label>
            <label>
              CSV file
              <input
                type="file"
                accept=".csv"
                onChange={(event) => setFile(event.target.files?.[0] || null)}
              />
            </label>
          </div>
          <button className="btn primary" onClick={handleUpload}>Upload & Parse</button>
        </div>
        <div className="upload-hint">
          <h3>What happens next?</h3>
          <ul>
            <li>Rows are normalized into standard units.</li>
            <li>Suspicious values are auto-flagged.</li>
            <li>You review and approve records before audit.</li>
          </ul>
          <div className="hint-chip">CSV only, 20k rows max</div>
        </div>
      </div>
    </section>
  )
}

function JobsPage() {
  const [jobs, setJobs] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    let isMounted = true
    apiRequest('/api/ingest/jobs/')
      .then((data) => {
        if (isMounted) {
          setJobs(data)
        }
      })
      .catch(() => {
        if (isMounted) {
          setError('Unable to load ingestion jobs.')
        }
      })
    return () => {
      isMounted = false
    }
  }, [])

  const rows = jobs.map((job) => ({
    id: job.id,
    source: job.source_type,
    status: job.status,
    rows: job.row_count,
    errors: job.error_count,
    uploaded: new Date(job.uploaded_at).toISOString().slice(0, 10),
  }))

  return (
    <section className="page">
      <div className="panel">
        <div className="panel-header">
          <h2>All ingestion jobs</h2>
          <div className="filters">
            <button className="btn ghost">All clients</button>
            <button className="btn ghost">All sources</button>
            <button className="btn ghost">Last 30 days</button>
          </div>
        </div>
        {error && <div className="alert">{error}</div>}
        <table>
          <thead>
            <tr>
              <th>Job ID</th>
              <th>Source</th>
              <th>Status</th>
              <th>Rows</th>
              <th>Errors</th>
              <th>Uploaded</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((job) => (
              <tr key={job.id}>
                <td>#{job.id}</td>
                <td>{job.source}</td>
                <td><StatusBadge status={job.status} /></td>
                <td>{job.rows}</td>
                <td>{job.errors}</td>
                <td>{job.uploaded}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}

function JobDetailPage() {
  const { jobId } = useParams()
  const [job, setJob] = useState(null)
  const [rawRows, setRawRows] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    let isMounted = true
    apiRequest(`/api/ingest/jobs/${jobId}/`)
      .then((data) => {
        if (isMounted) {
          setJob(data)
          setRawRows(data.raw_rows || [])
        }
      })
      .catch(() => {
        if (isMounted) {
          setError('Unable to load job details.')
        }
      })
    return () => {
      isMounted = false
    }
  }, [jobId])

  const jobRows = rawRows.map((row) => ({
    row: row.row_number,
    status: row.parse_status,
    message: row.error_message || '—',
    raw: JSON.stringify(row.raw_json),
  }))

  return (
    <section className="page">
      <div className="panel">
        <div className="panel-header">
          <h2>Job {job?.id || jobId}</h2>
          <StatusBadge status={job?.status || 'pending'} />
        </div>
        {error && <div className="alert">{error}</div>}
        <div className="alert">
          <strong>{jobRows.length} rows need attention.</strong>
          <p>Fix the missing quantities or units to keep the audit trail clean.</p>
        </div>
        <table>
          <thead>
            <tr>
              <th>Row</th>
              <th>Status</th>
              <th>Error</th>
              <th>Raw snippet</th>
            </tr>
          </thead>
          <tbody>
            {jobRows.map((row) => (
              <tr key={row.row} className="row-error">
                <td>{row.row}</td>
                <td><StatusBadge status={row.status === 'error' ? 'failed' : 'done'} label="Error" /></td>
                <td>{row.message}</td>
                <td className="mono">{row.raw}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}

function ReviewQueue() {
  const [records, setRecords] = useState([])
  const [error, setError] = useState('')

  const loadRecords = async () => {
    try {
      const data = await apiRequest('/api/emissions/?review_status=pending')
      setRecords(data)
    } catch (err) {
      setError('Unable to load review queue.')
    }
  }

  useEffect(() => {
    loadRecords()
  }, [])

  const handleReview = async (recordId, status) => {
    try {
      await apiRequest(`/api/emissions/${recordId}/review/`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ review_status: status, reviewed_by: 'Analyst' }),
      })
      loadRecords()
    } catch (err) {
      setError('Unable to update review status.')
    }
  }

  const reviewRows = records.map((record) => ({
    id: record.id,
    category: record.category,
    activity: `${formatNumber(record.activity_value)} ${record.activity_unit}`,
    co2e: `${formatNumber(record.co2e_kg)} kg`,
    source: record.source_label || '—',
    suspicious: record.is_suspicious,
    reason: record.suspicion_reason || '',
  }))

  return (
    <section className="page">
      <div className="panel">
        <div className="panel-header">
          <h2>Review queue</h2>
          <span className="pill warning">{reviewRows.filter((row) => row.suspicious).length} suspicious</span>
        </div>
        {error && <div className="alert">{error}</div>}
        <table>
          <thead>
            <tr>
              <th>Record</th>
              <th>Category</th>
              <th>Activity</th>
              <th>CO2e</th>
              <th>Source</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {reviewRows.map((row) => (
              <tr key={row.id} className={row.suspicious ? 'row-suspicious' : ''}>
                <td>#{row.id}</td>
                <td>{row.category}</td>
                <td>{row.activity}</td>
                <td>{row.co2e}</td>
                <td>{row.source}</td>
                <td>
                  <div className="action-group">
                    <button className="btn success" onClick={() => handleReview(row.id, 'approved')}>
                      Approve
                    </button>
                    <button className="btn danger" onClick={() => handleReview(row.id, 'rejected')}>
                      Reject
                    </button>
                  </div>
                  {row.suspicious && <p className="reason">{row.reason}</p>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}

function ApprovedRecords() {
  const [records, setRecords] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    apiRequest('/api/emissions/?review_status=approved')
      .then((data) => setRecords(data))
      .catch(() => setError('Unable to load approved records.'))
  }, [])

  const approvedRows = records.map((record) => ({
    id: record.id,
    category: record.category,
    activity: `${formatNumber(record.activity_value)} ${record.activity_unit}`,
    co2e: `${formatNumber(record.co2e_kg)} kg`,
    locked: record.is_locked,
  }))

  return (
    <section className="page">
      <div className="panel">
        <div className="panel-header">
          <h2>Approved & locked records</h2>
          <span className="pill">Read-only</span>
        </div>
        {error && <div className="alert">{error}</div>}
        <table>
          <thead>
            <tr>
              <th>Record</th>
              <th>Category</th>
              <th>Activity</th>
              <th>CO2e</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {approvedRows.map((row) => (
              <tr key={row.id}>
                <td>#{row.id}</td>
                <td>{row.category}</td>
                <td>{row.activity}</td>
                <td>{row.co2e}</td>
                <td><span className="pill locked">Locked</span></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}

function StatusBadge({ status, label }) {
  const map = {
    done: 'success',
    processing: 'info',
    pending: 'info',
    failed: 'danger',
  }
  return <span className={`pill ${map[status] || 'info'}`}>{label || status}</span>
}

function formatNumber(value) {
  if (value === null || value === undefined) {
    return '—'
  }
  const number = Number(value)
  if (Number.isNaN(number)) {
    return value
  }
  return new Intl.NumberFormat('en-IN', { maximumFractionDigits: 2 }).format(number)
}

export default App
