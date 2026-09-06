# Retriever Essentials Basic Needs Impact Dashboard

This project is our Sprint 1 implementation of the **Retriever Essentials Basic Needs Impact Dashboard** for UMBC.

The main idea behind the project is to give Retriever Essentials and related offices one place to view basic-needs service data instead of relying on separate spreadsheets and disconnected records. For Sprint 1, our goal was not to build the entire final system. We focused on creating a solid working foundation that we can improve throughout the semester.

## What we built in Sprint 1

Our first sprint focuses on getting the core application working from end to end. Right now, the project includes:

- A React frontend and FastAPI backend
- A working login system
- Three user roles: `admin`, `staff`, and `viewer`
- Backend role-based access control (RBAC)
- A database for storing service interactions
- A dashboard that calculates metrics from the stored data
- A basic chart showing services by category
- An anonymized student-story section
- An admin approval process for student stories
- Demo data that can be used during presentations
- Basic security and privacy protections
- Starter automated tests
- Docker support for easier setup

This is still an early version of the system. Features such as UMBC SSO, production deployment, spreadsheet imports, advanced dashboards, audit logs, and other integrations are planned for future sprints.

---

## How the project is organized

The application has three main parts:

```text
React + Vite Frontend
http://localhost:5173
          |
          | JWT authentication
          v
FastAPI Backend
http://localhost:8000
          |
          v
SQLite Database
```

For Sprint 1, we are using SQLite because it keeps local development simple. The backend is already set up so that we can move to PostgreSQL later by changing the database configuration.

---

## Demo accounts

We created three demo accounts so each role can be tested during development and Sprint reviews.

| Role | Email | Password | What the user can do |
|---|---|---|---|
| Admin | `admin@umbc.edu` | `Admin123!` | View the dashboard, enter services, view all stories, and approve stories |
| Staff | `staff@umbc.edu` | `Staff123!` | View the dashboard, enter services, and submit stories |
| Viewer | `viewer@umbc.edu` | `Viewer123!` | View the dashboard and approved stories only |

These accounts and passwords are only for local development and classroom demonstrations. They should never be used in a real deployment.

---

# Running the project

## Option 1: Run with Docker

If Docker is installed, this is the easiest way to start everything.

From the main project folder, run:

```bash
docker compose up --build
```

Once both services are running, open:

- Frontend: `http://localhost:5173`
- Backend API documentation: `http://localhost:8000/docs`
- Backend health check: `http://localhost:8000/api/health`

If we want to completely reset the demo database and start over with the original seed data, run:

```bash
docker compose down -v
docker compose up --build
```

---

## Option 2: Run without Docker

The frontend and backend can also be started separately.

### Step 1: Start the backend

Go into the backend folder:

```bash
cd backend
```

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate it.

**macOS/Linux:**

```bash
source .venv/bin/activate
```

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

Install the required Python packages:

```bash
pip install -r requirements.txt
```

Create the environment file:

```bash
cp .env.example .env
```

On Windows, use:

```powershell
copy .env.example .env
```

Then start the backend:

```bash
uvicorn app.main:app --reload --env-file .env
```

The backend should now be available at `http://localhost:8000`.

### Step 2: Start the frontend

Open a second terminal and go into the frontend folder:

```bash
cd frontend
```

Install the JavaScript packages:

```bash
npm install
```

Start the frontend:

```bash
npm run dev
```

Then open `http://localhost:5173` in a browser.

---

# API endpoints currently available

These are the main API routes implemented during Sprint 1.

| Method | Endpoint | Who can use it? | What it does |
|---|---|---|---|
| GET | `/api/health` | Anyone | Checks whether the backend is running |
| POST | `/api/auth/login` | Anyone | Logs a user in and returns a JWT |
| GET | `/api/auth/me` | Logged-in users | Returns information about the current user |
| GET | `/api/metrics/summary` | Logged-in users | Returns dashboard totals and summary metrics |
| GET | `/api/services` | Logged-in users | Returns recent service records |
| POST | `/api/services` | Admin, Staff | Adds a new service interaction |
| GET | `/api/stories` | Logged-in users | Returns stories based on the user's role |
| POST | `/api/stories` | Admin, Staff | Adds an anonymized student story |
| PATCH | `/api/stories/{id}/approve` | Admin | Approves a submitted story |

