
const API_URL = "http://127.0.0.1:8000";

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

// Keep track of the currently analysed decision
let currentDecisionId = null;


// Helper: create a text element safely
function createTextElement(tag, text) {
    const element = document.createElement(tag);
    element.textContent = text || "";
    return element;
}


// Helper: display a list of results
function displayList(container, items, emptyMessage) {
    container.replaceChildren();

    if (!items || items.length === 0) {
        container.appendChild(
            createTextElement("p", emptyMessage)
        );
        return;
    }

    const list = document.createElement("ul");

    items.forEach(item => {
        const li = document.createElement("li");
        li.textContent = typeof item === "string"
            ? item
            : JSON.stringify(item);

        list.appendChild(li);
    });

    container.appendChild(list);
}


// Helper: display a heading and paragraph
function addSection(container, heading, content) {
    const title = createTextElement("h4", heading);
    const paragraph = createTextElement("p", content || "Not provided.");

    container.appendChild(title);
    container.appendChild(paragraph);
}


// Helper: get decision ID from backend
async function getSavedDecisionId(savedData, decisionText) {

    const possibleId =
        savedData?.id ??
        savedData?.decision_id ??
        savedData?.data?.id;

    if (possibleId !== undefined && possibleId !== null) {
        return possibleId;
    }

    // Fallback: find the newly saved decision
    const response = await fetch(`${API_URL}/decisions`);

    if (!response.ok) {
        throw new Error("Decision saved, but its ID could not be retrieved.");
    }

    const data = await response.json();

    const matchingDecisions = (data.decisions || [])
        .filter(item =>
            (item.decision_text || item.decision) === decisionText
        )
        .sort((a, b) => b.id - a.id);

    if (matchingDecisions.length === 0) {
        throw new Error("Decision was saved, but no matching ID was found.");
    }

    return matchingDecisions[0].id;
}


// Display AI-generated scenarios
function displayScenarios(scenarios) {
    scenarioContainer.replaceChildren();

    if (!scenarios || scenarios.length === 0) {
        scenarioContainer.appendChild(
            createTextElement("p", "No scenarios were generated.")
        );
        return;
    }

    scenarios.forEach((scenario, index) => {
        const card = document.createElement("div");
        card.className = "scenario-card";

        card.appendChild(
            createTextElement("h4", scenario.name || `Scenario ${index + 1}`)
        );

        addSection(card, "Approach", scenario.description);
        addSection(card, "Possible Outcome", scenario.possible_outcome);

        scenarioContainer.appendChild(card);
    });
}


// Display the complete AI analysis
function displayAnalysis(analysis, memories) {

    // Historical experiences
    displayList(
        historicalResults,
        analysis.historical_evidence || memories,
        "No relevant historical experiences found."
    );

    // Risks
    displayList(
        riskResults,
        analysis.risks,
        "No specific risks identified."
    );

    // Scenarios
    displayScenarios(analysis.scenarios);

    // Recommendation
    recommendationResults.replaceChildren();

    addSection(
        recommendationResults,
        "Suggested Approach",
        analysis.recommendation
    );

    addSection(
        recommendationResults,
        "Reasoning",
        analysis.confidence_reason
    );

    addSection(
        recommendationResults,
        "Important Assumptions",
        (analysis.assumptions || []).join("\n")
    );

    addSection(
        recommendationResults,
        "Confidence Level",
        analysis.confidence_level
    );

    if (analysis.missing_information?.length) {
        const missing = analysis.missing_information
            .map(item => `• ${item}`)
            .join("\n");

        addSection(
            recommendationResults,
            "Information Still Needed",
            missing
        );
    }

    if (analysis.similarities_and_differences?.length) {
        addSection(
            recommendationResults,
            "Historical Comparison",
            analysis.similarities_and_differences.join("\n")
        );
    }

    if (analysis.limitations?.length) {
        addSection(
            recommendationResults,
            "Limitations",
            analysis.limitations.join("\n")
        );
    }

    resultsSection.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}


