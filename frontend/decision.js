// Get the decision form
const decisionForm = document.getElementById("decisionForm");
const API_URL = "http://127.0.0.1:8000";
// Get the loading and error messages
const loadingMessage = document.getElementById("loadingMessage");
const errorMessage = document.getElementById("errorMessage");

// Listen for form submission
decisionForm.addEventListener("submit", function(event) {

    // Prevent page refresh
    event.preventDefault();

    // Read input values
    const decision = document.getElementById("businessDecision").value.trim();

    const objective = document.getElementById("businessObjective").value.trim();

    const timeHorizon = document.getElementById("timeHorizon").value.trim();

    const situation = document.getElementById("currentSituation").value.trim();

    const benefit = document.getElementById("expectedBenefit").value.trim();

    // Validate inputs
    if (!decision || !objective || !timeHorizon || !situation || !benefit) {

        errorMessage.textContent = "Please fill in all required fields.";

        return;
    }

    // Display collected information
    console.log("Business Decision:", decision);
    console.log("Business Objective:", objective);
    console.log("Time Horizon:", timeHorizon);
    console.log("Current Situation:", situation);
    console.log("Expected Benefit:", benefit);

    errorMessage.textContent = "";

    alert("Your business decision details were collected successfully!");

});
