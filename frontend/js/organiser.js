
// EventEase - Organiser Create Event

// Check whether the user is logged in
if (!isLoggedIn()) {
    window.location.href = "login.html";
} else {

    const eventFormSection = document.getElementById("eventFormSection");
    const accessDenied = document.getElementById("accessDenied");
    const organiserEventsSection = document.getElementById("organiserEventsSection");
    const organiserEventsContainer = document.getElementById("organiserEventsContainer");
    const organiserEventsMessage = document.getElementById("organiserEventsMessage");

    const eventForm = document.getElementById("eventForm");

    // Check the logged-in user's role
    async function checkUserRole() {

        try {

            const user = await apiRequest("/auth/me");

            if (user.role === "organiser") {

                // Show event creation form
                eventFormSection.hidden = false;
                accessDenied.hidden = true;
                organiserEventsSection.hidden = false;
                await loadOrganizerEvents();

            } else {

                // Hide event creation form
                eventFormSection.hidden = true;
                organiserEventsSection.hidden = true;

                // Show access restricted message
                accessDenied.hidden = false;

            }

        } catch (error) {

            console.error("User verification failed:", error);

            // Invalid or expired authentication token
            removeToken();
            window.location.href = "login.html";

        }
    }

    // Run role verification
    checkUserRole();

    async function loadOrganizerEvents() {
        organiserEventsContainer.innerHTML = "<p>Loading your events...</p>";
        organiserEventsMessage.textContent = "";

        try {
            const events = await apiRequest("/events/mine");
            organiserEventsContainer.innerHTML = "";

            if (!events.length) {
                organiserEventsContainer.innerHTML =
                    "<p>You have not created any events yet.</p>";
                return;
            }

            events.forEach(event => {
                const card = document.createElement("article");
                card.className = "event-card";

                const heading = document.createElement("h3");
                heading.textContent = event.name;

                const capacity = document.createElement("p");
                capacity.textContent = `Capacity: ${event.capacity}`;

                const deleteButton = document.createElement("button");
                deleteButton.type = "button";
                deleteButton.className = "logout-btn";
                deleteButton.textContent = "Delete Event";
                deleteButton.addEventListener("click", async () => {
                    if (!window.confirm(
                        `Delete “${event.name}”? Events with booking history or active holds cannot be deleted.`
                    )) {
                        return;
                    }

                    deleteButton.disabled = true;
                    try {
                        await apiRequest(`/events/${event.id}`, {
                            method: "DELETE"
                        });
                        organiserEventsMessage.textContent =
                            `“${event.name}” was deleted.`;
                        organiserEventsMessage.className = "message success";
                        await loadOrganizerEvents();
                    } catch (error) {
                        organiserEventsMessage.textContent = error.message;
                        organiserEventsMessage.className = "message error";
                        deleteButton.disabled = false;
                    }
                });

                card.appendChild(heading);
                card.appendChild(capacity);
                card.appendChild(deleteButton);
                organiserEventsContainer.appendChild(card);
            });
        } catch (error) {
            organiserEventsContainer.innerHTML = "";
            organiserEventsMessage.textContent = error.message;
            organiserEventsMessage.className = "message error";
        }
    }


    // =====================================
    // CREATE EVENT FUNCTIONALITY
    // =====================================

    if (eventForm) {

        eventForm.addEventListener("submit", async (event) => {

            event.preventDefault();

            const name = document.getElementById("name").value.trim();

            const description = document.getElementById("description").value.trim();

            const capacity = Number(
                document.getElementById("capacity").value
            );

            const message = document.getElementById("message");

            // Validate event name
            if (name.length < 3) {

                message.textContent =
                    "Event name must contain at least 3 characters.";

                message.className = "message error";
                return;
            }

            // Validate capacity
            if (!Number.isInteger(capacity) || capacity <= 0) {

                message.textContent =
                    "Please enter a valid seat capacity.";

                message.className = "message error";
                return;
            }

            const createButton = eventForm.querySelector(
                'button[type="submit"]'
            );

            createButton.disabled = true;
            createButton.textContent = "Creating Event...";

            try {

                const newEvent = await apiRequest("/events/", {

                    method: "POST",

                    body: JSON.stringify({
                        name: name,
                        description: description || null,
                        capacity: capacity
                    })

                });

                message.textContent =
                    `Event "${newEvent.name}" created successfully! Event ID: ${newEvent.id}`;

                message.className = "message success";

                eventForm.reset();

            } catch (error) {

                message.textContent = error.message;

                message.className = "message error";

            } finally {

                createButton.disabled = false;
                createButton.textContent = "Create Event";

            }

        });

    }
}
