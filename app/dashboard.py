DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Patient Registration Dashboard</title>
<style>
  :root {
    --bg: #0b0d12;
    --card: #12151c;
    --border: #232733;
    --text: #e6e9ef;
    --muted: #8b93a3;
    --accent: #4f8cff;
    --accent-soft: rgba(79,140,255,0.12);
    --green: #35d07f;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg);
    color: var(--text);
    padding: 2rem 1.5rem;
  }
  .wrap { max-width: 1100px; margin: 0 auto; }
  h1 { font-size: 1.5rem; margin: 0 0 0.25rem; }
  .sub { color: var(--muted); font-size: 0.9rem; margin-bottom: 1.5rem; }
  .toolbar {
    display: flex; gap: 0.75rem; margin-bottom: 1.25rem; flex-wrap: wrap;
    align-items: center;
  }
  input[type="text"] {
    background: var(--card); border: 1px solid var(--border); color: var(--text);
    padding: 0.55rem 0.8rem; border-radius: 8px; font-size: 0.9rem; min-width: 200px;
  }
  button {
    background: var(--accent); color: white; border: none; padding: 0.55rem 1rem;
    border-radius: 8px; font-size: 0.9rem; cursor: pointer; font-weight: 600;
  }
  button:hover { opacity: 0.9; }
  button.secondary { background: var(--card); border: 1px solid var(--border); color: var(--text); }
  .stat {
    background: var(--card); border: 1px solid var(--border); border-radius: 10px;
    padding: 0.9rem 1.2rem; display: inline-block; margin-right: 0.75rem;
  }
  .stat .num { font-size: 1.4rem; font-weight: 700; }
  .stat .label { font-size: 0.75rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }
  table { width: 100%; border-collapse: collapse; margin-top: 1rem; }
  th {
    text-align: left; font-size: 0.75rem; color: var(--muted); text-transform: uppercase;
    letter-spacing: 0.04em; padding: 0.6rem 0.8rem; border-bottom: 1px solid var(--border);
  }
  td {
    padding: 0.7rem 0.8rem; border-bottom: 1px solid var(--border); font-size: 0.88rem;
  }
  tr:hover td { background: rgba(255,255,255,0.02); }
  .badge {
    display: inline-block; font-size: 0.72rem; padding: 0.15rem 0.5rem; border-radius: 999px;
    background: var(--accent-soft); color: var(--accent); font-weight: 600;
  }
  .empty { text-align: center; padding: 3rem; color: var(--muted); }
  .loading { text-align: center; padding: 3rem; color: var(--muted); }
  .id-cell { font-family: monospace; font-size: 0.78rem; color: var(--muted); }
  .refresh-note { font-size: 0.78rem; color: var(--muted); margin-top: 1rem; }
</style>
</head>
<body>
<div class="wrap">
  <h1>Patient Registration Dashboard</h1>
  <div class="sub">Live view of patients registered via the voice agent and REST API</div>

  <div style="margin-bottom: 1.25rem;">
    <div class="stat"><div class="num" id="stat-total">-</div><div class="label">Total Patients</div></div>
  </div>

  <div class="toolbar">
    <input type="text" id="filter-last-name" placeholder="Filter by last name...">
    <button onclick="loadPatients()">Search</button>
    <button class="secondary" onclick="clearFilter()">Clear</button>
    <button class="secondary" onclick="loadPatients()" style="margin-left:auto;">Refresh</button>
  </div>

  <div id="content"><div class="loading">Loading patients...</div></div>
  <div class="refresh-note">Data reflects the live SQLite database via GET /patients</div>
</div>

<script>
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

    let rows = patients.map(p => `
      <tr>
        <td>${escapeHtml(p.first_name)} ${escapeHtml(p.last_name)}</td>
        <td>${escapeHtml(p.date_of_birth || '')}</td>
        <td>${escapeHtml(p.sex || '')}</td>
        <td>${formatPhone(p.phone_number)}</td>
        <td>${escapeHtml(p.city || '')}, ${escapeHtml(p.state || '')} ${escapeHtml(p.zip_code || '')}</td>
        <td>${p.email ? escapeHtml(p.email) : '<span style="color:var(--muted)">-</span>'}</td>
        <td><span class="badge">${escapeHtml(p.preferred_language || 'English')}</span></td>
        <td class="id-cell">${p.patient_id.slice(0, 8)}...</td>
      </tr>
    `).join('');

    content.innerHTML = `
      <table>
        <thead>
          <tr>
            <th>Name</th><th>DOB</th><th>Sex</th><th>Phone</th>
            <th>Location</th><th>Email</th><th>Language</th><th>Patient ID</th>
          </tr>
        </thead>
        <tbody>${rows}</tbody>
      </table>
    `;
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

document.getElementById('filter-last-name').addEventListener('keypress', (e) => {
  if (e.key === 'Enter') loadPatients();
});

loadPatients();
</script>
</body>
</html>
"""
