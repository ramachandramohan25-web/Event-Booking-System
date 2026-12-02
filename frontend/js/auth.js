
// EventEase - Login Functionality

const loginForm = document.getElementById("loginForm");

if (loginForm) {
    loginForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const email = document.getElementById("email").value.trim();
        const password = document.getElementById("password").value;

        const message = document.getElementById("message");
        const button = loginForm.querySelector("button");

        message.textContent = "Logging in...";
        message.className = "message";
        button.disabled = true;

        try {
            const result = await apiRequest("/auth/login", {
                method: "POST",
                body: JSON.stringify({
                    email: email,
                    password: password
                })
            });

            saveToken(result.access_token);

            message.textContent = "Login successful!";
            message.className = "message success";

            window.location.href = "events.html";

        } catch (error) {
            message.textContent =
                error.message || "Login failed. Please try again.";

            message.className = "message error";

        } finally {
            button.disabled = false;
        }
    });
}


// EventEase - Registration Functionality

const registerForm = document.getElementById("registerForm");

if (registerForm) {
    registerForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const name = document.getElementById("name").value.trim();
        const email = document.getElementById("email").value.trim();
        const password = document.getElementById("password").value;

        const message = document.getElementById("message");
        const button = registerForm.querySelector("button");

        message.textContent = "Creating your account...";
        message.className = "message";

        button.disabled = true;

        try {
            const result = await apiRequest("/auth/register", {
                method: "POST",
                body: JSON.stringify({
                    name: name,
                    email: email,
                    password: password
                })
            });

            message.textContent =
                "Registration successful! Redirecting to login...";

            message.className = "message success";

            registerForm.reset();

            setTimeout(function () {
                window.location.href = "login.html";
            }, 1500);

        } catch (error) {
            message.textContent =
                error.message || "Registration failed. Please try again.";

            message.className = "message error";

        } finally {
            button.disabled = false;
        }
    });
}
