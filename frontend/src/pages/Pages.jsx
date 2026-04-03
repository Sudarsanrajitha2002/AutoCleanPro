import { useState } from "react";
const API = "http://localhost:5000/api";

// ─── OBJECT DETECTOR ──────────────────────────────────────────────────────────
export function ObjectDetector() {
  const [image, setImage] = useState(null);
  const [preview, setPreview] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleFile = e => {
    const file = e.target.files[0];
    if (!file) return;
    setImage(file);
    setPreview(URL.createObjectURL(file));
    setResult(null);
  };

  const handleDetect = async () => {
    setLoading(true);
    try {
      const fd = new FormData();
      fd.append('image', image);
      const res = await fetch(`${API}/detection/analyze`, { method: 'POST', body: fd });
      const data = await res.json();
      setResult(data);
    } catch {
      // Demo
      setResult({
        total_special_items: 2,
        requires_special_care: true,
        detected_objects: [
          {
            label: 'Wooden Chair', care_level: 'High', confidence: 91.2,
            tools: ['Soft microfiber cloth', 'Wood-safe cleaner', 'Soft brush'],
            chemicals: ['Wood polish', 'Mild soap solution'],
            instructions: 'Use gentle circular motions. Avoid excessive moisture.'
          },
          {
            label: 'Sofa / Couch', care_level: 'High', confidence: 87.5,
            tools: ['Upholstery vacuum attachment', 'Soft brush'],
            chemicals: ['Fabric cleaner', 'Odor neutralizer'],
            instructions: 'Vacuum first. Spot-clean stains gently.'
          }
        ]
      });
    }
    setLoading(false);
  };

  const careColor = level => level === 'Very High' ? '#ff6b6b' : level === 'High' ? '#7c6bff' : '#00e5a0';

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Object <span>Detection</span></h1>
        <p className="page-sub">YOLOv5 · Custom Roboflow dataset · Special object identification</p>
      </div>
      <div className="grid-2" style={{ gap: 24 }}>
        <div className="card">
          <div className="card-title">Upload Image</div>
          <label className="upload-zone" style={{ display: 'block' }}>
            {preview
              ? <img src={preview} alt="preview" style={{ maxWidth: '100%', borderRadius: 8, maxHeight: 200, objectFit: 'contain' }} />
              : <>
                  <div className="upload-zone-icon">◉</div>
                  <div className="upload-zone-text">Upload room image for analysis</div>
                  <div className="upload-zone-sub">JPG, PNG supported · Max 16MB</div>
                </>
            }
            <input type="file" accept="image/*" style={{ display: 'none' }} onChange={handleFile} />
          </label>
          <button className="btn btn-primary" style={{ width: '100%', marginTop: 16 }}
            onClick={handleDetect} disabled={!image || loading}>
            {loading ? <><span className="spinner"></span> Analyzing...</> : '◉ Detect Objects'}
          </button>
        </div>

        <div>
          {result && (
            <>
              <div style={{ display: 'flex', gap: 12, marginBottom: 16 }}>
                <div className="stat-card" style={{ flex: 1 }}>
                  <div className="stat-value" style={{ color: '#00e5a0' }}>{result.total_special_items}</div>
                  <div className="stat-label">Special Objects Found</div>
                </div>
                <div className="stat-card" style={{ flex: 1 }}>
                  <div className="stat-value" style={{ color: result.requires_special_care ? '#ff6b6b' : '#00e5a0' }}>
                    {result.requires_special_care ? 'YES' : 'NO'}
                  </div>
                  <div className="stat-label">Requires Special Care</div>
                </div>
              </div>
              {result.detected_objects.map((obj, i) => (
                <div className="object-card" key={i}>
                  <div className="object-card-header">
                    <span className="object-name">{obj.label}</span>
                    <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
                      <span className="badge" style={{ background: `${careColor(obj.care_level)}22`, color: careColor(obj.care_level) }}>
                        {obj.care_level} Care
                      </span>
                      <span style={{ fontSize: 11, color: '#555566', fontFamily: 'DM Mono' }}>{obj.confidence}%</span>
                    </div>
                  </div>
                  <div style={{ fontSize: 12, color: '#555566', marginBottom: 8 }}>Tools Required:</div>
                  <div className="tool-list">
                    {obj.tools.map(t => <span className="tag" key={t}>{t}</span>)}
                  </div>
                  <div style={{ fontSize: 12, color: '#555566', marginTop: 10, marginBottom: 4 }}>Chemicals:</div>
                  <div className="tool-list">
                    {obj.chemicals.map(c => <span className="tag" key={c} style={{ color: '#7c6bff', borderColor: '#7c6bff44' }}>{c}</span>)}
                  </div>
                  <div style={{ marginTop: 10, fontSize: 12, color: '#8888aa', fontStyle: 'italic', lineHeight: 1.6 }}>
                    💡 {obj.instructions}
                  </div>
                </div>
              ))}
            </>
          )}
          {!result && (
            <div className="card" style={{ textAlign: 'center', padding: 40 }}>
              <div style={{ fontSize: 32, marginBottom: 12 }}>◉</div>
              <div style={{ color: '#555566', fontSize: 13 }}>Upload an image to detect special objects</div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

// ─── TIME ESTIMATOR ───────────────────────────────────────────────────────────
export function TimeEstimator() {
  const [form, setForm] = useState({
    floor_area_sqm: 80, num_rooms: 3, num_bathrooms: 1,
    num_furniture: 8, floor_type: 'tile', site_type: 'residential'
  });
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [blueprint, setBlueprint] = useState(null);
  const [bpResult, setBpResult] = useState(null);

  const handleChange = e => {
    const val = ['floor_area_sqm','num_rooms','num_bathrooms','num_furniture'].includes(e.target.name)
      ? Number(e.target.value) : e.target.value;
    setForm(f => ({ ...f, [e.target.name]: val }));
  };

  const handlePredict = async () => {
    setLoading(true);
    try {
      const res = await fetch(`http://localhost:5000/api/time/predict`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form)
      });
      setResult(await res.json());
    } catch {
      const h = form.floor_area_sqm * 0.04 + form.num_rooms * 0.5 + form.num_bathrooms * 0.75;
      setResult({
        estimated_hours: Math.round(h * 10) / 10,
        time_range: `${Math.round(h * 0.85 * 10) / 10} – ${Math.round(h * 1.15 * 10) / 10} hours`,
        workers_recommended: Math.max(1, Math.ceil(h / 3)),
        schedule_suggestion: h <= 4 ? 'Full morning session (8AM – 12PM)' : 'Full day session (8AM – 4PM)'
      });
    }
    setLoading(false);
  };

  const handleBlueprint = async e => {
    const file = e.target.files[0];
    if (!file) return;
    setBlueprint(file);
    const fd = new FormData();
    fd.append('blueprint', file);
    try {
      const res = await fetch(`http://localhost:5000/api/time/blueprint`, { method: 'POST', body: fd });
      const data = await res.json();
      setBpResult(data);
      setForm(f => ({ ...f, floor_area_sqm: data.floor_area_sqm }));
    } catch {
      setBpResult({ floor_area_sqm: 75.0, method: 'demo', confidence: 80 });
      setForm(f => ({ ...f, floor_area_sqm: 75 }));
    }
  };

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Time <span>Estimation</span></h1>
        <p className="page-sub">LSTM + GRU · Blueprint image processing · OpenCV floor area extraction</p>
      </div>
      <div className="grid-2" style={{ gap: 24 }}>
        <div className="card">
          <div className="card-title">Blueprint Upload (Optional)</div>
          <label className="upload-zone" style={{ display: 'block', marginBottom: 16 }}>
            <div className="upload-zone-icon" style={{ fontSize: 24 }}>📐</div>
            <div className="upload-zone-text">{blueprint ? blueprint.name : 'Upload floor blueprint'}</div>
            <div className="upload-zone-sub">Auto-extracts floor area using OpenCV</div>
            <input type="file" accept="image/*" style={{ display: 'none' }} onChange={handleBlueprint} />
          </label>
          {bpResult && (
            <div className="alert alert-success">
              ✓ Floor area extracted: {bpResult.floor_area_sqm} sqm ({bpResult.confidence}% confidence)
            </div>
          )}
          <hr className="divider" />
          <div className="card-title">Manual Input</div>
          <div className="grid-2">
            {[
              { name: 'floor_area_sqm', label: 'Floor Area (sqm)' },
              { name: 'num_rooms', label: 'No. of Rooms' },
              { name: 'num_bathrooms', label: 'Bathrooms' },
              { name: 'num_furniture', label: 'Furniture Count' },
            ].map(f => (
              <div className="form-group" key={f.name}>
                <label className="form-label">{f.label}</label>
                <input className="form-input" type="number" name={f.name} value={form[f.name]} onChange={handleChange} min="0" />
              </div>
            ))}
          </div>
          <div className="grid-2">
            <div className="form-group">
              <label className="form-label">Floor Type</label>
              <select className="form-select" name="floor_type" value={form.floor_type} onChange={handleChange}>
                <option value="tile">Tile</option>
                <option value="carpet">Carpet</option>
                <option value="cement">Cement</option>
                <option value="wood">Wood</option>
              </select>
            </div>
            <div className="form-group">
              <label className="form-label">Site Type</label>
              <select className="form-select" name="site_type" value={form.site_type} onChange={handleChange}>
                <option value="residential">Residential</option>
                <option value="office">Office</option>
                <option value="industrial">Industrial</option>
              </select>
            </div>
          </div>
          <button className="btn btn-primary" style={{ width: '100%' }} onClick={handlePredict} disabled={loading}>
            {loading ? <><span className="spinner"></span> Estimating...</> : '◷ Estimate Time'}
          </button>
        </div>
        <div>
          {result ? (
            <div className="result-box">
              <div className="result-label">Estimated Duration</div>
              <div className="result-value">{result.estimated_hours}h</div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 10, marginTop: 20 }}>
                {[
                  ['Time Range', result.time_range],
                  ['Workers Recommended', result.workers_recommended],
                  ['Schedule', result.schedule_suggestion],
                ].map(([k, v]) => (
                  <div key={k} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span style={{ fontSize: 12, color: '#555566' }}>{k}</span>
                    <span className="badge badge-green">{v}</span>
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <div className="card" style={{ textAlign: 'center', padding: 40 }}>
              <div style={{ fontSize: 32, marginBottom: 12 }}>◷</div>
              <div style={{ color: '#555566', fontSize: 13 }}>Fill in site details to estimate cleaning time</div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

// ─── WORKLOAD MANAGER ─────────────────────────────────────────────────────────
const DEFAULT_EMPLOYEES = [
  { id: 'E1', name: 'Kamal Perera', skills: ['deep_clean', 'carpet'], experience_years: 3, gender: 'male', max_hours_per_day: 8 },
  { id: 'E2', name: 'Nimal Silva', skills: ['glass', 'office'], experience_years: 5, gender: 'male', max_hours_per_day: 8 },
  { id: 'E3', name: 'Dilani Fernando', skills: ['residential', 'deep_clean'], experience_years: 2, gender: 'female', max_hours_per_day: 7 },
  { id: 'E4', name: 'Suresh Mendis', skills: ['industrial', 'carpet', 'glass'], experience_years: 4, gender: 'male', max_hours_per_day: 9 },
];

const DEFAULT_JOBS = [
  { id: 'J1', title: 'Office Deep Clean — Colombo 03', required_skills: ['office', 'glass'], duration_hours: 4, priority: 'high' },
  { id: 'J2', title: 'Residential Clean — Nugegoda', required_skills: ['residential'], duration_hours: 3, priority: 'normal' },
  { id: 'J3', title: 'Carpet Shampooing — Maharagama', required_skills: ['carpet'], duration_hours: 5, priority: 'normal' },
  { id: 'J4', title: 'Industrial Facility — Ratmalana', required_skills: ['industrial'], duration_hours: 6, priority: 'urgent' },
];

export function WorkloadManager() {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [method, setMethod] = useState('hybrid');

  const handleAssign = async () => {
    setLoading(true);
    try {
      const res = await fetch(`http://localhost:5000/api/workload/assign`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ employees: DEFAULT_EMPLOYEES, jobs: DEFAULT_JOBS, method })
      });
      setResult(await res.json());
    } catch {
      // Demo result
      setResult({
        optimization_score: 312.5,
        method_used: method,
        total_jobs: 4,
        total_employees: 4,
        assignments: [
          { job_id: 'J1', job_title: 'Office Deep Clean — Colombo 03', employee_name: 'Nimal Silva', duration_hours: 4, priority: 'high' },
          { job_id: 'J2', job_title: 'Residential Clean — Nugegoda', employee_name: 'Dilani Fernando', duration_hours: 3, priority: 'normal' },
          { job_id: 'J3', job_title: 'Carpet Shampooing — Maharagama', employee_name: 'Kamal Perera', duration_hours: 5, priority: 'normal' },
          { job_id: 'J4', job_title: 'Industrial Facility — Ratmalana', employee_name: 'Suresh Mendis', duration_hours: 6, priority: 'urgent' },
        ],
        employee_summary: [
          { employee_id: 'E1', name: 'Kamal Perera', assigned_hours: 5, capacity_hours: 8, utilization_pct: 62.5, status: 'underutilized' },
          { employee_id: 'E2', name: 'Nimal Silva', assigned_hours: 4, capacity_hours: 8, utilization_pct: 50.0, status: 'underutilized' },
          { employee_id: 'E3', name: 'Dilani Fernando', assigned_hours: 3, capacity_hours: 7, utilization_pct: 42.8, status: 'underutilized' },
          { employee_id: 'E4', name: 'Suresh Mendis', assigned_hours: 6, capacity_hours: 9, utilization_pct: 66.7, status: 'optimal' },
        ]
      });
    }
    setLoading(false);
  };

  const priorityColor = p => p === 'urgent' ? '#ff6b6b' : p === 'high' ? '#7c6bff' : '#8888aa';
  const statusColor = s => s === 'overloaded' ? '#ff6b6b' : s === 'optimal' ? '#00e5a0' : '#7c6bff';

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Workload <span>Balancer</span></h1>
        <p className="page-sub">Genetic Algorithm + Particle Swarm Optimization · Dynamic task assignment</p>
      </div>

      <div className="grid-2" style={{ gap: 24, marginBottom: 24 }}>
        <div className="card">
          <div className="card-title">Employees ({DEFAULT_EMPLOYEES.length})</div>
          {DEFAULT_EMPLOYEES.map(e => (
            <div key={e.id} style={{ padding: '10px 0', borderBottom: '1px solid #2a2a35' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4 }}>
                <span style={{ fontWeight: 600, fontSize: 14 }}>{e.name}</span>
                <span style={{ fontSize: 11, color: '#555566', fontFamily: 'DM Mono' }}>{e.experience_years}y exp</span>
              </div>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 4 }}>
                {e.skills.map(s => <span className="tag" key={s}>{s}</span>)}
              </div>
            </div>
          ))}
        </div>
        <div className="card">
          <div className="card-title">Jobs Queue ({DEFAULT_JOBS.length})</div>
          {DEFAULT_JOBS.map(j => (
            <div key={j.id} style={{ padding: '10px 0', borderBottom: '1px solid #2a2a35' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4 }}>
                <span style={{ fontWeight: 600, fontSize: 13 }}>{j.title}</span>
                <span className="badge" style={{ background: `${priorityColor(j.priority)}22`, color: priorityColor(j.priority) }}>
                  {j.priority}
                </span>
              </div>
              <span style={{ fontSize: 11, color: '#555566', fontFamily: 'DM Mono' }}>{j.duration_hours}h · {j.required_skills.join(', ')}</span>
            </div>
          ))}
        </div>
      </div>

      <div className="card" style={{ marginBottom: 24 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
          <div className="form-group" style={{ margin: 0, flex: 1 }}>
            <label className="form-label">Optimization Method</label>
            <select className="form-select" value={method} onChange={e => setMethod(e.target.value)}>
              <option value="hybrid">Hybrid (GA + PSO)</option>
              <option value="ga">Genetic Algorithm only</option>
              <option value="pso">Particle Swarm only</option>
            </select>
          </div>
          <button className="btn btn-primary" style={{ marginTop: 16 }} onClick={handleAssign} disabled={loading}>
            {loading ? <><span className="spinner"></span> Optimizing...</> : '⬡ Run Optimization'}
          </button>
        </div>
      </div>

      {result && (
        <>
          <div className="grid-4" style={{ marginBottom: 24 }}>
            {[
              { v: result.total_jobs, l: 'Total Jobs' },
              { v: result.total_employees, l: 'Employees' },
              { v: result.optimization_score?.toFixed(0), l: 'Fitness Score' },
              { v: result.method_used?.toUpperCase(), l: 'Method Used' },
            ].map((s, i) => (
              <div className="stat-card" key={i}>
                <div className="stat-value" style={{ color: i % 2 === 0 ? '#00e5a0' : '#7c6bff' }}>{s.v}</div>
                <div className="stat-label">{s.l}</div>
              </div>
            ))}
          </div>

          <div className="grid-2" style={{ gap: 24 }}>
            <div className="card">
              <div className="card-title">Task Assignments</div>
              <table className="table">
                <thead>
                  <tr><th>Job</th><th>Assigned To</th><th>Hours</th><th>Priority</th></tr>
                </thead>
                <tbody>
                  {result.assignments.map(a => (
                    <tr key={a.job_id}>
                      <td style={{ fontSize: 12 }}>{a.job_title}</td>
                      <td style={{ color: '#00e5a0' }}>{a.employee_name}</td>
                      <td>{a.duration_hours}h</td>
                      <td><span style={{ color: priorityColor(a.priority), fontSize: 11 }}>{a.priority}</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="card">
              <div className="card-title">Employee Utilization</div>
              {result.employee_summary.map(e => (
                <div key={e.employee_id} style={{ marginBottom: 16 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 4 }}>
                    <span style={{ fontSize: 14, fontWeight: 600 }}>{e.name}</span>
                    <span className="badge" style={{ background: `${statusColor(e.status)}22`, color: statusColor(e.status) }}>
                      {e.status}
                    </span>
                  </div>
                  <div style={{ fontSize: 11, color: '#555566', marginBottom: 4, fontFamily: 'DM Mono' }}>
                    {e.assigned_hours}h / {e.capacity_hours}h · {e.utilization_pct}%
                  </div>
                  <div className="progress-bar">
                    <div className={`progress-fill ${e.status === 'overloaded' ? 'overload' : ''}`}
                      style={{ width: `${Math.min(e.utilization_pct, 100)}%` }}></div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
