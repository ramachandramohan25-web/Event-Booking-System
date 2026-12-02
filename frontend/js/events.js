
// EventEase - Events Dashboard

requireLogin();

const eventsContainer = document.getElementById("eventsContainer");
const message = document.getElementById("message");
let currentUser = null;

function isOrganiser() {
    const role = String(currentUser?.role || "").trim().toLowerCase();
    return role === "organiser" || role === "organizer";
}

// Store idempotency keys so retries reuse the same key.
function getIdempotencyKey(holdId) {
    const storageKey = `eventease_idempotency_${holdId}`;

    let key = sessionStorage.getItem(storageKey);

    if (!key) {
        key = crypto.randomUUID();
        sessionStorage.setItem(storageKey, key);
    }

    return key;
}

// Display messages
function showMessage(text, type = "success") {
    message.textContent = text;
    message.className = `message ${type}`;
}

// Load all events
async function loadEvents() {

    eventsContainer.innerHTML = "<p>Loading events...</p>";
    message.textContent = "";

    try {

        const [events, user] = await Promise.all([
            apiRequest("/events/"),
            apiRequest("/auth/me")
        ]);
        currentUser = user;

        if (!events.length) {
            eventsContainer.innerHTML =
                "<p>No events are currently available.</p>";
            return;
        }

        eventsContainer.innerHTML = "";

        for (const event of events) {

            const card = document.createElement("div");
            card.className = "event-card";

            const heading = document.createElement("h3");
            heading.textContent = event.name;

            const description = document.createElement("p");
            description.textContent =
                event.description || "Join this event.";

            const capacity = document.createElement("p");
            capacity.textContent = `Total Capacity: ${event.capacity}`;

            let deleteButton = null;
            if (isOrganiser()) {
                deleteButton = document.createElement("button");
                deleteButton.type = "button";
                deleteButton.className = "logout-btn delete-event-btn";
                deleteButton.textContent = "Delete Event";
                deleteButton.addEventListener("click", async () => {
                    if (!window.confirm(
                        `Delete “${event.name}”? Events with confirmed bookings or active holds cannot be deleted. Cancelled booking history will be removed.`
                    )) {
                        return;
                    }

                    deleteButton.disabled = true;
                    try {
                        await apiRequest(`/events/${event.id}`, {
                            method: "DELETE"
                        });
                        await loadEvents();
                        showMessage(`“${event.name}” was deleted.`);
                    } catch (error) {
                        showMessage(error.message, "error");
                        deleteButton.disabled = false;
                    }
                });
            }

            const availability = document.createElement("div");
            availability.className = "availability-info";
            availability.textContent = "Checking availability...";

            const actions = document.createElement("div");
            actions.className = "event-actions";

            card.appendChild(heading);
            card.appendChild(description);
            card.appendChild(capacity);
            card.appendChild(availability);
            card.appendChild(actions);
            if (deleteButton) {
                card.appendChild(deleteButton);
            }

            eventsContainer.appendChild(card);

            try {

                const result = await apiRequest(
                    `/events/${event.id}/availability`
                );

                availability.textContent =
                    `Held: ${result.held_seats} | ` +
                    `Booked: ${result.booked_seats} | ` +
                    `Available: ${result.available_seats}`;

                if (result.available_seats === 0) {
                    availability.classList.add("sold-out");
                } else {
                    availability.classList.add("available");
                }

                if (result.available_seats > 0) {
                    createHoldControls(
                        event,
                        result.available_seats,
                        actions
                    );
                } else {
                    actions.textContent = "No seats available.";
                }

            } catch (error) {

                availability.textContent =
                    "Unable to load availability.";

            }
        }

    } catch (error) {

        eventsContainer.innerHTML = "";
        showMessage(error.message, "error");

    }
}

