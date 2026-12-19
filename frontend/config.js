// Where the backend lives.
// - Opened through the backend (http://127.0.0.1:8000/app/) -> same origin.
// - Opened any other way (Live Server, file://, ...)        -> talk to port 8000.
const API_URL = window.location.port === "8000"
    ? ""
    : "http://127.0.0.1:8000";
