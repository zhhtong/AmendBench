const v1 = document.querySelector('#v1');
const v2 = document.querySelector('#v2');
const jurisdiction = document.querySelector('#jurisdiction');
const studyPhase = document.querySelector('#study-phase');
const asOfDate = document.querySelector('#as-of-date');
const status = document.querySelector('#status');
const findings = document.querySelector('#findings');
const reviewInbox = document.querySelector('#review-inbox');
const workPackages = document.querySelector('#work-packages');
const download = document.querySelector('#download');
let currentRun;

document.querySelector('#demo').onclick = () => {
  v1.value = 'Inclusion: ECOG performance status 0-1.\nVisit schedule: baseline and Week 8.';
  v2.value = 'Inclusion: ECOG performance status 0-2.\nVisit schedule: baseline, Week 4, and Week 8 blood collection.';
  jurisdiction.value = 'global_demo'; studyPhase.value = 'phase_2';
};

document.querySelector('#assess').onclick = async () => {
  status.textContent = 'Assessing version changes against controlled rules…';
  const contextProvided = jurisdiction.value.trim() || studyPhase.value.trim() || asOfDate.value;
  if (contextProvided && (!jurisdiction.value.trim() || !studyPhase.value.trim())) { status.textContent = 'Provide both jurisdiction and study phase, or leave study context blank.'; return; }
  const study_context = contextProvided ? {jurisdiction: jurisdiction.value.trim(), study_phase: studyPhase.value.trim(), ...(asOfDate.value && {as_of_date: asOfDate.value})} : undefined;
  const response = await fetch('/api/assess', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({v1: v1.value, v2: v2.value, ...(study_context && {study_context})})});
  const body = await response.json();
  if (!response.ok) { status.textContent = body.error; return; }
  currentRun = body; download.href = `/api/runs/${body.id}/report`; download.hidden = false; status.textContent = `${body.findings.length} reviewable finding(s), ${body.escalations.length} escalation(s).`; render();
};

function render() {
  const changes = currentRun.impact_graph.changes;
  const edges = currentRun.impact_graph.edges;
  const escalationCards = currentRun.escalations.map(escalation => `<article class="change-card"><div class="change-header"><div><span class="risk-score">Escalation</span><h3>${escapeHtml(escalation.category.replace('_', ' '))}</h3></div><strong>Human review required</strong></div><dl><dt>Reason</dt><dd>${escapeHtml(escalation.reason)}</dd><dt>Owner</dt><dd>${escapeHtml(escalation.owner_role)}</dd><dt>Prior protocol state</dt><dd>${escapeHtml(escalation.prior_excerpt)}</dd><dt>Current protocol state</dt><dd>${escapeHtml(escalation.current_excerpt)}</dd></dl><button onclick="setEscalationDisposition('${escalation.id}', 'confirmed')">Confirm</button><button onclick="setEscalationDisposition('${escalation.id}', 'rejected')">Reject</button><p>Disposition: ${escapeHtml(escalation.disposition)}</p></article>`).join('');
  reviewInbox.innerHTML = (changes.length || escalationCards) ? `<h2>Reviewer inbox</h2>${escalationCards}${changes.map(change => {
    const changeEdges = edges.filter(edge => edge.change_id === change.id);
    return `<article class="change-card"><div class="change-header"><div><span class="risk-score">Risk ${change.risk_score}/100</span><h3>${escapeHtml(change.category.replace('_', ' '))}</h3></div><strong>${change.requires_human_review ? 'Human review required' : 'Review optional'}</strong></div><dl><dt>Prior protocol state</dt><dd>${escapeHtml(change.prior_excerpt)}</dd><dt>Current protocol state</dt><dd>${escapeHtml(change.current_excerpt)}</dd><dt>Why this was routed</dt><dd>${change.risk_reasons.map(escapeHtml).join('<br>')}</dd></dl><table><thead><tr><th>Artefact</th><th>Owner</th><th>Action</th><th>Rule</th></tr></thead><tbody>${changeEdges.map(edge => `<tr><td>${escapeHtml(edge.artefact)}</td><td>${escapeHtml(edge.owner_role)}</td><td>${escapeHtml(edge.required_action)}</td><td>${escapeHtml(edge.evidence_rule_id)}</td></tr>`).join('')}</tbody></table></article>`;
  }).join('')}` : '<p>No controlled-rule work packages. This is not a compliance clearance.</p>';
  findings.innerHTML = currentRun.findings.map(f => `<article class="finding ${escapeHtml(f.risk)}"><div><span>${escapeHtml(f.risk)} risk</span><h2>${escapeHtml(f.category.replace('_', ' '))}</h2><p>Impacts: ${f.impacts.map(escapeHtml).join(', ')}</p><ul>${f.evidence.map(e => `<li><strong>${escapeHtml(e.source_type)} / ${escapeHtml(e.relationship)}</strong> — ${escapeHtml(e.excerpt)}<br><small>${escapeHtml(e.source_id)} · ${escapeHtml(e.authority)} · v${escapeHtml(e.version)} · applicability ${e.applicability_score}</small></li>`).join('')}</ul></div><div><strong>${f.requires_human_review ? 'Human review required' : 'Review optional'}</strong><button onclick="setDisposition('${f.id}', 'confirmed')">Confirm</button><button onclick="setDisposition('${f.id}', 'rejected')">Reject</button><p>Disposition: ${escapeHtml(f.disposition)}</p></div></article>`).join('') || '';
  const reviewItems = [...currentRun.findings, ...currentRun.escalations];
  const readyToDispatch = reviewItems.every(item => item.disposition !== 'pending');
  workPackages.innerHTML = edges.length ? `<h2>Downstream delivery</h2><p>Target: local Jira demo adapter. Delivery is enabled only after every review item is dispositioned.</p><button onclick="dispatchWorkItems()" ${readyToDispatch ? '' : 'disabled'}>Create downstream work items</button>` : '';
}

function escapeHtml(value) {
  return String(value).replace(/[&<>'"]/g, character => ({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[character]));
}

async function setDisposition(findingId, disposition) {
  await fetch(`/api/runs/${currentRun.id}/findings/${findingId}`, {method: 'PATCH', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({disposition})});
  const response = await fetch(`/api/runs/${currentRun.id}`); currentRun = await response.json(); render();
}

async function setEscalationDisposition(escalationId, disposition) {
  await fetch(`/api/runs/${currentRun.id}/escalations/${escalationId}`, {method: 'PATCH', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({disposition})});
  const response = await fetch(`/api/runs/${currentRun.id}`); currentRun = await response.json(); render();
}

async function dispatchWorkItems() {
  const response = await fetch(`/api/runs/${currentRun.id}/dispatch`, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: '{}'});
  const body = await response.json();
  status.textContent = response.ok ? `Delivery complete: ${body.created_count} created, ${body.existing_count} already present.` : body.error;
  if (response.ok) { const runResponse = await fetch(`/api/runs/${currentRun.id}`); currentRun = await runResponse.json(); render(); }
}