// Create quantity input and Hold Seats button
function createHoldControls(event, availableSeats, container) {

    const quantityLabel = document.createElement("label");
    quantityLabel.textContent = "Number of seats: ";

    const quantityInput = document.createElement("input");
    quantityInput.type = "number";
    quantityInput.min = "1";
    quantityInput.max = availableSeats;
    quantityInput.value = "1";
    quantityInput.className = "quantity-input";

    const holdButton = document.createElement("button");
    holdButton.textContent = "Hold Seats";
    holdButton.className = "primary-btn";

    const holdDetails = document.createElement("div");
    holdDetails.className = "hold-details";

    quantityLabel.appendChild(quantityInput);

    container.appendChild(quantityLabel);
    container.appendChild(holdButton);
    container.appendChild(holdDetails);

    holdButton.addEventListener("click", async () => {

        const quantity = Number(quantityInput.value);

        if (
            !Number.isInteger(quantity) ||
            quantity < 1 ||
            quantity > availableSeats
        ) {
            showMessage(
                `Enter a quantity between 1 and ${availableSeats}.`,
                "error"
            );
            return;
        }

        holdButton.disabled = true;
        holdButton.textContent = "Creating hold...";

        try {

            const hold = await apiRequest("/holds/", {
                method: "POST",
                body: JSON.stringify({
                    event_id: event.id,
                    quantity: quantity
                })
            });

            showMessage(
                `Successfully held ${hold.quantity} seat(s).`,
                "success"
            );

            displayHold(hold, holdDetails, holdButton);


        } catch (error) {

            showMessage(error.message, "error");
            holdButton.disabled = false;
            holdButton.textContent = "Hold Seats";

        }
    });
}

// Display hold information and countdown
function displayHold(hold, container, holdButton) {

    container.innerHTML = "";

    const holdInfo = document.createElement("p");
    holdInfo.textContent =
        `Hold ID: ${hold.id} | Seats: ${hold.quantity}`;

    const countdown = document.createElement("p");
    countdown.className = "hold-countdown";

    const confirmButton = document.createElement("button");
    confirmButton.textContent = "Confirm Booking";
    confirmButton.className = "primary-btn";

    const cancelButton = document.createElement("button");
    cancelButton.textContent = "Cancel Hold";
    cancelButton.className = "logout-btn";

    container.appendChild(holdInfo);
    container.appendChild(countdown);
    container.appendChild(confirmButton);
    container.appendChild(cancelButton);

    // Use the expiry time returned by the backend.
    const expiryTime = new Date(hold.expires_at).getTime();

    const timer = setInterval(() => {

        const remaining = Math.max(
            0,
            Math.floor((expiryTime - Date.now()) / 1000)
        );

        const minutes = Math.floor(remaining / 60);
        const seconds = remaining % 60;

        countdown.textContent =
            `Time remaining: ${minutes}:${String(seconds).padStart(2, "0")}`;

        if (remaining <= 0) {

            clearInterval(timer);

            countdown.textContent = "Hold expired.";
            confirmButton.disabled = true;
            cancelButton.disabled = true;

            holdButton.disabled = true;

            loadEvents();
        }

    }, 1000);

    // Confirm booking
    confirmButton.addEventListener("click", async () => {

        confirmButton.disabled = true;
        confirmButton.textContent = "Confirming...";

        try {

            const idempotencyKey = getIdempotencyKey(hold.id);

            const booking = await apiRequest(
                `/bookings/confirm/${hold.id}`,
                {
                    method: "POST",
                    headers: {
                        "Idempotency-Key": idempotencyKey
                    }
                }
            );

            clearInterval(timer);

            showMessage(
                `Booking confirmed successfully! Booking ID: ${booking.id}`,
                "success"
            );

            container.innerHTML = "";

            const successText = document.createElement("p");
            successText.textContent =
                `Booking confirmed. Booking ID: ${booking.id}`;

            container.appendChild(successText);

            await loadEvents();

        } catch (error) {

            showMessage(error.message, "error");

            // Keep the same idempotency key for a retry.
            confirmButton.disabled = false;
            confirmButton.textContent = "Retry Confirmation";

        }
    });

    // Cancel hold
    cancelButton.addEventListener("click", async () => {

        cancelButton.disabled = true;
        cancelButton.textContent = "Cancelling...";

        try {

            await apiRequest(`/holds/${hold.id}`, {
                method: "DELETE"
            });

            clearInterval(timer);

            showMessage("Hold cancelled successfully.", "success");

            container.textContent = "This hold has been cancelled.";

            await loadEvents();

        } catch (error) {

            showMessage(error.message, "error");

            cancelButton.disabled = false;
            cancelButton.textContent = "Cancel Hold";

        }
    });
}

// Load events when page opens
loadEvents();
