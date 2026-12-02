# PROMPTS.md

Notes from using an AI coding assistant on EventEase. This log records the work, mistakes, and corrections so a reviewer can see where the suggestions needed human direction.

## 2026-12-02 — Project review

- **Prompt:** Review the project files and identify implemented behavior, gaps, and risks before implementation.
- **AI contribution:** Mapped the FastAPI backend, SQLAlchemy models, browser frontend, and booking endpoints. Identified public organiser self-registration as a privilege-escalation risk.
- **Correction/decision:** The review initially had incomplete file coverage because a large file dump was truncated. The files were then inspected in smaller batches. No secrets from `.env` were displayed.

## 2026-12-02 — Profile page

- **Prompt:** Add a profile after login.
- **AI contribution:** Added a profile page using the existing `/auth/me` endpoint and linked it from authenticated navigation.
- **Correction/decision:** Kept the existing post-login redirect to Events. The user asked for a profile icon and a menu containing Profile and Log Out, then specified the navigation order and removal of the duplicate logout button. The navigation was updated accordingly.

## 2026-12-02 — Booking integration checks

- **Prompt:** Continue toward the booking challenge requirements and proceed with the next step.
- **AI contribution:** Added API integration checks for concurrent last-seat claims, idempotent confirmation, ownership, cancellation, inventory reconciliation, and optional hold expiry. The checks passed against a running PostgreSQL-backed API.
- **AI mistake:** The tests wrote generated events and booking data into a database that was also visible in the app. The test file warned that it did not clean up, but relying on that warning was insufficient isolation.
- **Correction:** Identified and removed the three generated test events and their four holds and two cancelled bookings. The user later asked to delete both test files, and they were removed. No automated tests are currently in the repository.

## 2026-12-02 — Organiser access

- **Prompt:** Proceed with securing organiser access.
- **AI contribution:** Changed public registration to always create customers and added `/auth/register-organiser`, protected by the `ORGANISER_SETUP_TOKEN` setting and a constant-time token comparison.
- **Correction/decision:** Organiser setup remains an API operation for a trusted operator; the setup token is not exposed in the frontend.

## 2026-12-02 — Event deletion

- **Prompt:** Give event deletion to organisers and allow deletion when there are no bookings.
- **AI mistake:** The first version placed deletion only in the organiser's “My Events” list and restricted deletion to the event creator. That did not match the user's request to delete from the public Explore Events cards.
- **Correction:** Added the delete action to Explore Events for organiser accounts and allowed organisers to delete eligible listed events. Backend checks still block events with confirmed bookings or active holds. Cancelled booking history and inactive holds are removed only when deleting an otherwise eligible event.
- **UI correction:** The delete button was initially placed at the top of each event card. After the user shared a screenshot, it was moved to the bottom and the script URL was versioned to avoid stale browser caching.

## 2026-12-02 — Booking display

- **Prompt:** Improve the frontend if useful.
- **AI contribution:** Updated My Bookings to show event names rather than only numeric event IDs, with an ID fallback if the event name is unavailable.

## 2026-12-02 — Deployment preparation

- **Prompt:** Continue with the next challenge deliverable after the documentation.
- **AI contribution:** Made the frontend API URL and backend CORS origins configurable, added Dockerfiles and a Compose setup with PostgreSQL stored in a named volume, and added a Render Blueprint for a same-origin web app plus managed PostgreSQL.
- **Limitation:** The Docker Compose stack is for local development. The Render Blueprint prepares deployment but does not create hosted resources or a public URL; the repository must be connected to Render, the organiser setup token supplied, and the database billing reviewed before provisioning.

## Lessons

- Verify changes in the same browser origin and backend instance the user is running; local source edits do not update a separately deployed site.
- Use an isolated test database and cleanup strategy for integration tests. Do not assume a database is isolated just because it is described as a test database.
- For deletion behavior, make the booking and hold retention rules explicit before changing database records.
- Inspect the actual rendered page after UI changes; screenshots revealed a misplaced delete button and that the initial location was not where the user wanted it.
