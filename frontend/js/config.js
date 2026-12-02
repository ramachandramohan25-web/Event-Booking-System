// Local static frontend uses the development API. Deployments served by
// FastAPI use relative URLs and therefore share the frontend's origin.
window.EVENTEASE_API_BASE_URL = window.EVENTEASE_API_BASE_URL ??
    (window.location.port === "5500" ? "http://127.0.0.1:8000" : "");
