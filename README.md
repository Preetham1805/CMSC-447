# Retriever Essentials — Basic Needs Impact Dashboard
Sprint 3 (CMSC 447, Fall 2026) — local academic prototype, v0.3.0.

## Quick start on Windows (VS Code PowerShell)
Extract the ZIP to a **new** folder. Keep Sprint 2 separate. Python 3.11–3.12 and Node 22.12+ (or supported newer version) are recommended. Do not run both versions on the same ports.

Terminal 1 (from project root):
```powershell
cd backend
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```
Terminal 2 (from project root):
```powershell
cd frontend
npm ci
npm run dev
```
Open http://localhost:5173/; API documentation http://127.0.0.1:8000/docs; health http://127.0.0.1:8000/api/health.

Terminal 3 (from project root):
```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python -m pytest -q
```
Frontend production build check in a fourth terminal or from project root after tests: `cd frontend; npm run build`.

## Local test accounts
The supplied SQLite file contains the original local accounts; see the login screen for credentials. These shared credentials and default development secrets are **not suitable for deployment**. Do not expose the prototype on a public network. The backend uses environment variables, not automatic `.env` loading; configure PowerShell `$env:JWT_SECRET`, `$env:STUDENT_HASH_SECRET`, `$env:FRONTEND_ORIGIN`, and `$env:SEED_DEMO_DATA` before launching when needed. Changing the student hash secret changes deduplication of newly entered references. The default database path is anchored to the backend directory; `DATABASE_URL` overrides it.

## Active database and provenance
`backend/retriever_essentials.db` is the default persistent database. It contains the uploaded 9 records and 2 stories, plus the reconstructed 48 synthetic interactions and 12 fictional stories dated Nov 4–Dec 1, 2026. Baseline counts: 57 records, 798 recorded units, 39 distinct hashed references, 14 stories (7 approved, 7 pending). The new batch alone: 48 records, 785 units, 32 references. Units across categories have different meanings. No real impact claims should be inferred. All bundled story titles/narratives are free of DEMO prefixes, and sample provenance is retained in the `synthetic` flag and a visible UI notice. Approval status for seed stories is fictional, not evidence of real review. Original dates are preserved.

No additional seeding command is required. Back up the database with the application stopped before swapping files. `python seed_sprint3.py --apply` reconstructs the sample batch on a compatible local copy of an earlier database and creates a backup; do not run against institutional data. Startup migrations add columns without discarding existing records. A copy of a newer local database can be migrated, but is not included unless supplied. Database files are ignored by Git to prevent accidental publication; the provided ZIP includes the local sample database intentionally.

## Feature coverage
- Admin/staff create and edit service records; admin alone deletes after confirmation. Viewer is read-only. History is paginated.
- Dashboard totals, date/category filtering, daily/category charts, accessible data tables and error/empty/loading states.
- Admin/staff submit pending stories; admin approves/rejects; viewer sees approved stories. Review metadata is recorded for new decisions.
- Admin creates accounts, assigns roles and enables/disables accounts; self-demotion/deactivation blocked. No account deletion.
- JWT verification, password hashing, HMAC for manually entered student references, audit events on update/delete/review/user actions, SQLite foreign keys, and schema checks.

## Verification and deployment limitations
See `docs/backend-test-results.txt`, `docs/database-api-results.txt`, `docs/frontend-syntax-results.txt`, `docs/SPRINT3_TRACEABILITY.md`. Backend tests ran against isolated databases. Bundled database API smoke tests used a copy. Linux verification used pure Python dependencies from the supplied archive and Linux bcrypt; Windows exact pinned dependency verification is still required. The frontend source was syntax-checked, not built or browser-tested in the sandbox. Use `npm ci`, `npm run build`, and the manual verification guide locally. Actual stakeholder UAT, multi-browser accessibility, production SSO, live university integrations, department-level data scopes, and production privacy/retention approval are outstanding. Local JWT sign-out clears browser state, not server-side token revocation. No production compliance claim.

Docker Compose is an optional local development path; it initializes a new volume from the packaged database if the volume is empty, and preserves existing volumes. It has not been run here. The Windows workflow above is the primary verified installation design. For production, a separate secure deployment review, approved identity provider, secrets, HTTPS, access policy, backups, and real-data validation are necessary.