FastAPI also gives us interactive API documentation automatically at:

`http://localhost:8000/docs`

---

# Security and privacy decisions

Because this project deals with information related to student basic-needs services, we wanted privacy and access control to be part of the project from the beginning instead of adding them at the end.

For Sprint 1, we made the following choices:

1. **Passwords are hashed.** The database does not store users' passwords as plain text.
2. **JWT authentication is used.** Protected API routes require a valid login token.
3. **Roles are checked by the backend.** We are not relying only on hidden frontend buttons to control access.
4. **Raw student identifiers are not stored.** If a student reference is entered, the backend converts it into an HMAC-SHA256 hash before saving it.
5. **Viewer accounts are read-only.** Staff can enter information, while story approval is limited to admins.
6. **Student stories should be anonymous.** Staff should not enter names, email addresses, student IDs, or other direct identifiers into the story field.
7. **CORS is restricted to the configured frontend address.**

For the classroom demo, we should only use fake or sample data. Real student information should not be entered into this Sprint 1 database.

For a future production version, the local login system should also be replaced with the authentication method approved by UMBC and the project stakeholder, such as campus SSO.

---

# Running the tests

The backend includes a few starter tests for the security-related parts of the application.

From the backend folder, run:

```bash
pytest -q
```

The current tests check things such as:

- Password hashing
- JWT contents
- Student-reference hashing

We plan to add more automated tests as additional features are added in future sprints.

---

# How our team can divide the work

Since our team has three members, one possible way to divide Sprint 1 responsibilities is:

### Member 1 — Backend and Security

- FastAPI setup
- Authentication
- Role-based access control
- Database models
- Privacy protections
- Backend testing

### Member 2 — Frontend and User Experience

- Login page
- Dashboard layout
- Dashboard cards and chart
- Role-aware navigation and buttons
- Responsive design
- Accessibility improvements

### Member 3 — Data, Integration, and QA

- Seed/demo data
- Service-entry workflow
- Student-story workflow
- Test scenarios
- README/documentation
- Demo preparation and issue tracking

This does not mean each person should only touch their own section. We should still review one another's pull requests, test each other's work, and make sure everyone understands how the full system works.

---

# Sprint 1 checklist

Before we consider Sprint 1 complete, we should be able to check off all of the following:

- [ ] `docker compose up --build` successfully starts the frontend and backend
- [ ] Admin, Staff, and Viewer accounts can all log in
- [ ] A Viewer cannot create a service interaction
- [ ] Staff can add a service interaction
- [ ] Adding a service interaction updates the dashboard data
- [ ] Dashboard numbers come from the database instead of being hardcoded
- [ ] Raw student references are not stored or returned by the API
- [ ] Staff can submit an anonymized student story
- [ ] Admin can approve a student story
- [ ] Viewer only sees approved stories
- [ ] Backend tests pass with `pytest -q`
- [ ] The team has screenshots or a short demo ready for the Sprint review
- [ ] Only fake/demo student data is used during development and presentations

---

# What we are saving for later sprints

There is a lot more we can eventually add, but trying to build everything during Sprint 1 would make the project harder to manage. The following features are better suited for Sprint 2 and later:

- CSV or spreadsheet imports
- Data validation and field mapping
- Connections to data from multiple UMBC offices
- PostgreSQL deployment
- Database migrations with Alembic
- UMBC/campus SSO
- Date-range filters
- Office and program filters
- Demographic filters, if approved and appropriate
- More charts and dashboard views
- Export features
- Audit logs
- More detailed permissions
- Duplicate-data detection
- Data-quality warnings
- Formal accessibility testing
- Production secrets management
- HTTPS and deployment hardening
- Backup and restore procedures
- Monitoring
- Data-retention and deletion policies

---

# Our Sprint 1 focus

The purpose of this sprint is to prove that the main idea works: a user can log in, access features based on their role, enter basic-needs service information, store that information securely, and see updated results on a shared dashboard.

Once this foundation is stable, future sprints can focus on making the dashboard more useful for Retriever Essentials, connecting additional data sources, improving security, and responding to stakeholder feedback.
