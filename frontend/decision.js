// Form elements
const decisionForm = document.getElementById("decisionForm");
const outcomeForm = document.getElementById("outcomeForm");

const loadingMessage = document.getElementById("loadingMessage");
const errorMessage = document.getElementById("errorMessage");
const outcomeMessage = document.getElementById("outcomeMessage");

// Results elements
const resultsSection = document.getElementById("resultsSection");
const historicalResults = document.getElementById("historicalResults");
const riskResults = document.getElementById("riskResults");
const recommendationResults = document.getElementById("recommendationResults");
const scenarioContainer = document.querySelector(".scenario-container");

// Remember what was already saved, so retrying after a failed analysis
// does not create a duplicate decision.
let lastSaved = { key: null, id: null };


// ---------- Helpers ----------

function createTextElement(tag, text) {
    const element = document.createElement(tag);
    element.textContent = text || "";
    return element;
}

function itemToText(item) {
    return typeof item === "string" ? item : JSON.stringify(item);
}

// Show an array as a bullet list (or an empty message)
function displayList(container, items, emptyMessage) {
    container.replaceChildren();

    if (!items || items.length === 0) {
        container.appendChild(createTextElement("p", emptyMessage));
        return;
    }

    const list = document.createElement("ul");
    items.forEach(item => list.appendChild(createTextElement("li", itemToText(item))));
    container.appendChild(list);
}

// Heading + paragraph, or heading + bullet list when given an array
function addSection(container, heading, content) {
    container.appendChild(createTextElement("h4", heading));

    if (Array.isArray(content)) {
        const holder = document.createElement("div");
        displayList(holder, content, "Not provided.");
        container.appendChild(holder);
    } else {
        container.appendChild(createTextElement("p", content || "Not provided."));
    }
}

// Read a JSON response without crashing if the server sent HTML/plain text
async function readJson(response) {
    try {
        return await response.json();
    } catch {
        return {};
    }
}

// FastAPI validation errors come back as a list; turn them into text
function errorText(data, fallback) {
    if (!data || !data.detail) return fallback;
    if (typeof data.detail === "string") return data.detail;
    if (Array.isArray(data.detail)) {
        return data.detail.map(d => d.msg || JSON.stringify(d)).join("; ");
    }
    return fallback;
}


// ---------- Rendering ----------

function displayScenarios(scenarios) {
    scenarioContainer.replaceChildren();

    if (!scenarios || scenarios.length === 0) {
        scenarioContainer.appendChild(createTextElement("p", "No scenarios were generated."));
        return;
    }

    scenarios.forEach((scenario, index) => {
        const card = document.createElement("div");
        card.className = "scenario-card";

        card.appendChild(createTextElement("h4", scenario.name || `Scenario ${index + 1}`));
        addSection(card, "Approach", scenario.description);
        addSection(card, "Possible Outcome", scenario.possible_outcome);

        scenarioContainer.appendChild(card);
    });
}

function displayAnalysis(analysis, memories, memoryWarning) {
    const evidence = (analysis.historical_evidence && analysis.historical_evidence.length)
        ? analysis.historical_evidence
        : memories;

    displayList(
        historicalResults,
        evidence,
        memoryWarning || "No relevant historical experiences found."
    );

    displayList(riskResults, analysis.risks, "No specific risks identified.");
    displayScenarios(analysis.scenarios);

    recommendationResults.replaceChildren();
    addSection(recommendationResults, "Suggested Approach", analysis.recommendation);
    addSection(recommendationResults, "Reasoning", analysis.confidence_reason);
    addSection(recommendationResults, "Important Assumptions", analysis.assumptions);
    addSection(recommendationResults, "Confidence Level", analysis.confidence_level);

    if (analysis.missing_information && analysis.missing_information.length) {
        addSection(recommendationResults, "Information Still Needed", analysis.missing_information);
    }

    if (analysis.similarities_and_differences && analysis.similarities_and_differences.length) {
        addSection(recommendationResults, "Historical Comparison", analysis.similarities_and_differences);
    }

    if (analysis.limitations && analysis.limitations.length) {
        addSection(recommendationResults, "Limitations", analysis.limitations);
    }

    resultsSection.scrollIntoView({ behavior: "smooth", block: "start" });
}


// ---------- STEP 1: Save and analyse a decision ----------

decisionForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    errorMessage.textContent = "";
    loadingMessage.hidden = false;
    loadingMessage.textContent = "Saving and analysing your decision... this can take up to a minute.";

    const submitButton = decisionForm.querySelector('button[type="submit"]');
    submitButton.disabled = true;

    const value = id => document.getElementById(id).value.trim();

    const decision = value("businessDecision");
    const objective = value("businessObjective");
    const timeHorizon = value("timeHorizon");
    const situation = value("currentSituation");
    const benefit = value("expectedBenefit");

    if (!decision || !objective || !timeHorizon || !situation || !benefit) {
        errorMessage.textContent = "Please fill in all required fields.";
        loadingMessage.hidden = true;
        submitButton.disabled = false;
        return;
    }

    const decisionData = {
        decision: decision,
        context: [
            `Business objective: ${objective}`,
            `Time horizon: ${timeHorizon}`,
            `Current situation: ${situation}`,
            `Expected benefit: ${benefit}`
        ].join("\n\n")
    };

    const key = JSON.stringify(decisionData);

    try {
        // 1) Save in SQLite (skipped if this exact decision was already saved)
        if (lastSaved.key !== key) {
            const saveResponse = await fetch(`${API_URL}/decisions`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(decisionData)
            });

            const savedData = await readJson(saveResponse);

            if (!saveResponse.ok || !savedData.success) {
                throw new Error(errorText(savedData, "Could not save the decision."));
            }

            lastSaved = { key: key, id: savedData.data.id };
        }

        document.getElementById("decisionId").value = lastSaved.id;

        // 2) Recall memories + AI analysis (result is stored on the decision)
        const analysisResponse = await fetch(`${API_URL}/analyze`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ ...decisionData, decision_id: lastSaved.id })
        });

        const analysisData = await readJson(analysisResponse);

        if (!analysisResponse.ok || !analysisData.success) {
            throw new Error(errorText(analysisData, "AI analysis failed."));
        }

        // 3) Show results
        displayAnalysis(
            analysisData.analysis,
            analysisData.memories_used || [],
            analysisData.memory_warning
        );

        loadingMessage.textContent = analysisData.memory_warning
            ? "Analysis completed, but without past experiences (memory was unavailable)."
            : "Analysis completed successfully.";

    } catch (error) {
        console.error("Decision analysis error:", error);

        errorMessage.textContent = (error instanceof TypeError)
            ? "Cannot reach the backend. Is it running on port 8000?"
            : error.message;

        loadingMessage.textContent = lastSaved.key === key
            ? `Your decision was saved (ID ${lastSaved.id}). Press "Analyse Decision" again to retry the analysis.`
            : "";

    } finally {
        submitButton.disabled = false;
    }
});


// ---------- STEP 2: Record the actual outcome ----------

outcomeForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    outcomeMessage.textContent = "Saving actual outcome...";

    const submitButton = outcomeForm.querySelector('button[type="submit"]');
    submitButton.disabled = true;

    const value = id => document.getElementById(id).value.trim();

    const decisionId = Number(document.getElementById("decisionId").value);
    const actualAction = value("actualAction");
    const actualOutcome = value("actualOutcome");
    const regretRaw = value("regretScore");

    if (!Number.isInteger(decisionId) || decisionId <= 0) {
        outcomeMessage.textContent = "Please enter a valid decision ID.";
        submitButton.disabled = false;
        return;
    }

    if (!actualAction || !actualOutcome) {
        outcomeMessage.textContent = "Please describe the actual action and outcome.";
        submitButton.disabled = false;
        return;
    }

    const outcomeData = {
        decision_id: decisionId,
        actual_action: actualAction,
        actual_outcome: actualOutcome,
        went_well: value("wentWell"),
        went_wrong: value("wentWrong"),
        lessons_learned: value("lessonsLearned"),
        regret_score: regretRaw === "" ? null : Number(regretRaw)
    };

    try {
        const response = await fetch(`${API_URL}/outcomes`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(outcomeData)
        });

        const data = await readJson(response);

        if (!response.ok || !data.success) {
            throw new Error(errorText(data, "Could not save the outcome."));
        }

        outcomeMessage.textContent = data.memory_saved
            ? "Outcome saved and added to memory!"
            : "Outcome saved, but it could not be added to memory: " +
              (data.memory_message || "unknown error");

        // Clear the fields but keep the decision ID
        outcomeForm.reset();
        document.getElementById("decisionId").value = decisionId;

    } catch (error) {
        console.error("Outcome submission error:", error);

        outcomeMessage.textContent = (error instanceof TypeError)
            ? "Cannot reach the backend. Is it running on port 8000?"
            : error.message;

    } finally {
        submitButton.disabled = false;
    }
});
