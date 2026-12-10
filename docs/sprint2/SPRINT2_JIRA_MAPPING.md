# Sprint 2 Jira-to-code mapping

Source: `Jira (1).doc` export dated **October 28, 2026**. Jira **status** is from the export; **code evidence** describes this new ZIP derived from the uploaded Sprint 1 source. They must not be conflated.

| Jira task | Assignee | Jira status | Points | Code review result | Code/evidence |
|---|---|---|---:|---|---|
| SCRUM-39: Integrate frontend, backend, and database | Preetham | Done | 5 | Existing integration retained | `frontend/src/api.js`, `backend/app/main.py`; API integration tests |
| SCRUM-40: Implement secure user authentication | Preetham | Done | 5 | Existing authentication retained | `backend/app/auth.py`, `backend/app/deps.py`; role checks |
| SCRUM-43: Add backend error handling for API failures | Preetham | Done | 3 | Extended | Safe database-error response in `backend/app/main.py`; clearer frontend error messages in `frontend/src/api.js` |
| SCRUM-44: Add input validation for API requests | Preetham | Done | 3 | Extended | Pydantic category/source/time validation in `backend/app/schemas.py`; tests |
| SCRUM-45: Create endpoint for service usage data | Preetham | Done | 3 | Added | `GET /api/metrics/service-usage` in `backend/app/routers/metrics.py` |
| SCRUM-46: Create endpoint for dashboard filter options | Preetham | Done | 3 | Added | `GET /api/metrics/filters` in `backend/app/routers/metrics.py` |
| SCRUM-47: Add API response documentation | Preetham | Done | 2 | Added | OpenAPI summaries, response schemas and README endpoint examples |
| SCRUM-49: Add database constraints and validation rules | Vishwa | Done | 3 | Extended for new DBs | SQL checks in `backend/app/models.py`; API checks in `backend/app/schemas.py` |
| SCRUM-50: Create sample student service records | Vishwa | Done | 2 | Existing seed retained | `backend/app/seed.py` (fake student service records) |
| SCRUM-51: Create service category lookup data | Vishwa | Done | 2 | Added | `backend/app/service_catalog.py` and `/api/metrics/filters` lookup data |
| SCRUM-52: Test foreign key relationships | Vishwa | Done | 2 | Added verification | Foreign-key integrity assertion in `backend/tests/test_sprint2.py` |
| SCRUM-53: Test database insert and update operations | Vishwa | Done | 2 | Added verification | Insert, update and database constraint assertions in `backend/tests/test_sprint2.py` |
| SCRUM-56: Add responsive dashboard layout | Yesho | Done | 3 | Extended | Responsive CSS in `frontend/src/styles.css` |
| SCRUM-57: Improve dashboard navigation | Yesho | Done | 2 | Added | Anchor navigation and skip link in `frontend/src/components/Dashboard.jsx` |
| SCRUM-58: Add filter reset functionality | Yesho | Done | 2 | Added | Reset filters button in `frontend/src/components/Dashboard.jsx` |
| SCRUM-59: Add empty-data handling on dashboard | Yesho | Done | 2 | Added | Empty-results panel in `frontend/src/components/Dashboard.jsx` |
| SCRUM-60: Conduct frontend-backend integration review | Yesho | Done | 3 | Partially verified | Backend API-level integration tests pass; browser end-to-end checks remain |
| SCRUM-61: Record Sprint 2 testing results | Vishwa | In Progress | 2 | Evidence prepared | `SPRINT2_TEST_RESULTS.md`; full dependency-based test run outstanding |
| SCRUM-62: Prepare Sprint 2 burndown evidence | Yesho | In Progress | 2 | Instructions prepared | `SPRINT2_BURNDOWN_INSTRUCTIONS.md`; official Jira screenshot outstanding |
| SCRUM-63: Prepare completed-feature demo checklist | Preetham | In Progress | 2 | Checklist prepared | `SPRINT2_DEMO_CHECKLIST.md`; live demo and screenshots outstanding |

**Listed items:** 20. **Estimated points:** 53. **Done in Jira:** 17. **In Progress in Jira:** 3.

**Scope warning:** CSV import, production SSO, PostgreSQL deployment, and Alembic migrations are in the README’s *future sprints* list, but are not among these 20 exported Jira tasks. They were not added to this build.

**Database migration warning:** New `CheckConstraint` rules apply to freshly created SQLite tables. `Base.metadata.create_all()` does **not** retrofit an existing SQLite table. Back up an existing database and plan a migration before relying on those constraints for old data. API validation still applies to newly submitted records.

**Process:** Jira items should only be marked complete after team review/testing and (where applicable) submission of screenshots. This document does not change Jira status or establish implementation on GitHub.
