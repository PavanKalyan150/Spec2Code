import React, { useState, useEffect } from 'react';
import { 
  Zap, FileText, Layers, Cpu, CheckCircle, XCircle, Sun, Moon, 
  LogOut, FolderPlus, UploadCloud, Activity, DollarSign, User, Lock, ArrowRight, RefreshCw, AlertTriangle, Copy, Code
} from 'lucide-react';

const API_BASE_URL = 'http://127.0.0.1:8000/api/v1';
const WS_BASE_URL = 'ws://127.0.0.1:8000/api/v1';

export default function App() {
  const [token, setToken] = useState(localStorage.getItem('token') || null);
  const [theme, setTheme] = useState(localStorage.getItem('theme') || 'dark');
  const [authMode, setAuthMode] = useState('signin');
  
  // Auth Form State
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [authError, setAuthError] = useState('');
  const [authSuccess, setAuthSuccess] = useState('');

  // Dashboard State
  const [projects, setProjects] = useState([]);
  const [activeProjectId, setActiveProjectId] = useState(null);
  const [documents, setDocuments] = useState([]);
  const [activeRunId, setActiveRunId] = useState(null);
  const [runDetails, setRunDetails] = useState(null);
  const [telemetry, setTelemetry] = useState(null);
  const [generatedCodeFiles, setGeneratedCodeFiles] = useState([]);
  const [selectedCodePath, setSelectedCodePath] = useState(null);
  const [copied, setCopied] = useState(false);
  const [activeTab, setActiveTab] = useState('docs');

  // New Project Form
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [newProjectName, setNewProjectName] = useState('');
  const [newProjectDesc, setNewProjectDesc] = useState('');

  // Upload State
  const [uploadFile, setUploadFile] = useState(null);
  const [uploadStatus, setUploadStatus] = useState('');

  // HITL WebSocket Status
  const [wsStatus, setWsStatus] = useState('');

  // Save token and theme to localStorage & apply body classes
  useEffect(() => {
    if (token) localStorage.setItem('token', token);
    else localStorage.removeItem('token');
  }, [token]);

  useEffect(() => {
    document.documentElement.className = `theme-${theme}`;
    document.body.className = `theme-${theme}`;
    localStorage.setItem('theme', theme);
  }, [theme]);

  // Helper Headers
  const getHeaders = () => ({
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  });

  // Fetch User Projects
  const fetchProjects = async () => {
    if (!token) return;
    try {
      const res = await fetch(`${API_BASE_URL}/projects`, { headers: getHeaders() });
      if (res.ok) {
        const data = await res.json();
        setProjects(data);
        if (data.length > 0 && !activeProjectId) {
          setActiveProjectId(data[0].id);
        }
      }
    } catch (err) {
      console.error("Failed to fetch projects", err);
    }
  };

  // Fetch Project Documents
  const fetchDocuments = async () => {
    if (!token || !activeProjectId) return;
    try {
      const res = await fetch(`${API_BASE_URL}/projects/${activeProjectId}/documents`, { headers: getHeaders() });
      if (res.ok) {
        const data = await res.json();
        setDocuments(data);
      }
    } catch (err) {
      console.error("Failed to fetch documents", err);
    }
  };

  // Fetch Active Run Status & Generated Code Files
  const fetchRunStatus = async () => {
    if (!token || !activeProjectId || !activeRunId) return;
    try {
      const res = await fetch(`${API_BASE_URL}/projects/${activeProjectId}/workflows/runs/${activeRunId}`, { headers: getHeaders() });
      if (res.ok) {
        const data = await res.json();
        setRunDetails(data);
      }
      
      const usageRes = await fetch(`${API_BASE_URL}/projects/${activeProjectId}/workflows/runs/${activeRunId}/usage`, { headers: getHeaders() });
      if (usageRes.ok) {
        const uData = await usageRes.json();
        setTelemetry(uData);
      }

      const codeRes = await fetch(`${API_BASE_URL}/projects/${activeProjectId}/workflows/runs/${activeRunId}/code`, { headers: getHeaders() });
      if (codeRes.ok) {
        const cData = await codeRes.json();
        setGeneratedCodeFiles(cData.files || []);
        if (cData.files && cData.files.length > 0 && !selectedCodePath) {
          setSelectedCodePath(cData.files[0].path);
        }
      }
    } catch (err) {
      console.error("Failed to fetch run details", err);
    }
  };

  useEffect(() => {
    if (token) {
      fetchProjects();
    }
  }, [token]);

  useEffect(() => {
    if (activeProjectId) {
      fetchDocuments();
    }
  }, [activeProjectId]);

  useEffect(() => {
    if (activeRunId) {
      fetchRunStatus();
      const interval = setInterval(fetchRunStatus, 3000);
      return () => clearInterval(interval);
    }
  }, [activeRunId, activeProjectId]);

  // Authentication Handlers
  const handleSignIn = async (e) => {
    e.preventDefault();
    setAuthError('');
    try {
      const res = await fetch(`${API_BASE_URL}/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password })
      });
      if (res.ok) {
        const data = await res.json();
        setToken(data.access_token);
      } else {
        setAuthError('Invalid credentials. Please check your email and password.');
      }
    } catch (err) {
      setAuthError('Server error. Is the backend running on port 8000?');
    }
  };

  const handleSignUp = async (e) => {
    e.preventDefault();
    setAuthError('');
    setAuthSuccess('');
    try {
      const res = await fetch(`${API_BASE_URL}/auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password, full_name: fullName })
      });
      if (res.ok) {
        setAuthSuccess('Account registered successfully! Please Sign In.');
        setAuthMode('signin');
      } else {
        const errData = await res.json();
        setAuthError(errData.detail || 'Registration failed.');
      }
    } catch (err) {
      setAuthError('Server error during registration.');
    }
  };

  // Create Project
  const handleCreateProject = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch(`${API_BASE_URL}/projects`, {
        method: 'POST',
        headers: getHeaders(),
        body: JSON.stringify({ name: newProjectName, description: newProjectDesc })
      });
      if (res.ok) {
        const data = await res.json();
        setActiveProjectId(data.id);
        setShowCreateModal(false);
        setNewProjectName('');
        setNewProjectDesc('');
        fetchProjects();
      }
    } catch (err) {
      console.error("Failed to create project", err);
    }
  };

  // Upload Document
  const handleUploadDocument = async (e) => {
    e.preventDefault();
    if (!uploadFile || !activeProjectId) return;
    setUploadStatus('Uploading & vectorizing...');

    const formData = new FormData();
    formData.append('file', uploadFile);

    try {
      const res = await fetch(`${API_BASE_URL}/projects/${activeProjectId}/documents`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` },
        body: formData
      });
      if (res.ok) {
        setUploadStatus('Document ingested and vectorized successfully!');
        setUploadFile(null);
        fetchDocuments();
      } else {
        setUploadStatus('Upload failed.');
      }
    } catch (err) {
      setUploadStatus('Error during upload.');
    }
  };

  // Trigger Workflow Stage
  const triggerWorkflow = async (stage) => {
    if (!activeProjectId) return;
    try {
      const res = await fetch(`${API_BASE_URL}/projects/${activeProjectId}/workflows/${stage}`, {
        method: 'POST',
        headers: getHeaders()
      });
      if (res.ok) {
        const data = await res.json();
        setActiveRunId(data.id);
        setRunDetails(data);
        setGeneratedCodeFiles([]);
        setSelectedCodePath(null);
        setActiveTab('pipeline');
      } else {
        const errData = await res.json();
        alert(errData.detail || `Failed to trigger ${stage} workflow.`);
      }
    } catch (err) {
      alert(`Error triggering ${stage} workflow.`);
    }
  };

  // HITL WebSocket Approval Action
  const handleWebSocketHITL = (action) => {
    if (!activeRunId) return;
    setWsStatus('Connecting to WebSocket channel...');

    try {
      const ws = new WebSocket(`${WS_BASE_URL}/runs/${activeRunId}/hitl`);

      ws.onopen = () => {
        setWsStatus('WebSocket Connected. Sending approval...');
      };

      ws.onmessage = (event) => {
        const payload = JSON.parse(event.data);
        if (payload.event === 'connected') {
          ws.send(JSON.stringify({ action, feedback: action === 'reject' ? 'Rejected by user' : '' }));
        } else if (payload.event === 'hitl_received') {
          setWsStatus(`Action '${action}' processed! Updated status: ${payload.status}`);
          ws.close();
          fetchRunStatus();
        }
      };

      ws.onerror = (err) => {
        setWsStatus('WebSocket Connection Error.');
      };
    } catch (err) {
      setWsStatus('Failed to establish WebSocket.');
    }
  };

  const toggleTheme = () => setTheme(theme === 'dark' ? 'light' : 'dark');

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  // Render Authentication Screen
  if (!token) {
    return (
      <div className={`theme-${theme}`} style={{ minHeight: '100vh' }}>
        <div className="central-container">
          <div style={{ display: 'flex', justifyContent: 'flex-end', marginBottom: '16px' }}>
            <button className="btn-secondary" onClick={toggleTheme}>
              {theme === 'dark' ? <Sun size={16} /> : <Moon size={16} />}
              {theme === 'dark' ? 'Light Theme' : 'Dark Theme'}
            </button>
          </div>

          <div className="auth-wrapper">
            <div className="auth-card">
              <div style={{ textAlign: 'center', marginBottom: '24px' }}>
                <div style={{ display: 'inline-flex', alignItems: 'center', gap: '10px' }}>
                  <Zap size={36} color="var(--primary-accent)" />
                  <h1 className="brand-title" style={{ fontSize: '2.4rem' }}>spec2code</h1>
                </div>
                <p className="brand-subtitle">Autonomous AI Spec-to-Code Pipeline</p>
              </div>

              <div className="auth-tabs">
                <div 
                  className={`auth-tab ${authMode === 'signin' ? 'active' : ''}`}
                  onClick={() => { setAuthMode('signin'); setAuthError(''); }}
                >
                  Sign In
                </div>
                <div 
                  className={`auth-tab ${authMode === 'signup' ? 'active' : ''}`}
                  onClick={() => { setAuthMode('signup'); setAuthError(''); }}
                >
                  Sign Up
                </div>
              </div>

              {authError && (
                <div style={{ background: 'rgba(239, 68, 68, 0.15)', border: '1px solid rgba(239, 68, 68, 0.3)', color: '#f87171', padding: '12px', borderRadius: '12px', fontSize: '0.88rem', marginBottom: '16px' }}>
                  {authError}
                </div>
              )}

              {authSuccess && (
                <div style={{ background: 'rgba(34, 197, 94, 0.15)', border: '1px solid rgba(34, 197, 94, 0.3)', color: '#4ade80', padding: '12px', borderRadius: '12px', fontSize: '0.88rem', marginBottom: '16px' }}>
                  {authSuccess}
                </div>
              )}

              {authMode === 'signin' ? (
                <form onSubmit={handleSignIn}>
                  <div className="form-group">
                    <label className="form-label">Email Address</label>
                    <input 
                      type="email" 
                      className="form-input" 
                      placeholder="user@example.com"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      required
                    />
                  </div>
                  <div className="form-group">
                    <label className="form-label">Password</label>
                    <input 
                      type="password" 
                      className="form-input" 
                      placeholder="••••••••"
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      required
                    />
                  </div>
                  <button type="submit" className="btn-primary" style={{ width: '100%', marginTop: '12px' }}>
                    Sign In to spec2code <ArrowRight size={16} />
                  </button>
                </form>
              ) : (
                <form onSubmit={handleSignUp}>
                  <div className="form-group">
                    <label className="form-label">Full Name</label>
                    <input 
                      type="text" 
                      className="form-input" 
                      placeholder="Alex Rivers"
                      value={fullName}
                      onChange={(e) => setFullName(e.target.value)}
                      required
                    />
                  </div>
                  <div className="form-group">
                    <label className="form-label">Email Address</label>
                    <input 
                      type="email" 
                      className="form-input" 
                      placeholder="user@example.com"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      required
                    />
                  </div>
                  <div className="form-group">
                    <label className="form-label">Password</label>
                    <input 
                      type="password" 
                      className="form-input" 
                      placeholder="••••••••"
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      required
                    />
                  </div>
                  <button type="submit" className="btn-primary" style={{ width: '100%', marginTop: '12px' }}>
                    Create Workspace Profile <ArrowRight size={16} />
                  </button>
                </form>
              )}
            </div>
          </div>
        </div>
      </div>
    );
  }

  const activeProject = projects.find(p => p.id === activeProjectId);
  const activeCodeFile = generatedCodeFiles.find(f => f.path === selectedCodePath) || generatedCodeFiles[0];

  // Render Main Workbench with Centralized Layout
  return (
    <div className={`theme-${theme}`} style={{ minHeight: '100vh' }}>
      <div className="central-container">
        {/* Brand Header */}
        <div className="brand-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
            <Zap size={36} color="var(--primary-accent)" />
            <div>
              <h1 className="brand-title">spec2code</h1>
              <p className="brand-subtitle">Autonomous AI Spec-to-Code Engineering Workbench</p>
            </div>
          </div>

          <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
            <button className="btn-secondary" onClick={toggleTheme}>
              {theme === 'dark' ? <Sun size={16} /> : <Moon size={16} />}
              {theme === 'dark' ? 'Light Theme' : 'Dark Theme'}
            </button>
            <button className="btn-secondary" onClick={() => setToken(null)}>
              <LogOut size={16} /> Logout
            </button>
          </div>
        </div>

        {/* Metrics Summary Grid */}
        <div className="metrics-grid">
          <div className="metric-card">
            <div className="metric-label">Active Workspace Project</div>
            <div className="metric-value">
              {activeProject ? activeProject.name : 'Select Project'}
            </div>
          </div>
          <div className="metric-card">
            <div className="metric-label">Uploaded Specs (RAG)</div>
            <div className="metric-value">{documents.length} Docs</div>
          </div>
          <div className="metric-card">
            <div className="metric-label">Current Pipeline Status</div>
            <div className="metric-value">
              {runDetails ? (
                <span className={`badge badge-${runDetails.status}`}>{runDetails.status}</span>
              ) : 'Idle'}
            </div>
          </div>
          <div className="metric-card">
            <div className="metric-label">Run Cost (USD)</div>
            <div className="metric-value" style={{ color: 'var(--primary-accent)' }}>
              ${telemetry ? telemetry.total_cost_usd.toFixed(4) : '0.0000'}
            </div>
          </div>
        </div>

        {/* Project Selector & Actions Card */}
        <div className="glass-card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '18px 24px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
            <span style={{ fontWeight: 600, fontSize: '0.9rem', color: 'var(--text-muted)' }}>Project:</span>
            <select 
              className="form-select" 
              style={{ width: '280px' }}
              value={activeProjectId || ''}
              onChange={(e) => { setActiveProjectId(e.target.value); setActiveRunId(null); setRunDetails(null); }}
            >
              {projects.map(p => (
                <option key={p.id} value={p.id}>{p.name}</option>
              ))}
            </select>
          </div>

          <button className="btn-primary" onClick={() => setShowCreateModal(true)}>
            <FolderPlus size={16} /> Initialize New Project
          </button>
        </div>

        {/* Create Project Modal */}
        {showCreateModal && (
          <div style={{ position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, background: 'rgba(0,0,0,0.6)', backdropFilter: 'blur(6px)', display: 'flex', justifyContent: 'center', alignItems: 'center', zIndex: 1000 }}>
            <div className="glass-card" style={{ width: '440px', background: 'var(--glass-bg)' }}>
              <h3 style={{ marginTop: 0 }}>Initialize New Project</h3>
              <form onSubmit={handleCreateProject}>
                <div className="form-group">
                  <label className="form-label">Project Title</label>
                  <input 
                    type="text" 
                    className="form-input"
                    placeholder="e.g. E-Commerce Microservice"
                    value={newProjectName}
                    onChange={(e) => setNewProjectName(e.target.value)}
                    required
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">Description</label>
                  <textarea 
                    className="form-textarea"
                    placeholder="Brief description of application requirements"
                    value={newProjectDesc}
                    onChange={(e) => setNewProjectDesc(e.target.value)}
                    rows={3}
                  />
                </div>
                <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px', marginTop: '20px' }}>
                  <button type="button" className="btn-secondary" onClick={() => setShowCreateModal(false)}>Cancel</button>
                  <button type="submit" className="btn-primary">Create Project</button>
                </div>
              </form>
            </div>
          </div>
        )}

        {/* Centralized Workbench Navigation Tabs */}
        <div className="tabs-header">
          <button className={`tab-btn ${activeTab === 'docs' ? 'active' : ''}`} onClick={() => setActiveTab('docs')}>
            <FileText size={16} /> 1. Document Ingestion & RAG
          </button>
          <button className={`tab-btn ${activeTab === 'pipeline' ? 'active' : ''}`} onClick={() => setActiveTab('pipeline')}>
            <Zap size={16} /> 2. Workflows & HITL
          </button>
          <button className={`tab-btn ${activeTab === 'output' ? 'active' : ''}`} onClick={() => setActiveTab('output')}>
            <Code size={16} /> 3. Result Artifacts & Generated Code
          </button>
          <button className={`tab-btn ${activeTab === 'telemetry' ? 'active' : ''}`} onClick={() => setActiveTab('telemetry')}>
            <Activity size={16} /> 4. Cost Telemetry
          </button>
        </div>

        {/* Tab 1: Document Ingestion */}
        {activeTab === 'docs' && (
          <div className="glass-card">
            <h3 style={{ marginBottom: '6px' }}>Ingest Specification Documents (PRD / BRD / TRD)</h3>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', marginBottom: '24px' }}>
              Upload product specifications to extract and chunk text embeddings into ChromaDB for AI RAG retrieval.
            </p>

            <form onSubmit={handleUploadDocument}>
              <div style={{ display: 'flex', gap: '16px', alignItems: 'center' }}>
                <input 
                  type="file" 
                  className="form-input" 
                  accept=".pdf,.docx,.txt,.md"
                  onChange={(e) => setUploadFile(e.target.files[0])}
                />
                <button type="submit" className="btn-primary" disabled={!uploadFile}>
                  <UploadCloud size={16} /> Ingest Document
                </button>
              </div>
              {uploadStatus && (
                <p style={{ fontSize: '0.88rem', color: 'var(--primary-accent)', marginTop: '10px' }}>{uploadStatus}</p>
              )}
            </form>

            <h4 style={{ marginTop: '32px', marginBottom: '14px' }}>Currently Indexed Specs ({documents.length})</h4>
            {documents.length === 0 ? (
              <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>No documents uploaded yet for this project.</p>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                {documents.map((doc) => (
                  <div key={doc.id} style={{ background: 'var(--card-bg)', border: '1px solid var(--card-border)', padding: '14px 18px', borderRadius: '12px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div>
                      <strong style={{ fontSize: '0.95rem' }}>📄 {doc.filename}</strong>
                      <span style={{ fontSize: '0.82rem', color: 'var(--text-muted)', marginLeft: '14px' }}>Type: {doc.file_type.toUpperCase()}</span>
                    </div>
                    <span className="badge badge-completed">{doc.chunk_count} Chunks Indexed</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Tab 2: Workflow Pipeline & HITL */}
        {activeTab === 'pipeline' && (
          <div>
            <div className="glass-card">
              <h3 style={{ marginBottom: '6px' }}>Autonomous Pipeline Execution</h3>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', marginBottom: '24px' }}>
                Trigger multi-agent workflow stages sequentially to convert requirements into a generated codebase.
              </p>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '18px' }}>
                {/* Stage 1 */}
                <div style={{ background: 'var(--card-bg)', border: '1px solid var(--card-border)', borderRadius: '14px', padding: '22px' }}>
                  <h4>Stage 1: Requirements</h4>
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', minHeight: '40px' }}>Executes RAG retrieval over uploaded specs and generates requirements document.</p>
                  <button className="btn-primary" style={{ width: '100%', marginTop: '14px' }} onClick={() => triggerWorkflow('requirements')}>
                    ▶ Run Requirements
                  </button>
                </div>

                {/* Stage 2 */}
                <div style={{ background: 'var(--card-bg)', border: '1px solid var(--card-border)', borderRadius: '14px', padding: '22px' }}>
                  <h4>Stage 2: Planning</h4>
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', minHeight: '40px' }}>Selects agentic design patterns and creates structured task graph.</p>
                  <button className="btn-primary" style={{ width: '100%', marginTop: '14px' }} onClick={() => triggerWorkflow('planning')}>
                    ▶ Run System Planning
                  </button>
                </div>

                {/* Stage 3 */}
                <div style={{ background: 'var(--card-bg)', border: '1px solid var(--card-border)', borderRadius: '14px', padding: '22px' }}>
                  <h4>Stage 3: Code Generation</h4>
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', minHeight: '40px' }}>Deploys developer agents to execute tasks and generate source code files.</p>
                  <button className="btn-primary" style={{ width: '100%', marginTop: '14px' }} onClick={() => triggerWorkflow('codegen')}>
                    ▶ Run Code Generation
                  </button>
                </div>
              </div>
            </div>

            {/* HITL Interactive Approval Panel */}
            {runDetails && runDetails.status === 'paused' && (
              <div className="hitl-banner">
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                  <AlertTriangle size={26} color="#fbbf24" />
                  <h3 style={{ margin: 0, color: '#fbbf24' }}>Human-In-The-Loop (HITL) Approval Required</h3>
                </div>
                <p style={{ color: 'var(--text-muted)', margin: '12px 0 18px 0', fontSize: '0.92rem' }}>
                  The Requirements Gathering stage completed its gap analysis. Please review the generated Requirement Specification artifact in Tab 3 and approve over WebSocket to proceed to System Planning.
                </p>

                {wsStatus && (
                  <div style={{ fontSize: '0.88rem', color: 'var(--primary-accent)', marginBottom: '14px' }}>{wsStatus}</div>
                )}

                <div style={{ display: 'flex', gap: '14px' }}>
                  <button className="btn-success" onClick={() => handleWebSocketHITL('approve')}>
                    <CheckCircle size={16} /> Approve (via WebSocket)
                  </button>
                  <button className="btn-danger" onClick={() => handleWebSocketHITL('reject')}>
                    <XCircle size={16} /> Reject Specification
                  </button>
                </div>
              </div>
            )}

            {/* Active Run Status */}
            {runDetails && (
              <div className="glass-card">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
                  <h4 style={{ margin: 0 }}>Active Run Context: <code>{runDetails.id}</code></h4>
                  <button className="btn-secondary" onClick={fetchRunStatus}>
                    <RefreshCw size={14} /> Refresh Status
                  </button>
                </div>
                <p style={{ fontSize: '0.9rem', margin: '4px 0' }}>Workflow Stage: <strong>{runDetails.workflow_type.toUpperCase()}</strong></p>
                <p style={{ fontSize: '0.9rem', margin: '4px 0' }}>Status: <span className={`badge badge-${runDetails.status}`}>{runDetails.status}</span></p>
              </div>
            )}
          </div>
        )}

        {/* Tab 3: Artifact & Code Viewer */}
        {activeTab === 'output' && (
          <div className="glass-card">
            <h3>Generated Output & Code Templates</h3>

            {/* If Generated Code Files exist */}
            {generatedCodeFiles.length > 0 ? (
              <div>
                <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', marginBottom: '16px' }}>
                  Browse generated source code files produced by the autonomous developer agents:
                </p>

                {/* File selector pills */}
                <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', marginBottom: '16px' }}>
                  {generatedCodeFiles.map((file) => (
                    <button
                      key={file.path}
                      className={`btn-secondary ${selectedCodePath === file.path ? 'active' : ''}`}
                      style={{
                        background: selectedCodePath === file.path ? 'var(--tab-active-bg)' : 'var(--card-bg)',
                        color: selectedCodePath === file.path ? 'var(--tab-active-text)' : 'var(--text-main)',
                        borderColor: selectedCodePath === file.path ? 'var(--primary-accent)' : 'var(--glass-border)'
                      }}
                      onClick={() => setSelectedCodePath(file.path)}
                    >
                      📄 {file.path}
                    </button>
                  ))}
                </div>

                {/* Selected Code File View */}
                {activeCodeFile && (
                  <div style={{ background: 'var(--card-bg)', border: '1px solid var(--card-border)', borderRadius: '14px', padding: '20px' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px', borderBottom: '1px solid var(--glass-border)', paddingBottom: '10px' }}>
                      <span style={{ fontWeight: 600, fontSize: '0.95rem' }}>📄 `{activeCodeFile.path}`</span>
                      <button className="btn-secondary" style={{ padding: '6px 12px', fontSize: '0.82rem' }} onClick={() => copyToClipboard(activeCodeFile.content)}>
                        <Copy size={14} /> {copied ? 'Copied!' : 'Copy Code'}
                      </button>
                    </div>
                    <pre style={{ overflowX: 'auto', whiteSpace: 'pre-wrap', fontFamily: 'Fira Code, monospace', fontSize: '0.88rem', margin: 0, color: 'var(--text-main)' }}>
                      {activeCodeFile.content}
                    </pre>
                  </div>
                )}
              </div>
            ) : runDetails && runDetails.result_artifact ? (
              <div style={{ background: 'var(--card-bg)', border: '1px solid var(--card-border)', padding: '24px', borderRadius: '14px', overflowX: 'auto', whiteSpace: 'pre-wrap', fontFamily: 'Fira Code, monospace', fontSize: '0.9rem' }}>
                {runDetails.result_artifact}
              </div>
            ) : (
              <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
                No result artifacts or generated code files available yet. Trigger a workflow stage (Requirements, Planning, or Code Generation) to generate specs and code templates.
              </p>
            )}
          </div>
        )}

        {/* Tab 4: Telemetry */}
        {activeTab === 'telemetry' && (
          <div className="glass-card">
            <h3>LLM Accounting & Node Cost Telemetry</h3>
            {telemetry ? (
              <div>
                <div style={{ display: 'flex', gap: '40px', marginBottom: '24px' }}>
                  <div>
                    <span className="metric-label">Total Tokens</span>
                    <div className="metric-value">{telemetry.total_tokens}</div>
                  </div>
                  <div>
                    <span className="metric-label">Total Cost</span>
                    <div className="metric-value" style={{ color: 'var(--primary-accent)' }}>${telemetry.total_cost_usd.toFixed(6)}</div>
                  </div>
                </div>

                <h4>Execution Node Breakdown</h4>
                <table style={{ width: '100%', borderCollapse: 'collapse', marginTop: '14px', fontSize: '0.9rem' }}>
                  <thead>
                    <tr style={{ borderBottom: '1px solid var(--glass-border)', textAlign: 'left' }}>
                      <th style={{ padding: '12px' }}>Node Name</th>
                      <th style={{ padding: '12px' }}>Model</th>
                      <th style={{ padding: '12px' }}>Prompt Tokens</th>
                      <th style={{ padding: '12px' }}>Completion Tokens</th>
                      <th style={{ padding: '12px' }}>Cost (USD)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {telemetry.breakdown.map((row, idx) => (
                      <tr key={idx} style={{ borderBottom: '1px solid var(--glass-border)' }}>
                        <td style={{ padding: '12px' }}><code>{row.node_name}</code></td>
                        <td style={{ padding: '12px' }}>{row.model_name}</td>
                        <td style={{ padding: '12px' }}>{row.prompt_tokens}</td>
                        <td style={{ padding: '12px' }}>{row.completion_tokens}</td>
                        <td style={{ padding: '12px', color: 'var(--primary-accent)' }}>${row.cost_usd.toFixed(6)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>No telemetry data available for the active run.</p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