// STEP 1: Submit and analyse a decision
decisionForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    errorMessage.textContent = "";
    loadingMessage.hidden = false;
    loadingMessage.textContent = "Saving and analysing your decision...";

    const submitButton = decisionForm.querySelector(
        'button[type="submit"]'
    );

    submitButton.disabled = true;

    const decision = document.getElementById("businessDecision")
        .value.trim();

    const objective = document.getElementById("businessObjective")
        .value.trim();

    const timeHorizon = document.getElementById("timeHorizon")
        .value.trim();

    const situation = document.getElementById("currentSituation")
        .value.trim();

    const benefit = document.getElementById("expectedBenefit")
        .value.trim();

    if (!decision || !objective || !timeHorizon || !situation || !benefit) {
        errorMessage.textContent = "Please fill in all required fields.";
        loadingMessage.hidden = true;
        submitButton.disabled = false;
        return;
    }

    // Map all five frontend fields to the backend model
    const decisionData = {
        decision: decision,
        context: `
Business objective: ${objective}

Time horizon: ${timeHorizon}

Current situation: ${situation}

Expected benefit: ${benefit}
        `.trim()
    };

    try {

        // First: save decision in SQLite
        const saveResponse = await fetch(`${API_URL}/decisions`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(decisionData)
        });

        const savedData = await saveResponse.json();

        if (!saveResponse.ok || !savedData.success) {
            throw new Error(
                savedData.detail || "Could not save the decision."
            );
        }

        // Retrieve saved decision ID
        currentDecisionId = await getSavedDecisionId(
            savedData.data,
            decision
        );

        document.getElementById("decisionId").value = currentDecisionId;

        // Second: send decision to Hindsight + Groq
        const analysisResponse = await fetch(`${API_URL}/analyze`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(decisionData)
        });

        const analysisData = await analysisResponse.json();

        if (!analysisResponse.ok || !analysisData.success) {
            throw new Error(
                analysisData.detail || "AI analysis failed."
            );
        }

        // Third: display AI results
        displayAnalysis(
            analysisData.analysis,
            analysisData.memories_used || []
        );

        loadingMessage.textContent = "Analysis completed successfully.";

    } catch (error) {

        console.error("Decision analysis error:", error);

        errorMessage.textContent = error.message;

        loadingMessage.textContent =
            "The decision may have been saved. Check the dashboard before retrying.";

    } finally {

        submitButton.disabled = false;
    }
});


// STEP 2: Submit structured actual outcome

outcomeForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    outcomeMessage.textContent = "Saving actual outcome...";

    const submitButton = outcomeForm.querySelector(
        'button[type="submit"]'
    );

    submitButton.disabled = true;

    const decisionId = Number(
        document.getElementById("decisionId").value
    );

    const actualAction = document.getElementById("actualAction")
        .value.trim();

    const actualOutcome = document.getElementById("actualOutcome")
        .value.trim();

    const wentWell = document.getElementById("wentWell")
        .value.trim();

    const wentWrong = document.getElementById("wentWrong")
        .value.trim();

    const lessonsLearned = document.getElementById("lessonsLearned")
        .value.trim();

    if (!Number.isInteger(decisionId) || decisionId <= 0) {
        outcomeMessage.textContent = "Please enter a valid decision ID.";
        submitButton.disabled = false;
        return;
    }

    if (!actualAction || !actualOutcome) {
        outcomeMessage.textContent =
            "Please describe the actual action and outcome.";

        submitButton.disabled = false;
        return;
    }

    const outcomeData = {
        decision_id: decisionId,
        actual_action: actualAction,
        actual_outcome: actualOutcome,
        went_well: wentWell,
        went_wrong: wentWrong,
        lessons_learned: lessonsLearned
    };

    try {
        const response = await fetch(`${API_URL}/outcomes`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(outcomeData)
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(
                data.detail || "Could not save the outcome."
            );
        }

        if (data.memory_saved) {
            outcomeMessage.textContent =
                "Outcome saved successfully in SQLite and Hindsight!";
        } else {
            outcomeMessage.textContent =
                "Outcome saved in SQLite, but Hindsight storage failed: " +
                (data.memory_message || "Unknown error");
        }

        // Clear outcome fields but preserve the decision ID.
        outcomeForm.reset();
        document.getElementById("decisionId").value = decisionId;

    } catch (error) {
        console.error("Outcome submission error:", error);
        outcomeMessage.textContent = error.message;

    } finally {
        submitButton.disabled = false;
    }
});
