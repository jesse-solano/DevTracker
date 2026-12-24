const WEEKDAYS = ["dom", "lun", "mar", "mié", "jue", "vie", "sáb"];

function localISODate(date = new Date()) {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

function parseLocalDate(isoDate) {
  const [year, month, day] = isoDate.split("-").map(Number);
  return new Date(year, month - 1, day);
}

function weekdayLabel(isoDate) {
  return WEEKDAYS[parseLocalDate(isoDate).getDay()];
}

function setMessage(text, kind) {
  const node = document.getElementById("form-message");
  node.textContent = text;
  node.className = `form-message ${kind || ""}`.trim();
}

// --- Modo Toggle ---
let currentMode = "free"; // free o gamified

function setMode(button) {
  // Quitar clase activa de todos los botones
  document.querySelectorAll(".mode-btn").forEach((b) => b.classList.remove("active"));
  // Añadir clase activa al botón seleccionado
  button.classList.add("active");
  currentMode = button.dataset.mode;
  
  // Mostrar/ocultar paneles correspondiente
  document.getElementById("panel-free").style.display = currentMode === "free" ? "block" : "none";
  document.getElementById("panel-gamified").style.display = currentMode === "gamified" ? "block" : "none";
  
  // Si cambiamos a modo gamificado, cargar un nuevo desafío
  if (currentMode === "gamified") {
    loadChallenge();
  }
}

// --- Cargar Desafío ---
let currentChallengeId = null;
let selectedOptionIndex = null;

async function loadChallenge() {
  const response = await fetch("/api/challenge/random");
  if (!response.ok) {
    document.getElementById("challenge-explanation").textContent =
      "No se pudieron cargar los desafíos.";
    return;
  }
  const data = await response.json();
  const challenge = data.challenge;
  currentChallengeId = challenge.id;
  selectedOptionIndex = null;

  document.getElementById("challenge-question").textContent = challenge.question;

  const optionsDiv = document.getElementById("challenge-options");
  optionsDiv.replaceChildren();

  challenge.options.forEach((option, index) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "challenge-option";
    btn.textContent = option;
    btn.addEventListener("click", () => selectChallengeOption(index, btn));
    optionsDiv.appendChild(btn);
  });

  document.getElementById("challenge-explanation").textContent = "";
  document.getElementById("challenge-answer").disabled = false;
}

function selectChallengeOption(index, button) {
  document.querySelectorAll(".challenge-option").forEach((option) => {
    option.classList.remove("selected");
  });
  button.classList.add("selected");
  selectedOptionIndex = index;
}

async function submitChallengeAnswer() {
  const explanation = document.getElementById("challenge-explanation");
  if (selectedOptionIndex === null || currentChallengeId === null) {
    explanation.textContent = "Por favor selecciona una opción.";
    return;
  }

  explanation.textContent = "Enviando respuesta…";
  const body = new URLSearchParams({
    challenge_id: String(currentChallengeId),
    answer: String(selectedOptionIndex),
    minutes: "15",
  });

  try {
    const response = await fetch("/api/challenge/answer", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body,
    });
    const data = await response.json();
    if (!response.ok) {
      explanation.textContent = data.detail || "No se pudo procesar la respuesta.";
      return;
    }

    explanation.textContent = `${data.message} ${data.explanation}`;
    if (data.correct && data.session_id) {
      setMessage("¡Reto completado! Sesión registrada.", "ok");
      await loadStats();
      document.getElementById("challenge-answer").disabled = true;
    }
  } catch (error) {
    explanation.textContent = "Error al conectar con el servidor.";
    console.error("Error:", error);
  }
}

// --- Cargar Estadísticas ---
async function loadStats() {
  const response = await fetch("/api/stats");
  if (!response.ok) return;
  const stats = await response.json();
  
  // Actualizar racha
  document.getElementById("streak-count").textContent = stats.streak;
  const statusEl = document.getElementById("streak-status");
  const hasToday = stats.sessions.some((session) => session.date === stats.current_date);
  if (hasToday) {
    statusEl.textContent = "Hoy ya cuenta: la racha está activa.";
  } else if (stats.streak > 0) {
    statusEl.textContent = "La racha sigue viva. Registra hoy para no perderla.";
  } else {
    statusEl.textContent = "Aún no hay racha. Una sesión de hoy la inicia.";
  }
  
  // Actualizar gráfico
  renderChart(stats.weekly_minutes);
  
  // Actualizar bitácora
  renderLog(stats.sessions);
}

// --- Renderizar Gráfico ---
function renderChart(weeklyMinutes) {
  const chart = document.getElementById("week-chart");
  chart.replaceChildren();
  
  const maxMinutes = Math.max(1, ...weeklyMinutes.map((item) => item.minutes));
  
  weeklyMinutes.forEach((item) => {
    const bar = document.createElement("div");
    bar.className = "bar";
    const fill = document.createElement("div");
    fill.className = `bar-fill${item.minutes ? "" : " is-empty"}`;
    const height = 8 + Math.round((item.minutes / maxMinutes) * 110);
    fill.style.setProperty("--h", `${height}px`);
    fill.title = `${item.minutes} min`;
    const label = document.createElement("small");
    label.textContent = weekdayLabel(item.date);
    bar.append(fill, label);
    chart.append(bar);
  });
}

// --- Renderizar Bitácora ---
function renderLog(sessions) {
  const log = document.getElementById("session-log");
  log.replaceChildren();
  
  const recent = [...sessions].reverse();
  if (!recent.length) {
    const empty = document.createElement("p");
    empty.className = "empty";
    empty.textContent = "Todavía no hay sesiones registradas.";
    log.append(empty);
    return;
  }
  
  recent.forEach((session) => {
    const item = document.createElement("li");
    const time = document.createElement("time");
    time.dateTime = session.date;
    time.textContent = session.date;
    const title = document.createElement("h3");
    title.textContent = `${session.topic} · ${session.minutes} min`;
    item.append(time, title);
    if (session.notes) {
      const notes = document.createElement("p");
      notes.textContent = session.notes;
      item.append(notes);
    }
    log.append(item);
  });
}

// --- Manejo de Formulario ---
async function onSubmit(event) {
  event.preventDefault();
  
  if (currentMode === "gamified") {
    // En modo gamificado, el formulario ya fue enviado vía desafío
    setMessage("Ya completaste el desafío de hoy.", "ok");
    return;
  }
  
  const topic = document.getElementById("topic").value.trim();
  const minutes = Number(document.getElementById("minutes").value);
  const notes = document.getElementById("notes").value.trim();
  const date = document.getElementById("date").value;
  
  setMessage("Guardando…");
  
  const response = await fetch("/api/sessions", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ topic, minutes, notes, date }),
  });
  
  const payload = await response.json().catch(() => ({}));
  
  if (!response.ok) {
    setMessage(payload.detail || "No se pudo guardar la sesión.", "err");
    return;
  }
  
  document.getElementById("session-form").reset();
  document.getElementById("date").value = localISODate();
  setMessage("Sesión guardada.", "ok");
  await loadStats();
}

// Cargar datos al iniciar
document.getElementById("date").value = localISODate();
document.getElementById("session-form").addEventListener("submit", onSubmit);
loadStats().catch((error) => setMessage(error.message, "err"));

// Inicializar modo por defecto
document.querySelector("[data-mode='free']").click();