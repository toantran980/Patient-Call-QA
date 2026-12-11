const state = {
  calls: [],
  selectedCallId: null,
  transcriptRequest: 0,
};

const byId = (id) => document.getElementById(id);

async function getJson(path) {
  const response = await fetch(path);
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json();
}

function escapeHtml(value) {
  const element = document.createElement("span");
  element.textContent = value;
  return element.innerHTML;
}

async function loadHealth() {
  try {
    const health = await getJson("/api/health");
    byId("health").textContent =
      `${health.call_count} calls · ${health.ogg_count} OGG · ${health.mp3_count} MP3`;
    byId("callCount").textContent = health.call_count;
    byId("oggCount").textContent = health.ogg_count;
    byId("callBadge").textContent = health.call_count;
    byId("sidebarHealth").textContent =
      `${health.call_count} calls available`;
  } catch (error) {
    byId("sidebarHealth").textContent = "Data unavailable";
  }
}

async function loadCalls() {
  const calls = await getJson("/api/calls");
  state.calls = calls;
  renderCalls();
}

function renderCalls() {
  const query = byId("callSearch").value.trim().toLowerCase();
  const calls = state.calls.filter((call) =>
    call.call_id.toLowerCase().includes(query)
  );
  const list = byId("callList");
  list.replaceChildren();

  if (!calls.length) {
    list.innerHTML = '<div class="empty-state">No matching calls found.</div>';
    if (state.selectedCallId) {
      state.selectedCallId = null;
      state.transcriptRequest += 1;
      byId("selectedCallTitle").textContent = "Select a call";
      byId("transcriptStatus").textContent = "Waiting";
      byId("transcriptStatus").classList.remove("available");
      byId("transcript").innerHTML =
        '<div class="empty-state large"><strong>No call selected</strong><p>Choose a call from the list to view its transcript.</p></div>';
    }
    return;
  }

  calls.forEach((call) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "call-button";
    button.dataset.callId = call.call_id;
    button.innerHTML = `
      <strong>${escapeHtml(call.call_id)}</strong>
      <small>${formatDate(call.recorded_at)}</small>
      <small>${formatDuration(call.duration_seconds)}</small>
      <span>${call.transcript_exists ? "Transcript available" : "Transcript missing"}</span>
    `;
    button.addEventListener("click", () => selectCall(call.call_id));
    list.appendChild(button);
  });

  if (!state.selectedCallId) {
    selectCall(calls[0].call_id);
  } else if (!calls.some((call) => call.call_id === state.selectedCallId)) {
    selectCall(calls[0].call_id);
  }
}

function formatDate(value) {
  if (!value) return "Timestamp unavailable";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "Timestamp unavailable";
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(date);
}

function formatDuration(seconds) {
  if (!Number.isFinite(seconds) || seconds < 0) return "Duration unavailable";
  const totalSeconds = Math.round(seconds);
  const minutes = Math.floor(totalSeconds / 60);
  const remainder = totalSeconds % 60;
  return `${minutes}:${String(remainder).padStart(2, "0")} min`;
}

async function selectCall(callId) {
  const requestId = ++state.transcriptRequest;
  state.selectedCallId = callId;
  document.querySelectorAll(".call-button").forEach((button) => {
    button.classList.toggle("selected", button.dataset.callId === callId);
  });

  byId("selectedCallTitle").textContent = callId;
  const call = state.calls.find((item) => item.call_id === callId);
  byId("transcriptStatus").textContent =
    call?.transcript_exists ? "Transcript available" : "Transcript missing";
  byId("transcriptStatus").classList.toggle(
    "available",
    Boolean(call?.transcript_exists)
  );

  const box = byId("transcript");
  box.textContent = "Loading transcript…";

  try {
    const result = await getJson(`/api/calls/${encodeURIComponent(callId)}/transcript`);
    if (requestId !== state.transcriptRequest) return;
    box.replaceChildren();

    if (!result.text) {
      box.innerHTML =
        '<div class="empty-state">No transcript text is available for this call.</div>';
      return;
    }

    result.text.split("\n").forEach((line) => {
      const match = line.match(/^(?:\[\d+(?:\.\d+)?s\]\s*)?(Patient|Receptionist):\s*(.*)$/);
      if (!match) return;

      const message = document.createElement("div");
      message.className = `message ${match[1].toLowerCase()}`;
      message.innerHTML = `<b>${escapeHtml(match[1])}</b>${escapeHtml(match[2])}`;
      box.appendChild(message);
    });
  } catch (error) {
    if (requestId !== state.transcriptRequest) return;
    box.textContent = "Transcript could not be loaded. Refresh and try again.";
  }
}

async function loadReports() {
  const reports = await getJson("/api/reports");
  byId("reportCount").textContent = reports.length;

  const latest = await getJson("/api/reports/latest");
  const box = byId("latestReport");
  box.replaceChildren();

  if (!latest.summary) {
    box.textContent = "No evaluation report available.";
    return;
  }

  const score = document.createElement("div");
  score.className = "score-card";
  score.innerHTML = `<span>Overall score</span><strong>${latest.overall_score ?? "--"} / 10</strong>`;

  const summary = document.createElement("p");
  summary.className = "report-summary";
  summary.textContent = latest.summary;

  const heading = document.createElement("h3");
  heading.textContent = "Candidate findings";
  const list = document.createElement("ul");
  (latest.bugs || []).forEach((bug) => {
    const item = document.createElement("li");
    item.innerHTML = `<strong>${escapeHtml(bug.severity)}</strong>${escapeHtml(bug.description)}`;
    list.appendChild(item);
  });

  box.append(score, summary, heading, list);
}

async function refresh() {
  await Promise.all([loadHealth(), loadCalls(), loadReports()]);
}

byId("refreshCalls").addEventListener("click", refresh);
byId("callSearch").addEventListener("input", renderCalls);
refresh();
