/* =====================================================
   RegretLab dashboard
   -----------------------------------------------------
   EXPECTED FIELDS FROM  GET /decisions  (tell Person 3)
   Response: a JSON array. Each item should look like:
   {
     "id": 1,
     "title": "Expand to the Asian market",
     "date": "2026-11-02",             // YYYY-MM-DD
     "status": "Analysed",             // "Analysed" | "Pending Outcome" | "Completed"
     "outcome": "Revenue grew 12%",    // text, or null / "" if not recorded yet
     "risks": ["Currency risk"],       // array of strings (or a number)
     "lessons": ["Test locally first"] // array of strings (or a number)
   }
   ===================================================== */

const API_URL = "http://localhost:5000";

// While building, show sample data if the backend is off.
// Set to false for the final demo so nothing misleading appears.
const USE_SAMPLE_WHEN_OFFLINE = true;

const sampleDecisions = [
  {
    id: 1,
    title: "Expand into the Asian market",
    date: "2026-11-02",
    status: "Completed",
    outcome: "Revenue grew 12% in 6 months",
    risks: ["Currency risk", "Local competition"],
    lessons: ["Partner with a local distributor first"]
  },
  {
    id: 2,
    title: "Switch to a subscription pricing model",
    date: "2026-11-10",
    status: "Pending Outcome",
    outcome: "",
    risks: ["Customer churn", "Cash-flow dip"],
    lessons: []
  },
  {
    id: 3,
    title: "Hire 10 sales staff in one quarter",
    date: "2026-11-18",
    status: "Completed",
    outcome: "Onboarding was rushed and 4 left within a year",
    risks: ["Training overload"],
    lessons: ["Hire in smaller batches", "Plan onboarding first"]
  },
  {
    id: 4,
    title: "Outsource customer support",
    date: "2026-12-01",
    status: "Analysed",
    outcome: "",
    risks: ["Quality loss", "Data privacy", "Language gaps"],
    lessons: []
  },
  {
    id: 5,
    title: "Launch a premium product line",
    date: "2026-12-08",
    status: "Pending Outcome",
    outcome: null,
    risks: ["Brand dilution"],
    lessons: ["Survey customers before launch"]
  }
];

/* ---------- Helpers ---------- */

// Count items whether the field is an array, a number, or missing.
function countItems(value) {
  if (Array.isArray(value)) return value.length;
  if (typeof value === "number") return value;
  return 0;
}

// "Pending Outcome" -> "badge-pending-outcome"
function badgeClass(status) {
  const known = ["Analysed", "Pending Outcome", "Completed"];
  if (!known.includes(status)) return "badge-unknown";
  return "badge-" + status.toLowerCase().replace(/\s+/g, "-");
}

// Newest first.
function sortByDateDesc(list) {
  return [...list].sort((a, b) => String(b.date).localeCompare(String(a.date)));
}

function showMessage(element, text, isError) {
  element.textContent = text;
  element.classList.remove("hidden");
  element.classList.toggle("error", Boolean(isError));
}

function hideMessage(element) {
  element.textContent = "";
  element.classList.add("hidden");
}

/* ---------- Rendering ---------- */

// Build one decision card. textContent keeps user data safe.
function createDecisionCard(decision) {
  const card = document.createElement("div");
  card.className = "card decision-card";

  const head = document.createElement("div");
  head.className = "decision-head";

  const titleBox = document.createElement("div");

  const title = document.createElement("div");
  title.className = "decision-title";
  title.textContent = decision.title || "Untitled decision";

  const meta = document.createElement("div");
  meta.className = "decision-meta";
  meta.textContent = "Date: " + (decision.date || "Unknown");

  titleBox.appendChild(title);
  titleBox.appendChild(meta);

  const badge = document.createElement("span");
  badge.className = "badge " + badgeClass(decision.status);
  badge.textContent = decision.status || "Unknown";

  head.appendChild(titleBox);
  head.appendChild(badge);
  card.appendChild(head);

  if (decision.outcome) {
    const outcome = document.createElement("div");
    outcome.className = "decision-outcome";
    outcome.textContent = "Outcome: " + decision.outcome;
    card.appendChild(outcome);
  }

  return card;
}

