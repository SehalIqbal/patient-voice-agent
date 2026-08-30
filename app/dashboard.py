DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Sunrise Family Clinic — Patient Registration Dashboard</title>
<style>
  :root {
    --bg: #f4f6f9;
    --card: #ffffff;
    --border: #e3e7ed;
    --text: #1a2332;
    --muted: #6b7688;
    --accent: #2563eb;
    --accent-dark: #1d4ed8;
    --accent-soft: #eaf1ff;
    --green: #16a34a;
    --green-soft: #ecfdf3;
    --amber: #d97706;
    --amber-soft: #fffbeb;
    --header-grad-1: #0f2744;
    --header-grad-2: #2563eb;
    --shadow: 0 1px 3px rgba(16,24,40,0.06), 0 1px 2px rgba(16,24,40,0.04);
    --shadow-lg: 0 4px 16px rgba(16,24,40,0.08), 0 2px 6px rgba(16,24,40,0.05);
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg);
    color: var(--text);
    display: flex;
    flex-direction: column;
    min-height: 100vh;
  }

  .challenge-banner {
    background: #0a1a2e; color: #9db4d1; font-size: 0.78rem; text-align: center;
    padding: 0.5rem 1rem; letter-spacing: 0.02em;
  }
  .challenge-banner strong { color: #cfe0f5; }

  header.top {
    background: linear-gradient(120deg, var(--header-grad-1), var(--header-grad-2));
    color: white;
    padding: 2rem 2rem 2.25rem;
  }
  .brand-row { display: flex; align-items: center; gap: 0.85rem; max-width: 1200px; margin: 0 auto; }
  .brand-icon {
    width: 46px; height: 46px; border-radius: 12px; background: rgba(255,255,255,0.15);
    display: flex; align-items: center; justify-content: center; font-size: 1.4rem; flex-shrink: 0;
  }
  .brand-text h1 { font-size: 1.55rem; margin: 0; font-weight: 800; letter-spacing: -0.01em; }
  .brand-text .tagline { font-size: 0.88rem; opacity: 0.85; margin-top: 0.2rem; }

  main { flex: 1; padding: 2rem; }
  .wrap { max-width: 1200px; margin: 0 auto; }

  /* Call CTA section */
  .call-section {
    display: grid; grid-template-columns: 1.1fr 1fr; gap: 1.25rem; margin-bottom: 2rem;
  }
  @media (max-width: 860px) { .call-section { grid-template-columns: 1fr; } }

  .call-card {
    background: var(--card); border: 1px solid var(--border); border-radius: 14px;
    padding: 1.75rem; box-shadow: var(--shadow-lg);
  }
  .call-card h3 { margin: 0 0 0.4rem; font-size: 1.05rem; font-weight: 700; }
  .call-card p { margin: 0 0 1.1rem; color: var(--muted); font-size: 0.88rem; line-height: 1.5; }

  .phone-cta {
    display: flex; align-items: center; gap: 0.9rem; background: var(--accent-soft);
    border: 1px solid #cfe0ff; border-radius: 12px; padding: 1rem 1.25rem;
  }
  .phone-cta .icon { font-size: 1.6rem; }
  .phone-cta .num { font-size: 1.3rem; font-weight: 800; color: var(--accent-dark); letter-spacing: 0.01em; }
  .phone-cta .label { font-size: 0.75rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; font-weight: 600; }
  .phone-cta a.call-link { text-decoration: none; }

  .widget-status {
    display: flex; align-items: center; gap: 0.5rem; font-size: 0.82rem; color: var(--muted);
    margin-top: 0.9rem;
  }
  .dot { width: 8px; height: 8px; border-radius: 50%; background: var(--muted); flex-shrink: 0; }
  .dot.active { background: var(--green); box-shadow: 0 0 0 3px var(--green-soft); }
  .dot.connecting { background: var(--amber); box-shadow: 0 0 0 3px var(--amber-soft); }

  #call-btn {
    width: 100%; padding: 0.85rem 1rem; border-radius: 10px; border: none;
    font-size: 0.95rem; font-weight: 700; cursor: pointer; margin-top: 1.1rem;
    background: var(--accent); color: white; transition: background 0.15s;
    display: flex; align-items: center; justify-content: center; gap: 0.5rem;
  }
  #call-btn:hover { background: var(--accent-dark); }
  #call-btn.active { background: #dc2626; }
  #call-btn.active:hover { background: #b91c1c; }
  #call-btn:disabled { opacity: 0.6; cursor: not-allowed; }

  .fallback-note { font-size: 0.78rem; color: var(--muted); margin-top: 0.8rem; text-align: center; }

  /* Dashboard section */
  .page-title { display: flex; align-items: baseline; justify-content: space-between; margin-bottom: 1.25rem; flex-wrap: wrap; gap: 0.5rem; }
  .page-title h2 { font-size: 1.15rem; margin: 0; font-weight: 700; }
  .page-title .sub { color: var(--muted); font-size: 0.85rem; }

  .stats-row { display: flex; gap: 1rem; margin-bottom: 1.25rem; flex-wrap: wrap; }
  .stat-card {
    background: var(--card); border: 1px solid var(--border); border-radius: 12px;
    padding: 1.1rem 1.5rem; box-shadow: var(--shadow); min-width: 160px;
    border-left: 3px solid var(--accent);
  }
  .stat-card .num { font-size: 1.75rem; font-weight: 800; color: var(--accent-dark); line-height: 1; }
  .stat-card .label { font-size: 0.75rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.05em; margin-top: 0.4rem; font-weight: 600; }

  .toolbar {
    background: var(--card); border: 1px solid var(--border); border-radius: 12px;
    padding: 1rem 1.25rem; margin-bottom: 1.25rem; box-shadow: var(--shadow);
    display: flex; gap: 0.75rem; flex-wrap: wrap; align-items: center;
  }
  input[type="text"] {
    background: var(--bg); border: 1px solid var(--border); color: var(--text);
    padding: 0.6rem 0.9rem; border-radius: 8px; font-size: 0.9rem; min-width: 220px;
    outline: none; transition: border-color 0.15s;
  }
  input[type="text"]:focus { border-color: var(--accent); }
  button.tb {
    background: var(--accent); color: white; border: none; padding: 0.6rem 1.1rem;
    border-radius: 8px; font-size: 0.88rem; cursor: pointer; font-weight: 600;
    transition: background 0.15s;
  }
  button.tb:hover { background: var(--accent-dark); }
  button.secondary { background: var(--bg); border: 1px solid var(--border); color: var(--text); }
  button.secondary:hover { background: #eceff3; }

  .table-card {
    background: var(--card); border: 1px solid var(--border); border-radius: 12px;
    box-shadow: var(--shadow); overflow: hidden;
  }
  table { width: 100%; border-collapse: collapse; }
  th {
    text-align: left; font-size: 0.72rem; color: var(--muted); text-transform: uppercase;
    letter-spacing: 0.05em; padding: 0.85rem 1.1rem; background: #fafbfc;
    border-bottom: 1px solid var(--border); font-weight: 700;
  }
  td { padding: 0.9rem 1.1rem; border-bottom: 1px solid var(--border); font-size: 0.88rem; }
  tr:last-child td { border-bottom: none; }
  tr:hover td { background: #fafbfc; }
  .name-cell { font-weight: 600; }
  .badge {
    display: inline-block; font-size: 0.72rem; padding: 0.2rem 0.6rem; border-radius: 999px;
    background: var(--accent-soft); color: var(--accent-dark); font-weight: 600;
  }
  .id-cell { font-family: "SF Mono", Consolas, monospace; font-size: 0.76rem; color: var(--muted); }
  .empty, .loading { text-align: center; padding: 3.5rem 1rem; color: var(--muted); font-size: 0.95rem; }
  .refresh-note { font-size: 0.78rem; color: var(--muted); margin-top: 1rem; text-align: center; }

  .patient-row:hover td { background: var(--accent-soft) !important; }

  .modal-overlay {
    display: none; position: fixed; inset: 0; background: rgba(15,20,30,0.55);
    z-index: 1000; align-items: center; justify-content: center; padding: 1.5rem;
  }
  .modal-overlay.open { display: flex; }
  .modal-box {
    background: var(--card); border-radius: 14px; max-width: 640px; width: 100%;
    max-height: 85vh; overflow-y: auto; box-shadow: 0 20px 60px rgba(0,0,0,0.3);
  }
  .modal-header {
    display: flex; justify-content: space-between; align-items: flex-start;
    padding: 1.5rem 1.5rem 1rem; border-bottom: 1px solid var(--border);
    position: sticky; top: 0; background: var(--card); border-radius: 14px 14px 0 0;
  }
  .modal-header h3 { margin: 0; font-size: 1.15rem; font-weight: 800; }
  .modal-subtitle { font-size: 0.78rem; color: var(--muted); font-family: monospace; margin-top: 0.25rem; }
  .modal-close {
    background: var(--bg); border: none; width: 32px; height: 32px; border-radius: 8px;
    font-size: 1.3rem; line-height: 1; cursor: pointer; color: var(--muted); flex-shrink: 0;
  }
  .modal-close:hover { background: #eceff3; color: var(--text); }
  .modal-body { padding: 1.5rem; }

  .detail-grid {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 0.9rem 1.5rem; margin-bottom: 1.25rem;
  }
  .detail-label {
    display: block; font-size: 0.68rem; color: var(--muted); text-transform: uppercase;
    letter-spacing: 0.05em; font-weight: 700; margin-bottom: 0.2rem;
  }
  .detail-value { display: block; font-size: 0.88rem; color: var(--text); }
  .transcript-block { border-top: 1px solid var(--border); padding-top: 1rem; }
  .transcript-text {
    background: var(--bg); border: 1px solid var(--border); border-radius: 8px;
    padding: 0.9rem 1rem; font-family: "SF Mono", Consolas, monospace; font-size: 0.8rem;
    line-height: 1.6; white-space: pre-wrap; margin-top: 0.5rem; max-height: 260px;
    overflow-y: auto; color: var(--text);
  }
  .no-transcript {
    font-size: 0.82rem; color: var(--muted); font-style: italic; margin-top: 0.5rem;
  }

  footer.bottom {
    background: var(--header-grad-1); color: rgba(255,255,255,0.85);
    padding: 1.5rem 2rem; margin-top: auto; font-size: 0.85rem;
  }
  .footer-wrap {
    max-width: 1200px; margin: 0 auto; display: flex; justify-content: space-between;
    align-items: center; flex-wrap: wrap; gap: 0.5rem;
  }
  .footer-wrap a { color: white; text-decoration: none; opacity: 0.9; }
  .footer-wrap a:hover { text-decoration: underline; }
  .footer-links { display: flex; gap: 1.25rem; flex-wrap: wrap; }

  @media (max-width: 640px) {
    header.top, main, footer.bottom { padding-left: 1rem; padding-right: 1rem; }
    table { display: block; overflow-x: auto; white-space: nowrap; }
  }

  /* Hide Vapi's own default floating call button — our custom "Start Voice
     Call" button drives the same underlying instance via .start()/.stop(),
     so their injected button would be redundant and confusing. */
  .vapi-btn { display: none !important; }
</style>
</head>
<body>

<div class="challenge-banner">
  Voice AI Patient Registration System &mdash; Telephony (Vapi) + FastAPI + REST API + Live Dashboard
</div>

<header class="top">
  <div class="brand-row">
    <div class="brand-icon">&#9877;</div>
    <div class="brand-text">
      <h1>Sunrise Family Clinic</h1>
      <div class="tagline">Voice AI Patient Registration System</div>
    </div>
  </div>
</header>

<main>
  <div class="wrap">

    <div class="call-section">
      <div class="call-card">
        <h3>&#128222; Call to Register</h3>
        <p>Dial the number below from any phone to speak with our registration agent. The agent will collect your information conversationally and confirm everything before saving.</p>
        <div class="phone-cta">
          <div class="icon">&#128241;</div>
          <div>
            <div class="label">Registration Line</div>
            <a class="call-link" href="tel:+19132259757"><div class="num">+1 (913) 225-9757</div></a>
          </div>
        </div>
      </div>

      <div class="call-card">
        <h3>&#127908; Talk to the Agent Right Here</h3>
        <p>Prefer not to dial? Click below to start a voice conversation with the same registration agent directly in your browser &mdash; no phone required.</p>
        <button id="call-btn" onclick="toggleCall()">Start Voice Call</button>
        <div class="widget-status">
          <div class="dot" id="status-dot"></div>
          <span id="status-text">Not connected</span>
        </div>
        <div class="fallback-note">Uses your microphone. Works as a fallback if the phone line is unreachable from your network.</div>
      </div>
    </div>

    <div class="page-title">
      <div>
        <h2>Patient Dashboard</h2>
        <div class="sub">Live view of patients registered via the voice agent and REST API</div>
      </div>
    </div>

    <div class="stats-row">
      <div class="stat-card">
        <div class="num" id="stat-total">-</div>
        <div class="label">Total Patients</div>
      </div>
    </div>

    <div class="toolbar">
      <input type="text" id="filter-last-name" placeholder="Filter by last name...">
      <button class="tb" onclick="loadPatients()">Search</button>
      <button class="tb secondary" onclick="clearFilter()">Clear</button>
      <button class="tb secondary" onclick="loadPatients()" style="margin-left:auto;">&#8635; Refresh</button>
    </div>

    <div class="table-card">
      <div id="content"><div class="loading">Loading patients...</div></div>
    </div>

    <div class="refresh-note">Data reflects the live database via GET /patients &mdash; click any row for full details and call transcript</div>
  </div>
</main>

<div class="modal-overlay" id="patient-modal" onclick="if(event.target===this) closeModal()">
  <div class="modal-box">
    <div class="modal-header">
      <div>
        <h3 id="modal-name"></h3>
        <div class="modal-subtitle" id="modal-subtitle"></div>
      </div>
      <button class="modal-close" onclick="closeModal()">&times;</button>
    </div>
    <div class="modal-body">
      <div class="detail-grid" id="modal-grid"></div>
      <div class="transcript-block">
        <span class="detail-label">Call Transcript</span>
        <div id="modal-transcript"></div>
      </div>
    </div>
  </div>
</div>

<footer class="bottom">
  <div class="footer-wrap">
    <div>&copy; 2026 Sunrise Family Clinic &mdash; Built by Sehal Iqbal</div>
    <div class="footer-links">
      <a href="mailto:sehaliqbal27@gmail.com">sehaliqbal27@gmail.com</a>
      <a href="tel:+923392273743">0339-2273743</a>
    </div>
  </div>
</footer>

<script>
// ---- Patient table ----
async function loadPatients() {
  const content = document.getElementById('content');
  content.innerHTML = '<div class="loading">Loading patients...</div>';
  const lastName = document.getElementById('filter-last-name').value.trim();
  let url = '/patients';
  if (lastName) url += '?last_name=' + encodeURIComponent(lastName);

  try {
    const res = await fetch(url);
    const json = await res.json();
    const patients = json.data || [];
    document.getElementById('stat-total').textContent = patients.length;

    if (patients.length === 0) {
      content.innerHTML = '<div class="empty">No patients found.</div>';
      return;
    }

    let rows = patients.map((p, idx) => `
      <tr class="patient-row" onclick='openModal(${idx})' style="cursor:pointer;">
        <td class="name-cell">${escapeHtml(p.first_name)} ${escapeHtml(p.last_name)}</td>
        <td>${escapeHtml(p.date_of_birth || '')}</td>
        <td>${escapeHtml(p.sex || '')}</td>
        <td>${formatPhone(p.phone_number)}</td>
        <td>${escapeHtml(p.address_line_1 || '')}${p.address_line_2 ? ', ' + escapeHtml(p.address_line_2) : ''}</td>
        <td>${escapeHtml(p.city || '')}, ${escapeHtml(p.state || '')} ${escapeHtml(p.zip_code || '')}</td>
        <td>${p.email ? escapeHtml(p.email) : '<span style="color:var(--muted)">&mdash;</span>'}</td>
        <td><span class="badge">${escapeHtml(p.preferred_language || 'English')}</span></td>
        <td class="id-cell">${p.patient_id.slice(0, 8)}...</td>
      </tr>
    `).join('');

    content.innerHTML = `
      <table>
        <thead>
          <tr>
            <th>Name</th><th>DOB</th><th>Sex</th><th>Phone</th>
            <th>Address</th><th>City/State/Zip</th><th>Email</th><th>Language</th><th>Patient ID</th>
          </tr>
        </thead>
        <tbody>${rows}</tbody>
      </table>
    `;

    window.__patients = patients;
  } catch (err) {
    content.innerHTML = '<div class="empty">Failed to load patients. ' + err + '</div>';
  }
}

function clearFilter() {
  document.getElementById('filter-last-name').value = '';
  loadPatients();
}

function escapeHtml(str) {
  if (!str) return '';
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}

function formatPhone(p) {
  if (!p || p.length !== 10) return escapeHtml(p || '');
  return `(${p.slice(0,3)}) ${p.slice(3,6)}-${p.slice(6)}`;
}

function formatDate(iso) {
  if (!iso) return '—';
  try {
    const d = new Date(iso);
    return d.toLocaleString();
  } catch (e) {
    return iso;
  }
}

function toggleDetail(idx) {
  const row = document.getElementById('detail-' + idx);
  if (!row) return;
  row.style.display = row.style.display === 'none' ? 'table-row' : 'none';
}

function openModal(idx) {
  const p = window.__patients[idx];
  if (!p) return;

  document.getElementById('modal-name').textContent = `${p.first_name} ${p.last_name}`;
  document.getElementById('modal-subtitle').textContent = `Patient ID: ${p.patient_id}`;

  const fields = [
    ['Date of Birth', p.date_of_birth],
    ['Sex', p.sex],
    ['Phone', formatPhone(p.phone_number)],
    ['Email', p.email || '—'],
    ['Address', (p.address_line_1 || '') + (p.address_line_2 ? ', ' + p.address_line_2 : '')],
    ['City / State / Zip', `${p.city || ''}, ${p.state || ''} ${p.zip_code || ''}`],
    ['Preferred Language', p.preferred_language || 'English'],
    ['Insurance Provider', p.insurance_provider || '—'],
    ['Insurance Member ID', p.insurance_member_id || '—'],
    ['Emergency Contact', p.emergency_contact_name || '—'],
    ['Emergency Phone', p.emergency_contact_phone ? formatPhone(p.emergency_contact_phone) : '—'],
    ['Registered', formatDate(p.created_at)],
  ];

  document.getElementById('modal-grid').innerHTML = fields.map(([label, value]) => `
    <div>
      <span class="detail-label">${escapeHtml(label)}</span>
      <span class="detail-value">${escapeHtml(String(value))}</span>
    </div>
  `).join('');

  document.getElementById('modal-transcript').innerHTML = p.transcript
    ? `<pre class="transcript-text">${escapeHtml(p.transcript)}</pre>`
    : `<div class="no-transcript">No transcript available for this patient yet (either registered via the REST API directly, or the call webhook hasn't delivered one).</div>`;

  document.getElementById('patient-modal').classList.add('open');
  document.body.style.overflow = 'hidden';
}

function closeModal() {
  document.getElementById('patient-modal').classList.remove('open');
  document.body.style.overflow = '';
}

document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') closeModal();
});

document.getElementById('filter-last-name').addEventListener('keypress', (e) => {
  if (e.key === 'Enter') loadPatients();
});

loadPatients();

// ---- Vapi web call widget ----
const VAPI_PUBLIC_KEY = "82f7b95f-2da7-4470-90b3-1991f11c3004";
const VAPI_ASSISTANT_ID = "cb1efc91-df15-4881-915c-32fea3dc1a2c";

let vapiInstance = null;
let callActive = false;

function setStatus(state, text) {
  const dot = document.getElementById('status-dot');
  const label = document.getElementById('status-text');
  dot.className = 'dot' + (state ? ' ' + state : '');
  label.textContent = text;
}

function initVapi() {
  var g = document.createElement('script');
  var s = document.getElementsByTagName('script')[0];
  g.src = 'https://cdn.jsdelivr.net/gh/VapiAI/html-script-tag@latest/dist/assets/index.js';
  g.defer = true;
  g.async = true;
  s.parentNode.insertBefore(g, s);
  g.onload = function () {
    try {
      // Pre-create the instance on page load (not on click) so our custom
      // button can call .start() directly — this avoids Vapi's own injected
      // floating button ever needing a second click. Their default button
      // is hidden via the .vapi-btn CSS rule below; we drive the whole UI.
      vapiInstance = window.vapiSDK.run({
        apiKey: VAPI_PUBLIC_KEY,
        assistant: VAPI_ASSISTANT_ID,
        config: { position: 'bottom-right' }
      });

      const btn = document.getElementById('call-btn');

      vapiInstance.on('call-start', () => {
        callActive = true;
        btn.disabled = false;
        btn.textContent = 'End Call';
        btn.classList.add('active');
        setStatus('active', 'Connected — speak now');
      });

      vapiInstance.on('call-end', () => {
        callActive = false;
        btn.disabled = false;
        btn.textContent = 'Start Voice Call';
        btn.classList.remove('active');
        setStatus('', 'Not connected');
      });

      vapiInstance.on('error', (e) => {
        console.error('Vapi error:', e);
        callActive = false;
        btn.disabled = false;
        btn.textContent = 'Start Voice Call';
        btn.classList.remove('active');
        setStatus('', 'Connection failed — try again');
      });
    } catch (err) {
      console.error(err);
      setStatus('', 'Widget failed to load');
    }
  };
  g.onerror = function () {
    setStatus('', 'Could not load call widget');
  };
}

function toggleCall() {
  const btn = document.getElementById('call-btn');
  if (!vapiInstance) {
    setStatus('connecting', 'Still loading, try again in a moment...');
    return;
  }
  if (!callActive) {
    btn.disabled = true;
    setStatus('connecting', 'Connecting...');
    try {
      vapiInstance.start(VAPI_ASSISTANT_ID);
    } catch (err) {
      console.error(err);
      btn.disabled = false;
      setStatus('', 'Could not start call');
    }
  } else {
    vapiInstance.stop();
  }
}

// Initialize the widget as soon as the page loads, so the first click is
// instant instead of waiting on a script load.
initVapi();
</script>
</body>
</html>
"""