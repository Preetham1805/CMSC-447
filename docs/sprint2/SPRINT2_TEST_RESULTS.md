# Sprint 2 test results — October 28, 2026

## Executed in review environment

- `python -m compileall -q backend/app backend/tests` — **passed** (Python syntax).
- `PYTHONPATH=/mnt/data/sprint2-testdeps:. python -m pytest -q -k 'not password_hash_round_trip'` (from `backend`) — **6 passed, 1 deselected**.
  - Four Sprint 2 tests: filter endpoints, daily usage, empty-data handling, invalid parameters, input validation, viewer authorization, hashed student reference, database insert/update, check constraint, and foreign key.
  - Two existing Sprint 1 tests: JWT payload and student-reference HMAC hashing.
- React/JSX source syntax checked using TypeScript's parser — **passed** for all 7 frontend JS/JSX source files.

## Still requires team verification

- The original `test_password_hash_round_trip` could not be executed reliably in this environment: `bcrypt` Linux binary is not installed; the source ZIP contained Windows virtual-environment packages. **Do not claim the full 7-test suite passed.**
- `npm run build` was **not run**: JavaScript dependencies for a Linux build are not installed, and the source ZIP contains Windows-specific native packages. Run `npm ci && npm run build` in your team's environment.
- Docker start, actual browser interaction, and complete login/role UI tests were **not run** here.
- Jira's Done flags are **not** proof that earlier Sprint 2 changes exist in a shared repository. This ZIP contains modifications prepared from the Sprint 1 upload and should be reviewed and merged.

## Commands for final verification on a development machine

Backend (`cd backend`):

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pytest -q
```

Frontend (`cd frontend`):

```bash
npm ci
npm run build
npm run dev
```

Run the demo checklist in `SPRINT2_DEMO_CHECKLIST.md` and record screenshots/outputs before completing SCRUM-61 in Jira.
