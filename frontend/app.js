const state = {
  calls: [],
  selectedCallId: null,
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
  } catch (error) {
    byId("health").textContent = "Data unavailable";
  }
}

async function loadCalls() {
  const calls = await getJson("/api/calls");
  state.calls = calls;
  const list = byId("callList");
  list.replaceChildren();

  if (!calls.length) {
    list.textContent = "No call artifacts found.";
    return;
  }

  calls.forEach((call) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "call-button";
    button.dataset.callId = call.call_id;
    button.innerHTML = `
      <strong>${escapeHtml(call.call_id)}</strong>
      <small>${call.recorded_at || "Timestamp unavailable"}</small>
      <small>${call.duration_seconds ? `${call.duration_seconds.toFixed(1)} seconds` : "Duration unavailable"}</small>
      <span>${call.audio_files.join(", ") || "No recognized audio"}</span>
    `;
    button.addEventListener("click", () => selectCall(call.call_id));
    list.appendChild(button);
  });

  if (!state.selectedCallId) {
    selectCall(calls[0].call_id);
  }
}

async function selectCall(callId) {
  state.selectedCallId = callId;
  document.querySelectorAll(".call-button").forEach((button) => {
    button.classList.toggle("selected", button.dataset.callId === callId);
  });

  byId("selectedCallTitle").textContent = callId;
  const call = state.calls.find((item) => item.call_id === callId);
  byId("transcriptStatus").textContent =
    call?.transcript_exists ? "Transcript available" : "Transcript missing";

  const result = await getJson(`/api/calls/${encodeURIComponent(callId)}/transcript`);
  const box = byId("transcript");
  box.replaceChildren();

  if (!result.text) {
    box.textContent = "No transcript text is available for this call.";
    return;
  }

  result.text.split("\n").forEach((line) => {
    const match = line.match(/^(Patient|Receptionist):\s*(.*)$/);
    if (!match) return;

    const message = document.createElement("div");
    message.className = `message ${match[1].toLowerCase()}`;
    message.innerHTML = `<b>${escapeHtml(match[1])}</b>${escapeHtml(match[2])}`;
    box.appendChild(message);
  });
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

  const heading = document.createElement("h3");
  heading.textContent = `Score ${latest.overall_score ?? "--"} / 10`;
  const summary = document.createElement("p");
  summary.textContent = latest.summary;

  const list = document.createElement("ul");
  (latest.bugs || []).forEach((bug) => {
    const item = document.createElement("li");
    item.textContent = `${bug.severity}: ${bug.description}`;
    list.appendChild(item);
  });

  box.append(heading, summary, list);
}

async function refresh() {
  await Promise.all([loadHealth(), loadCalls(), loadReports()]);
}

byId("refreshCalls").addEventListener("click", refresh);
refresh();