// Draw a list of decisions inside a container.
function renderDecisions(list, container) {
  container.textContent = ""; // clear old cards
  list.forEach(function (decision) {
    container.appendChild(createDecisionCard(decision));
  });
}

// Fill the four stat cards from the data.
function updateStats(list) {
  const total = list.length;
  const withOutcomes = list.filter(function (d) {
    return d.outcome && String(d.outcome).trim() !== "";
  }).length;
  const risks = list.reduce(function (sum, d) {
    return sum + countItems(d.risks);
  }, 0);
  const lessons = list.reduce(function (sum, d) {
    return sum + countItems(d.lessons);
  }, 0);

  document.getElementById("stat-total").textContent = total;
  document.getElementById("stat-outcomes").textContent = withOutcomes;
  document.getElementById("stat-risks").textContent = risks;
  document.getElementById("stat-lessons").textContent = lessons;
}

// Show the same data in the Overview (latest 5) and History (all).
function showDecisions(list) {
  const sorted = sortByDateDesc(list);
  renderDecisions(sorted.slice(0, 5), document.getElementById("decision-list"));
  renderDecisions(sorted, document.getElementById("history-list"));
  updateStats(list);
}

// Empty everything so nothing misleading is shown.
function clearDashboard() {
  document.getElementById("decision-list").textContent = "";
  document.getElementById("history-list").textContent = "";
  ["stat-total", "stat-outcomes", "stat-risks", "stat-lessons"].forEach(function (id) {
    document.getElementById(id).textContent = "-";
  });
}

/* ---------- Backend connection ---------- */

async function loadDecisions() {
  const message = document.getElementById("message");
  const historyMessage = document.getElementById("history-message");

  try {
    const response = await fetch(API_URL + "/decisions");
    if (!response.ok) throw new Error("Bad response: " + response.status);

    const data = await response.json();

    // Empty list: friendly message
    if (!Array.isArray(data) || data.length === 0) {
      clearDashboard();
      updateStats([]);
      const text = "No decisions yet. Click New Decision to start!";
      showMessage(message, text, false);
      showMessage(historyMessage, text, false);
      return;
    }

    // Real data
    hideMessage(message);
    hideMessage(historyMessage);
    showDecisions(data);

  } catch (error) {
    console.error("Could not load decisions:", error);

    if (USE_SAMPLE_WHEN_OFFLINE) {
      const text = "Can't reach the server. Showing sample data.";
      showDecisions(sampleDecisions);
      showMessage(message, text, true);
      showMessage(historyMessage, text, true);
    } else {
      const text = "Can't reach the server. Please try again later.";
      clearDashboard();
      showMessage(message, text, true);
      showMessage(historyMessage, text, true);
    }
  }
}

/* ---------- Navigation ---------- */

function setupNavigation() {
  const links = document.querySelectorAll(".nav-link[data-view]");
  const views = {
    overview: document.getElementById("overview-view"),
    history: document.getElementById("history-view")
  };

  links.forEach(function (link) {
    link.addEventListener("click", function (event) {
      event.preventDefault();
      const selected = link.dataset.view;

      // Show only the selected view
      Object.keys(views).forEach(function (name) {
        views[name].classList.toggle("hidden", name !== selected);
      });

      // Highlight the active link
      links.forEach(function (l) {
        l.classList.toggle("active", l === link);
      });
    });
  });
  // "New Decision" is a normal link to decision.html, so it needs no code.
}

/* ---------- Start ---------- */

setupNavigation();
showDecisions(sampleDecisions); // instant first paint, replaced by real data below
loadDecisions();                // runs on every page load, so new decisions appear
