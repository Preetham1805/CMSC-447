# Retriever Essentials Basic Needs Impact Dashboard

**Current project version: Sprint 2 development build (October 28, 2026)**  
**Course project:** UMBC CMSC 447 — Section 6, Team 8  
**Sprint 2 period:** September 30–November 3, 2026

The **Retriever Essentials Basic Needs Impact Dashboard** helps UMBC Retriever Essentials staff review basic-needs service activity in one place rather than relying on disconnected spreadsheets. This repository builds on the working Sprint 1 foundation and adds dashboard filtering, service-usage analytics, validation, responsive navigation, and more comprehensive backend tests for Sprint 2.

> **Development status:** This ZIP was prepared from the team's uploaded Sprint 1 source and the October 28 Sprint 2 Jira export. It is **not** a snapshot of the latest shared GitHub branch or a production deployment. The team should compare and review changes before merging. Jira task status is not, by itself, proof that the associated feature has passed live testing.

## Sprint 2 overview

### Features added or extended in this Sprint 2 package

- **Dashboard filters:** Choose an inclusive start date, end date, or service category; the dashboard requests updated metrics from the API.
- **Reset filters:** Return to the complete dataset with one click.
- **Service usage analytics:** See units delivered by category and an additional daily service-usage chart.
- **Filter options endpoint:** Get available category choices and the earliest/latest dates of stored service records.
- **Empty-data handling:** Show a useful message when no service records match the selected filters.
- **Navigation and responsive styling:** Dashboard section links, skip navigation, and layout improvements for smaller screens.
- **Stronger validation:** Enforce approved manual-entry categories, a valid units range, and required source values.
- **Database constraints:** New SQLite databases include checks on unit values and nonempty service types; existing databases require a separate migration to receive those constraints.
- **Safer error handling and documentation:** API errors avoid exposing database internals; routes include descriptions and response models.
- **Additional integration tests:** Cover filtered summaries, service usage, access restrictions, validation, database operations, and constraints.

The Sprint 2 scope follows the **20 exported Jira tasks** documented in [`SPRINT2_JIRA_MAPPING.md`](SPRINT2_JIRA_MAPPING.md). The package **does not implement** CSV/spreadsheet import, UMBC SSO, production deployment, or Alembic migrations.

### Features retained from Sprint 1

Sprint 1 established the application that Sprint 2 extends:

- React + Vite frontend and FastAPI backend
- SQLite data storage and seeded **fake** demonstration data
- JWT-based login with `admin`, `staff`, and `viewer` roles
- Backend-enforced role-based access control
- Service interaction entry and database-backed dashboard totals
- Anonymized student-story submission and admin approval
- HMAC-SHA256 hashing of submitted student references
- Basic automated security tests and Docker setup

The Sprint 1 foundation remains part of this project; its features are **not** separate applications or ZIP files that need to be combined.

## Architecture and project structure

```text
React + Vite frontend  (http://localhost:5173)
           |
           | JWT-protected API requests
           v
FastAPI backend        (http://localhost:8000)
           |
           v
SQLite database        (users, service_records, stories)
```

```text
retriever-essentials-sprint2/
├── README.md
├── docker-compose.yml
├── backend/
│   ├── .env.example
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── service_catalog.py
│   │   └── routers/          # auth, metrics, services, stories
│   └── tests/                # Sprint 1 and Sprint 2 tests
├── frontend/
│   ├── package.json
│   └── src/                  # React components, API client, styles
├── SPRINT2_JIRA_MAPPING.md
├── SPRINT2_TEST_RESULTS.md
├── SPRINT2_DEMO_CHECKLIST.md
└── SPRINT2_BURNDOWN_INSTRUCTIONS.md
```

SQLite is retained for classroom development. Switching database systems or changing an existing schema needs a planned migration, not just a configuration change.

## Run the Sprint 2 application

### Option A — Docker

In the folder containing `docker-compose.yml`:

```bash
docker compose up --build
```

Then open:

- **Frontend:** http://localhost:5173
- **Backend API documentation:** http://localhost:8000/docs
- **Backend health check:** http://localhost:8000/api/health

To delete a **disposable demo database** and reseed it:

```bash
docker compose down -v
docker compose up --build
```

**Warning:** `docker compose down -v` deletes the application's persistent Docker database volume. Never use it on a database that contains information you need to keep. The Docker Compose configuration has demonstration-only secrets; do not use it for production.

### Option B — Run locally without Docker

**Backend** — open a terminal in the `backend` directory:

```bash
python -m venv .venv
```

Activate the environment:

- **Windows PowerShell:** `.venv\Scripts\Activate.ps1`
- **macOS/Linux:** `source .venv/bin/activate`

Install dependencies and create a local configuration:

```bash
pip install -r requirements.txt
```

**Windows PowerShell:**

```powershell
copy .env.example .env
```

**macOS/Linux:**

```bash
cp .env.example .env
```

Start the backend:

```bash
uvicorn app.main:app --reload --env-file .env
```

**Frontend** — open a second terminal in the `frontend` directory:

```bash
npm ci
npm run dev
```

Open http://localhost:5173. Do not commit local `.env` files, virtual environments, `node_modules`, or databases containing student information.

## Demo accounts and permissions

These accounts are seeded for **local development/classroom demonstrations only** when `SEED_DEMO_DATA=true`. Use fake records and never reuse these passwords in a real deployment.

| Role | Email | Demo password | Access |
|---|---|---|---|
| Admin | `admin@umbc.edu` | `Admin123!` | Dashboard, service entry, stories, story approval |
| Staff | `staff@umbc.edu` | `Staff123!` | Dashboard, service entry, story submission |
| Viewer | `viewer@umbc.edu` | `Viewer123!` | Dashboard and approved stories; no writes |

Role checks are enforced in the backend, not only through frontend button visibility.

## API reference — Sprint 2

FastAPI provides interactive request and response documentation at http://localhost:8000/docs.

| Method | Route | Allowed users | Purpose |
|---|---|---|---|
| GET | `/api/health` | Public | Backend health check and sprint identifier |
| POST | `/api/auth/login` | Public | Validate demo credentials and issue JWT |
| GET | `/api/auth/me` | Authenticated | Get current user |
| GET | `/api/metrics/summary` | Authenticated | Summary totals, category breakdown, recent records; **Sprint 2 filters supported** |
| GET | `/api/metrics/filters` | Authenticated | Available dashboard and entry categories, earliest/latest dates (**new**) |
| GET | `/api/metrics/service-usage` | Authenticated | Daily units and interactions grouped by service category (**new**) |
| GET | `/api/services` | Authenticated | List service records |
| POST | `/api/services` | Admin, Staff | Create a service interaction |
| GET | `/api/stories` | Authenticated | View stories according to role |
| POST | `/api/stories` | Admin, Staff | Submit an anonymized story |
| PATCH | `/api/stories/{id}/approve` | Admin | Approve a story |

### Dashboard query parameters

The summary and service-usage endpoints accept optional parameters:

| Parameter | Format | Effect |
|---|---|---|
| `start_date` | `YYYY-MM-DD` | Include records on/after this date, using UTC |
| `end_date` | `YYYY-MM-DD` | Include records through this date, using UTC |
| `service_type` | Category name | Return records only for the selected category |

Example (after authenticating):

```text
GET /api/metrics/summary?start_date=2026-10-01&end_date=2026-10-28&service_type=Food%20Support
```

- Date boundaries are **inclusive in UTC**.
- A start date after the end date returns **HTTP 422**.
- No matching records produce zero totals/empty arrays, not a server error.
- The service entry form uses approved categories defined in `backend/app/service_catalog.py`.
- The filter options API can also show categories already present in existing records.

## Security, privacy, and database handling

This application is a **classroom prototype**, not an approved system for real student data.

