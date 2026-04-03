export default function Dashboard({ setPage }) {
  const stats = [
    { value: '4', label: 'AI Components', color: '#00e5a0' },
    { value: '98%', label: 'Detection Accuracy', color: '#7c6bff' },
    { value: '35%', label: 'Efficiency Gain', color: '#00e5a0' },
    { value: '24/7', label: 'System Uptime', color: '#7c6bff' },
  ];

  const modules = [
    {
      id: 'cost', icon: '◈', title: 'Cost Prediction',
      desc: 'ANN + LSTM/GRU model predicts cleaning costs from site details and blueprints.',
      tech: ['ANN', 'LSTM', 'GRU', 'StandardScaler'], color: '#00e5a0'
    },
    {
      id: 'detection', icon: '◉', title: 'Object Detection',
      desc: 'YOLOv5-powered detection identifies special objects requiring delicate handling.',
      tech: ['YOLOv5', 'OpenCV', 'Roboflow', 'CNN'], color: '#7c6bff'
    },
    {
      id: 'time', icon: '◷', title: 'Time Estimation',
      desc: 'Deep learning model with blueprint image processing for accurate time prediction.',
      tech: ['LSTM', 'GRU', 'OpenCV', 'imutils'], color: '#00e5a0'
    },
    {
      id: 'workload', icon: '⬡', title: 'Workload Balancer',
      desc: 'Genetic Algorithm + PSO for optimal employee-task assignment.',
      tech: ['Genetic Algorithm', 'PSO', 'Optimization'], color: '#7c6bff'
    }
  ];

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">
          <span>Auto</span>CleanPro
        </h1>
        <p className="page-sub">AI-Driven Cleaning Management System · R24-091 · SLIIT</p>
      </div>

      <div className="grid-4" style={{ marginBottom: 24 }}>
        {stats.map((s, i) => (
          <div className="stat-card" key={i}>
            <div className="stat-value" style={{ color: s.color }}>{s.value}</div>
            <div className="stat-label">{s.label}</div>
          </div>
        ))}
      </div>

      <div className="grid-2">
        {modules.map(m => (
          <div
            key={m.id}
            className="card"
            style={{ cursor: 'pointer', transition: 'border-color 0.15s' }}
            onClick={() => setPage(m.id)}
            onMouseEnter={e => e.currentTarget.style.borderColor = m.color}
            onMouseLeave={e => e.currentTarget.style.borderColor = '#2a2a35'}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 12 }}>
              <span style={{ fontSize: 22, color: m.color }}>{m.icon}</span>
              <span style={{ fontWeight: 700, fontSize: 16 }}>{m.title}</span>
            </div>
            <p style={{ fontSize: 13, color: '#8888aa', lineHeight: 1.6, marginBottom: 14 }}>{m.desc}</p>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 4 }}>
              {m.tech.map(t => (
                <span key={t} className="tag">{t}</span>
              ))}
            </div>
          </div>
        ))}
      </div>

      <div className="card" style={{ marginTop: 24 }}>
        <div className="card-title">Research Context</div>
        <p style={{ fontSize: 13, color: '#8888aa', lineHeight: 1.7 }}>
          This system addresses persistent challenges in the cleaning industry by integrating
          four AI components into a unified platform. The research (R24-091) was conducted
          at SLIIT, targeting improvements in cost efficiency, time management, task identification
          accuracy, and labor productivity compared to traditional cleaning methods.
        </p>
        <div style={{ display: 'flex', gap: 12, marginTop: 16 }}>
          <span className="badge badge-green">B.Sc. IT — SLIIT</span>
          <span className="badge badge-purple">Python · Flask · React.js</span>
          <span className="badge badge-green">TensorFlow · YOLOv5</span>
        </div>
      </div>
    </div>
  );
}
