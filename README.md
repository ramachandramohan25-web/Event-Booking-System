# EventEase

EventEase is a limited-capacity event booking app. Customers browse availability, place short-lived seat holds, confirm bookings, and cancel their own reservations. Organisers can create events and delete eligible events.

## Project layout

```text
backend/
  main.py                 FastAPI app and router registration
  config.py               Environment-based settings
  database.py             SQLAlchemy engine and sessions
  models/                  User, event, hold, and booking tables
  routes/                  Authentication, event, hold, and booking APIs
  schemas/                 Request and response validation
  utils/                   Authentication and security helpers
frontend/
  *.html                   Login, registration, event, profile, and booking pages
  css/style.css            Shared styles
  js/                      Browser-side API and page logic
requirements.txt           Python dependencies
render.yaml                Render web service and managed PostgreSQL blueprint
.env.example                Safe template for local environment variables
.gitignore                  Excludes secrets and local machine artifacts
PROMPTS.md                 AI assistance notes and corrections
```

## Requirements

- Python 3.10 or newer
- PostgreSQL
- A browser
- Docker Desktop (optional, for the local container setup)

The application uses PostgreSQL row locks for inventory changes. Use PostgreSQL when running the booking flow; a database that ignores `SELECT ... FOR UPDATE` will not provide the intended concurrency protection.

## Configure the backend

Create a PostgreSQL database, then copy `.env.example` to `.env` in the project root and replace the placeholders. Keep `.env` private and do not commit it.

```dotenv
DATABASE_URL=postgresql+psycopg://DB_USER:DB_PASSWORD@DB_HOST:5432/DB_NAME
SECRET_KEY=replace_with_a_long_random_secret
ACCESS_TOKEN_EXPIRE_MINUTES=30
ORGANISER_SETUP_TOKEN=replace_with_a_separate_long_random_secret
```

`ORGANISER_SETUP_TOKEN` authorizes organiser account provisioning. Keep it private and share it only with trusted setup operators. If it is unset, organiser registration through the setup endpoint is disabled.

Install the Python dependencies and start the backend from the project root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn backend.main:app --reload
```

The API is available at `http://127.0.0.1:8000`; interactive API documentation is at `http://127.0.0.1:8000/docs`.

The app currently calls `Base.metadata.create_all()` on startup. There are no database migration files in this project, so schema changes are not managed by Alembic yet.

### Start the local Docker stack

With Docker Desktop running and `SECRET_KEY` and `ORGANISER_SETUP_TOKEN` set in `.env`:

```powershell
docker compose up --build
```

This starts PostgreSQL, the API, and the static frontend. PostgreSQL data is kept in the named `eventease_postgres_data` volume when the containers stop. The Compose stack is for local development; its default database password is local-only and must not be reused for a public deployment.

## Run the frontend

In a second terminal:

```powershell
cd frontend
py -m http.server 5500
```

Open `http://127.0.0.1:5500`. The frontend config points this local static server to `http://127.0.0.1:8000`. When FastAPI serves the frontend from the same origin (as in the Render setup), API requests use relative URLs. Backend CORS origins are configured through `CORS_ORIGINS` in `.env` or the process environment.

## Accounts and organiser setup

Public registration always creates a customer account. Organiser accounts require the setup token and are created through the API, not the public registration form:

- `POST /auth/register` — public customer registration (`name`, `email`, `password`)
- `POST /auth/register-organiser` — organiser provisioning; send the `X-Organiser-Setup-Token` header
- `POST /auth/login` — returns a bearer access token
- `GET /auth/me` — returns the signed-in user's profile

Use the organiser setup endpoint from a trusted API client. Do not put the setup token in frontend JavaScript or a public page.

## Booking flow

1. Signed-in users browse `GET /events/` and check `GET /events/{event_id}/availability`.
2. A user creates a hold with `POST /holds/`, passing an event ID and quantity. Holds last two minutes.
3. The holder confirms with `POST /bookings/confirm/{hold_id}` and an `Idempotency-Key` header. Repeating the same confirmation with the same key returns the stored booking.
4. Users can view and cancel their own holds and bookings through the My Bookings page.

Hold creation and confirmation lock the event row while updating inventory. Availability is calculated as capacity minus unexpired active holds minus confirmed bookings. The backend checks ownership for hold confirmation and hold or booking cancellation.

## Event management

Organisers can create events. The Explore Events page shows a Delete Event button to organisers, and any organiser can delete an eligible event. An event can be deleted when it has no confirmed bookings and no active holds. Expired or cancelled holds and cancelled booking records are removed as part of deletion. Events with confirmed bookings or active holds cannot be deleted.

## Main API routes

| Method | Route | Purpose |
|---|---|---|
| `POST` | `/auth/register` | Register a customer |
| `POST` | `/auth/register-organiser` | Provision an organiser using the setup token |
| `POST` | `/auth/login` | Log in |
| `GET` | `/auth/me` | Current profile |
| `GET` | `/events/` | List events |
| `POST` | `/events/` | Create an event (organiser) |
| `GET` | `/events/mine` | List events created by the current organiser |
| `GET` | `/events/{event_id}/availability` | Check inventory |
| `DELETE` | `/events/{event_id}` | Delete an eligible event (organiser) |
| `POST` | `/holds/` | Create a seat hold |
| `GET` | `/holds/my` | List the current user's active holds |
| `DELETE` | `/holds/{hold_id}` | Cancel the current user's hold |
| `POST` | `/bookings/confirm/{hold_id}` | Confirm a hold idempotently |
| `GET` | `/bookings/my` | List the current user's bookings |
| `DELETE` | `/bookings/{booking_id}` | Cancel the current user's booking |

## Deployment notes

The `render.yaml` Blueprint prepares a single Render web service that serves both the FastAPI API and static frontend, plus a managed PostgreSQL database. The public deployment still needs to be created from a connected GitHub repository:

1. Push the repository to GitHub and connect that repository to Render.
2. Create a Blueprint from `render.yaml` and provide a strong `ORGANISER_SETUP_TOKEN` when prompted.
3. Review the selected database plan and billing before provisioning. The web service uses Render's free plan and can spin down while idle; the PostgreSQL plan in the Blueprint is paid so the database does not expire like Render's free PostgreSQL databases.
4. Keep all secrets in the hosting provider's environment settings, never in committed files or browser code.
5. Verify registration, event creation, seat holding, confirmation, cancellation, and deletion using the deployed URL.

No automated test files are currently included in this repository.