- Passwords are hashed; JWTs protect authenticated API endpoints.
- Admin, Staff, and Viewer permissions are checked server-side.
- When a student reference is supplied, the backend stores an HMAC-SHA256 hash rather than the raw identifier.
- Student stories must be anonymized: do not type names, student IDs, email addresses, or other direct identifiers into story text.
- CORS is restricted to the configured frontend origin.
- Sprint 2 validation rejects unsupported manual-entry categories and invalid unit values.
- Sensitive database exception details are logged server-side rather than returned to API clients.
- Secrets supplied in local/Compose examples are **development placeholders only**. Configure proper secrets and approved authentication before any real deployment.

**Migration note:** SQL `CHECK` constraints introduced in Sprint 2 are applied when tables are created for a new database. Startup uses `Base.metadata.create_all()`, which **will not modify existing SQLite tables**. Preserve and back up any existing database, and use a migration before relying on the new database-level checks. API input validation applies to new API submissions independently of this schema limitation.

## Testing and verification

Run these commands after installing project dependencies:

**Backend** (from `backend`):

```bash
pytest -q
```

**Frontend** (from `frontend`):

```bash
npm ci
npm run build
```

### Verification recorded for this package (October 28, 2026)

- Python syntax compilation: **passed**.
- Backend: **6 tests passed, 1 existing password-hashing test was not run** in the review environment due to a missing compatible bcrypt dependency. This is **not** a claim that the complete suite passed.
- Frontend React/JSX source syntax checks: **passed** for seven source files.
- Full frontend production build, Docker/browser testing, and complete live demo: **not completed in the review environment**; these require team verification.

See [`SPRINT2_TEST_RESULTS.md`](SPRINT2_TEST_RESULTS.md) for the test details, commands, and limitations. Use [`SPRINT2_DEMO_CHECKLIST.md`](SPRINT2_DEMO_CHECKLIST.md) to verify the full login → dashboard → filters → service entry → stories flow and gather screenshots.

## Sprint 2 Jira work and remaining evidence

Based on the **October 28, 2026** Jira Word export used to prepare this package:

| Jira snapshot | Value |
|---|---:|
| Exported Sprint 2 tasks | 20 |
| Story points | 53 |
| Marked Done in Jira | 17 |
| Marked In Progress in Jira | 3 |

Three tasks were still In Progress in that Jira snapshot:

1. **SCRUM-61 (Vishwa):** Record Sprint 2 testing results; complete the dependency-based tests and document evidence.
2. **SCRUM-62 (Yesho):** Prepare the official Sprint 2 burndown screenshot/evidence in Jira.
3. **SCRUM-63 (Preetham):** Finalize the completed-feature demo checklist and capture verification screenshots.

The mapped features in this ZIP should be checked against the current team repository and demonstrated before marking new Jira work complete. For all 20 tasks, assignments, evidence, and caveats, see [`SPRINT2_JIRA_MAPPING.md`](SPRINT2_JIRA_MAPPING.md).

## Future enhancements (not implemented in this Sprint 2 package)

- CSV/spreadsheet import, field mapping, and duplicate detection
- Authorized connections with data from multiple UMBC offices
- PostgreSQL migration and Alembic schema migration workflow
- UMBC-approved campus SSO
- Office/program and approved demographic filtering
- Data export, audit logs, and more detailed permissions
- Formal accessibility testing and additional end-to-end automated tests
- Production HTTPS, secrets management, backup/restore, monitoring, retention, and deletion policies

These are **future possibilities**, not Sprint 2 deliverables represented as completed work in this package.

## Our Sprint 2 focus

**Sprint 2 builds on Sprint 1's secure login, role-based access, service recording, and story workflows to make the dashboard more useful and reliable.** The goal is for an authorized Retriever Essentials user to view meaningful service-usage trends, narrow results by date and category, reset filters, and understand empty results without exposing student identifiers. We also strengthen input validation, API documentation, and integration testing.

Before the Sprint 2 review, the team must verify the updated application on its own machines, compare the package with the latest shared GitHub work, complete testing and demo evidence, and capture the Jira burndown chart. Further data integrations and production-readiness work remain for later sprints.
