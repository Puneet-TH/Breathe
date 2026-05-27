import { NavLink, Route, Routes } from 'react-router-dom'

const summaryCards = [
  { label: 'Scope 1', value: '12,480', unit: 'kg CO2e', trend: '+4.1%' },
  { label: 'Scope 2', value: '64,220', unit: 'kg CO2e', trend: '-2.7%' },
  { label: 'Scope 3', value: '102,910', unit: 'kg CO2e', trend: '+8.9%' },
]

const recentJobs = [
  { id: 41, source: 'SAP', status: 'done', rows: 20, errors: 2, uploaded: '2024-02-10' },
  { id: 40, source: 'Utility', status: 'processing', rows: 15, errors: 0, uploaded: '2024-02-09' },
  { id: 39, source: 'Travel', status: 'done', rows: 25, errors: 1, uploaded: '2024-02-08' },
]

const reviewRows = [
  {
    id: 901,
    category: 'Flight',
    activity: '6,550 km',
    co2e: '1,670 kg',
    source: 'EMP-1007',
    suspicious: true,
    reason: 'Activity value is over 3x the job average',
  },
  {
    id: 902,
    category: 'Electricity',
    activity: '21,000 kWh',
    co2e: '17,220 kg',
    source: 'MTR-MUM-002',
    suspicious: true,
    reason: 'Unit could not be normalized',
  },
  {
    id: 903,
    category: 'Fuel',
    activity: '450 liters',
    co2e: '1,206 kg',
    source: 'PLANT_IN_MH_001',
    suspicious: false,
    reason: '',
  },
]

const jobRows = [
  { row: 7, status: 'error', message: 'Missing quantity or unit', raw: 'Menge: , Einheit: liters' },
  { row: 11, status: 'error', message: 'Missing quantity or unit', raw: 'Menge: 220, Einheit: ' },
]

const approvedRows = [
  { id: 801, category: 'Fuel', activity: '1200 liters', co2e: '3,216 kg', locked: true },
  { id: 802, category: 'Hotel', activity: '4 nights', co2e: '124 kg', locked: true },
  { id: 803, category: 'Electricity', activity: '8,400 kWh', co2e: '6,888 kg', locked: true },
]

const navItems = [
  { to: '/', label: 'Dashboard' },
  { to: '/upload', label: 'Upload' },
  { to: '/jobs', label: 'Jobs' },
  { to: '/jobs/41', label: 'Job Detail' },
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
  return (
    <section className="page">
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
          <span className="pill">3 active</span>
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
  return (
    <section className="page">
      <div className="panel split">
        <div>
          <h2>Upload data</h2>
          <p>Choose the client, source type, and CSV file to ingest.</p>
          <div className="form-grid">
            <label>
              Client
              <select defaultValue="indigo">
                <option value="indigo">Indigo Manufacturing</option>
                <option value="northwind">Northwind Logistics</option>
                <option value="atlas">Atlas Retail</option>
              </select>
            </label>
            <label>
              Source type
              <select defaultValue="sap">
                <option value="sap">SAP Fuel & Procurement</option>
                <option value="utility">Utility Electricity</option>
                <option value="travel">Corporate Travel</option>
              </select>
            </label>
            <label>
              CSV file
              <input type="file" accept=".csv" />
            </label>
          </div>
          <button className="btn primary">Upload & Parse</button>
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

function JobDetailPage() {
  return (
    <section className="page">
      <div className="panel">
        <div className="panel-header">
          <h2>Job 41 - SAP Fuel Export</h2>
          <StatusBadge status="done" />
        </div>
        <div className="alert">
          <strong>2 rows need attention.</strong>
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
                <td><StatusBadge status="failed" label="Error" /></td>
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
  return (
    <section className="page">
      <div className="panel">
        <div className="panel-header">
          <h2>Review queue</h2>
          <span className="pill warning">2 suspicious</span>
        </div>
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
                    <button className="btn success">Approve</button>
                    <button className="btn danger">Reject</button>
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
  return (
    <section className="page">
      <div className="panel">
        <div className="panel-header">
          <h2>Approved & locked records</h2>
          <span className="pill">Read-only</span>
        </div>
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

export default App
