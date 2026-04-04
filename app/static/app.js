const rowsEl = document.getElementById('rows');
const metricsEl = document.getElementById('metrics');
const statusEl = document.getElementById('status');
const competitionEl = document.getElementById('competition');
const refreshBtn = document.getElementById('refreshBtn');

async function loadPredictions() {
  const competition = competitionEl.value;
  statusEl.textContent = `Loading ${competition} predictions...`;

  try {
    const response = await fetch(`/api/predictions?competition=${competition}`);
    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || 'Unexpected API error');
    }

    const data = await response.json();
    renderMetrics(data.model_metrics, data.generated_at, data.competition);
    renderRows(data.predictions || []);
    statusEl.textContent = `Updated ${new Date(data.generated_at).toLocaleString()}`;
  } catch (error) {
    rowsEl.innerHTML = '';
    metricsEl.innerHTML = '';
    statusEl.textContent = `Error: ${error.message}`;
  }
}

function renderMetrics(metrics, generatedAt, competition) {
  metricsEl.innerHTML = `
    <article class="card">
      <strong>${competition}</strong>
      <span>Generated: ${new Date(generatedAt).toLocaleString()}</span>
    </article>
    <article class="card">
      <strong>Log loss</strong>
      <span>${Number(metrics.log_loss || 0).toFixed(4)}</span>
    </article>
    <article class="card">
      <strong>Brier score</strong>
      <span>${Number(metrics.brier_score || 0).toFixed(4)}</span>
    </article>
    <article class="card">
      <strong>Rows</strong>
      <span>${Math.round(metrics.train_rows || 0)} train / ${Math.round(metrics.test_rows || 0)} test</span>
    </article>
  `;
}

function renderRows(predictions) {
  if (!predictions.length) {
    rowsEl.innerHTML = '<tr><td colspan="4">No upcoming fixtures found.</td></tr>';
    return;
  }

  rowsEl.innerHTML = predictions.map(item => `
    <tr>
      <td>${new Date(item.utc_date).toLocaleString()}</td>
      <td>
        <div class="match">${item.home_team} vs ${item.away_team}</div>
        <div class="sub">Market: ${item.market}</div>
      </td>
      <td>${(item.probability * 100).toFixed(1)}%</td>
      <td><span class="pill ${item.confidence_label.toLowerCase()}">${item.confidence_label}</span></td>
    </tr>
  `).join('');
}

refreshBtn.addEventListener('click', loadPredictions);
competitionEl.addEventListener('change', loadPredictions);
setInterval(loadPredictions, 30000);
loadPredictions();
