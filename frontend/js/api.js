
// EventEase - Common API Configuration

const API_BASE_URL = window.EVENTEASE_API_BASE_URL ?? "http://127.0.0.1:8000";

// Store authentication token
function saveToken(token) {
    localStorage.setItem("access_token", token);
}

// Retrieve authentication token
function getToken() {
    return localStorage.getItem("access_token");
}

// Remove authentication token
function removeToken() {
    localStorage.removeItem("access_token");
}

// Common API request function
async function apiRequest(endpoint, options = {}) {

    const token = getToken();

    const headers = {
        "Content-Type": "application/json",
        ...options.headers
    };

    if (token) {
        headers["Authorization"] = `Bearer ${token}`;
    }

    try {
        const response = await fetch(
            `${API_BASE_URL}${endpoint}`,
            {
                ...options,
                headers
            }
        );

        const data = await response.json().catch(() => ({}));

        if (!response.ok) {
            let errorMessage = "Something went wrong";
            if (typeof data.detail === "string") {
                errorMessage = data.detail;
            } else if (Array.isArray(data.detail)) {
                errorMessage = data.detail
                   .map(item => item.msg || JSON.stringify(item))
                   .join(", ");
            } else if (data.detail) {
                errorMessage = JSON.stringify(data.detail);
            }
            throw new Error(errorMessage);
        }

        return data;

    } catch (error) {
        console.error("API Error:", error.message);
        throw error;
    }
}

// Check whether the user is logged in
function isLoggedIn() {
    return Boolean(getToken());
}

// Redirect to login if not authenticated
function requireLogin() {
    if (!isLoggedIn()) {
        window.location.href = "login.html";
    }
}

// Logout
function logout() {
    removeToken();
    window.location.href = "login.html";
}
