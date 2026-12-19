
// ---------- Helpers ----------

function showMessage(element, text, isError = false) {
    element.textContent = text;
    element.classList.remove("hidden");
    element.classList.toggle("error", isError);
}

function hideMessage(element) {
    element.textContent = "";
    element.classList.add("hidden");
}

function badgeClass(status) {
    const known = ["Analysed", "Pending Outcome", "Completed"];

    if (!known.includes(status)) return "badge-unknown";

    return "badge-" + status.toLowerCase().replace(/\s+/g, "-");
}

function sortByDateDesc(list) {
    return [...list].sort((a, b) =>
        String(b.date || "").localeCompare(String(a.date || ""))
    );
}


// ---------- Map backend data to dashboard data ----------

function formatDecision(item) {
    const outcome = item.actual_outcome || item.outcome || "";

    return {
        id: item.id,
        title: item.title || item.decision_text || item.decision || "Untitled decision",
        date: item.date || item.decision_date || "Unknown",
        status: item.status || (outcome.trim() ? "Completed" : "Pending Outcome"),
        outcome: outcome,
        context: item.context || "",
        risks: Array.isArray(item.risks) ? item.risks : [],
        lessons: item.lessons_learned || "",
        regret: item.regret_score
    };
}


// ---------- Create decision card ----------

function createDecisionCard(decision) {
    const card = document.createElement("div");
    card.className = "card decision-card";

    const head = document.createElement("div");
    head.className = "decision-head";

    const titleBox = document.createElement("div");

    const title = document.createElement("div");
    title.className = "decision-title";
    title.textContent = decision.title;

    const meta = document.createElement("div");
    meta.className = "decision-meta";
    meta.textContent = `Decision ID: ${decision.id} | Date: ${decision.date}`;

    titleBox.appendChild(title);
    titleBox.appendChild(meta);

    const badge = document.createElement("span");
    badge.className = "badge " + badgeClass(decision.status);
    badge.textContent = decision.status;

    head.appendChild(titleBox);
    head.appendChild(badge);

    card.appendChild(head);

    if (decision.context) {
        const context = document.createElement("p");
        context.textContent = "Context: " + decision.context;
        card.appendChild(context);
    }

    const outcome = document.createElement("div");
    outcome.className = "decision-outcome";

    outcome.textContent = decision.outcome
        ? "Actual Outcome: " + decision.outcome
        : "Actual Outcome: Not recorded yet";

    card.appendChild(outcome);

    if (decision.regret !== null && decision.regret !== undefined) {
        const regret = document.createElement("div");
        regret.className = "decision-meta";
        regret.textContent = `Regret score: ${decision.regret}/10`;
        card.appendChild(regret);
    }

    return card;
}


// ---------- Render decisions ----------

function renderDecisions(list, container) {
    container.replaceChildren();

    if (list.length === 0) {
        const message = document.createElement("p");
        message.textContent = "No decisions available.";
        container.appendChild(message);
        return;
    }

    list.forEach(decision => {
        container.appendChild(createDecisionCard(decision));
    });
}


// ---------- Update dashboard statistics ----------

function updateStats(list) {
    const withOutcomes = list.filter(
        decision => decision.outcome.trim() !== ""
    ).length;

    const risks = list.reduce(
        (sum, decision) => sum + decision.risks.length, 0
    );

    const lessons = list.filter(
        decision => decision.lessons.trim() !== ""
    ).length;

    document.getElementById("stat-total").textContent = list.length;
    document.getElementById("stat-outcomes").textContent = withOutcomes;
    document.getElementById("stat-risks").textContent = risks;
    document.getElementById("stat-lessons").textContent = lessons;
}


// ---------- Show dashboard ----------

function showDecisions(list) {
    const sorted = sortByDateDesc(list);

    renderDecisions(
        sorted.slice(0, 5),
        document.getElementById("decision-list")
    );

    renderDecisions(
        sorted,
        document.getElementById("history-list")
    );

    updateStats(list);
}


// ---------- Clear dashboard ----------

function clearDashboard() {
    document.getElementById("decision-list").replaceChildren();
    document.getElementById("history-list").replaceChildren();

    ["stat-total", "stat-outcomes", "stat-risks", "stat-lessons"]
        .forEach(id => {
            document.getElementById(id).textContent = "—";
        });
}


// ---------- Backend connection ----------

async function loadDecisions() {
    const message = document.getElementById("message");

    try {
        showMessage(message, "Loading decisions...");

        const response = await fetch(`${API_URL}/decisions`);

        if (!response.ok) {
            throw new Error("Failed to fetch decisions.");
        }

        const data = await response.json();

        if (!data.success || !Array.isArray(data.decisions)) {
            throw new Error("Invalid response from backend.");
        }

        const decisions = data.decisions.map(formatDecision);

        showDecisions(decisions);

        if (decisions.length === 0) {
            showMessage(
                message,
                "No decisions yet. Analyse your first business decision!"
            );
        } else {
            hideMessage(message);
        }

    } catch (error) {
        console.error("Dashboard error:", error);

        clearDashboard();

        showMessage(
            message,
            "Unable to load decisions. Please check whether the backend is running.",
            true
        );
    }
}


// ---------- Navigation ----------

function setupNavigation() {
    const links = document.querySelectorAll(".nav-link[data-view]");

    const views = {
        overview: document.getElementById("overview-view"),
        history: document.getElementById("history-view")
    };

    links.forEach(link => {
        link.addEventListener("click", function(event) {
            event.preventDefault();

            const selected = link.dataset.view;

            Object.keys(views).forEach(name => {
                views[name].classList.toggle(
                    "hidden",
                    name !== selected
                );
            });

            links.forEach(item => {
                item.classList.toggle("active", item === link);
            });
        });
    });
}


// ---------- Start ----------

setupNavigation();
clearDashboard();
loadDecisions();
