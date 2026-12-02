
// EventEase - My Bookings

requireLogin();

const holdsContainer = document.getElementById("holdsContainer");
const bookingsContainer = document.getElementById("bookingsContainer");
const message = document.getElementById("message");

// Display a message
function showBookingMessage(text, type = "success") {
    message.textContent = text;
    message.className = `message ${type}`;
}

// Load user's active holds and confirmed bookings
async function loadMyBookings() {

    holdsContainer.innerHTML = "<p>Loading your holds...</p>";
    bookingsContainer.innerHTML = "<p>Loading your bookings...</p>";

    message.textContent = "";

    try {

        const [holds, bookings] = await Promise.all([
            apiRequest("/holds/my"),
            apiRequest("/bookings/my")
        ]);

        let events = [];
        try {
            events = await apiRequest("/events/");
        } catch (error) {
            console.warn("Event names could not be loaded:", error.message);
        }

        const eventNames = new Map(events.map(event => [event.id, event.name]));
        displayHolds(holds, eventNames);
        displayBookings(bookings, eventNames);

    } catch (error) {

        holdsContainer.innerHTML = "";
        bookingsContainer.innerHTML = "";

        showBookingMessage(error.message, "error");

    }
}

// Display active holds
function displayHolds(holds, eventNames) {

    holdsContainer.innerHTML = "";

    if (!holds.length) {
        holdsContainer.innerHTML = "<p>You have no active holds.</p>";
        return;
    }

    holds.forEach(hold => {

        const card = document.createElement("div");
        card.className = "event-card";

        const heading = document.createElement("h3");
        heading.textContent = `Hold #${hold.id}`;

        const event = document.createElement("p");
        const eventName = eventNames.get(hold.event_id) || `Event #${hold.event_id}`;
        event.textContent = `Event: ${eventName}`;

        const quantity = document.createElement("p");
        quantity.textContent = `Seats: ${hold.quantity}`;

        const status = document.createElement("p");
        status.textContent = `Status: ${hold.status}`;

        const expiry = document.createElement("p");
        expiry.textContent =
            `Expires: ${new Date(hold.expires_at).toLocaleString()}`;

        const cancelButton = document.createElement("button");
        cancelButton.textContent = "Cancel Hold";
        cancelButton.className = "logout-btn";

        cancelButton.addEventListener("click", async () => {

            cancelButton.disabled = true;

            try {

                await apiRequest(`/holds/${hold.id}`, {
                    method: "DELETE"
                });

                showBookingMessage(
                    `Hold #${hold.id} cancelled successfully.`
                );

                await loadMyBookings();

            } catch (error) {

                showBookingMessage(error.message, "error");
                cancelButton.disabled = false;

            }
        });

        card.appendChild(heading);
        card.appendChild(event);
        card.appendChild(quantity);
        card.appendChild(status);
        card.appendChild(expiry);
        card.appendChild(cancelButton);

        holdsContainer.appendChild(card);

    });
}

// Display confirmed bookings
function displayBookings(bookings, eventNames) {

    bookingsContainer.innerHTML = "";

    if (!bookings.length) {
        bookingsContainer.innerHTML = "<p>You have no bookings yet.</p>";
        return;
    }

    bookings.forEach(booking => {

        const card = document.createElement("div");
        card.className = "event-card";

        const heading = document.createElement("h3");
        heading.textContent = `Booking #${booking.id}`;

        const event = document.createElement("p");
        const eventName = eventNames.get(booking.event_id) || `Event #${booking.event_id}`;
        event.textContent = `Event: ${eventName}`;

        const quantity = document.createElement("p");
        quantity.textContent = `Seats: ${booking.quantity}`;

        const status = document.createElement("p");
        status.textContent = `Status: ${booking.status}`;

        const date = document.createElement("p");
        date.textContent =
            `Booked At: ${new Date(booking.booked_at).toLocaleString()}`;

        card.appendChild(heading);
        card.appendChild(event);
        card.appendChild(quantity);
        card.appendChild(status);
        card.appendChild(date);

        if (booking.status === "confirmed") {

            const cancelButton = document.createElement("button");
            cancelButton.textContent = "Cancel Booking";
            cancelButton.className = "logout-btn";

            cancelButton.addEventListener("click", async () => {

                cancelButton.disabled = true;

                try {

                    await apiRequest(`/bookings/${booking.id}`, {
                        method: "DELETE"
                    });

                    showBookingMessage(
                        `Booking #${booking.id} cancelled successfully.`
                    );

                    await loadMyBookings();

                } catch (error) {

                    showBookingMessage(error.message, "error");
                    cancelButton.disabled = false;

                }
            });

            card.appendChild(cancelButton);
        }

        bookingsContainer.appendChild(card);

    });
}

// Load data when page opens
loadMyBookings();
