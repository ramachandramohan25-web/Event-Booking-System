// EventEase - My Profile

requireLogin();

const profileCard = document.getElementById("profileCard");
const message = document.getElementById("message");

async function loadProfile() {
    try {
        const user = await apiRequest("/auth/me");

        document.getElementById("profileName").textContent = user.name;
        document.getElementById("profileEmail").textContent = user.email;
        document.getElementById("profileRole").textContent =
            user.role === "organiser" ? "Organiser" : "Customer";
        document.getElementById("profileStatus").textContent =
            user.is_active ? "Active" : "Inactive";

        profileCard.hidden = false;
        message.textContent = "";
    } catch (error) {
        message.textContent = error.message || "Unable to load your profile.";
        message.className = "message error";

        if (error.message.includes("token") || error.message.includes("User not found")) {
            removeToken();
            window.location.href = "login.html";
        }
    }
}

loadProfile();
