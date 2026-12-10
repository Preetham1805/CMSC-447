# Sprint 3 implementation traceability (developer review draft)
The SRS v2 is the requirements baseline; the Jira export contains task titles, not acceptance criteria. The following is a code-based interpretation, not stakeholder sign-off.

| Requirement | Implementation | Status / limitation |
|---|---|---|
| FR-01 | app/auth.py, routers/auth.py | Local authentication implemented; institutional SSO not integrated |
| FR-02 | deps.py, routers | Role checks implemented; no per-office scoping |
| FR-03 | routers/services.py, ServiceForm/Records | Create/update implemented; admin delete added |
| FR-04 | routers/metrics.py, Dashboard | Metrics implemented |
| FR-05 | service source field | Partial: manual origin tracking, no live multi-office integration or explicit office entity |
| FR-06 | routers/stories.py, Stories | Viewer approved-only access implemented |
| FR-07 | routers/users.py, Users | Account creation, role and active flag implemented; no granular permission editor |
| FR-08 | viewer dashboard | Aggregate metrics and trends implemented; access approval pending |
| FR-09 | schemas.py, DB constraints, forms | Validation implemented |
| FR-10 | stories model, Stories | Pending/approved/rejected workflow implemented |
| FR-11 | approve/reject APIs | Admin review implemented |
| FR-12 | metrics filters | Partial: category and inclusive UTC dates, not office filtering |
| FR-13 | AuditEvent, updated/reviewed fields | Partial: new operations recorded, no historical reconstruction or formal retention policy |
| FR-14 | forms and API errors | Implemented for core workflows; browser verification pending |

Jira SCRUM-65–70: code and automated verification evidence; SCRUM-71: local API timings and database integrity evidence; SCRUM-72: README and release notes. SCRUM-77–79 and 82: implemented UI changes and syntax checks, browser acceptance pending. SCRUM-80–81, 83–93: actual usability participants, screenshots, documentation, review, retrospective, burndown and presentation evidence must be completed or verified by the team. Jira statuses were not changed.

## Physical ER diagram (Mermaid)
```mermaid
erDiagram
 USERS ||--o{ SERVICE_RECORDS : creates
 USERS o|--o{ SERVICE_RECORDS : updates
 USERS ||--o{ STORIES : submits
 USERS o|--o{ STORIES : reviews
 USERS ||--o{ AUDIT_EVENTS : performs
 USERS {
   int id PK
   string email
   string full_name
   string password_hash
   string role
   boolean is_active
   datetime created_at
 }
 SERVICE_RECORDS {
   int id PK
   string service_type
   int units
   datetime served_at
   string student_hash
   string source
   int created_by FK
   datetime created_at
   int updated_by FK
   datetime updated_at
 }
 STORIES {
   int id PK
   string title
   string theme
   text narrative
   boolean approved
   boolean rejected
   boolean synthetic
   int created_by FK
   datetime created_at
   int reviewed_by FK
   datetime reviewed_at
 }
 AUDIT_EVENTS {
   int id PK
   int actor_id FK
   string action
   int target_id
   datetime created_at
 }
```
`target_id` is a polymorphic reference interpreted using `action`, not a physical foreign key. Anonymous student references are not separate student entities. No raw student IDs stored.

## Manual acceptance (not yet executed)
1. Login as all three roles and reject wrong credentials.
2. Check default totals, then filter Nov 4–Dec 1 (48 records, 785 units, 32 distinct references).
3. Filter Food Support; check chart and recent table. Reset filters.
4. As staff, create a record, edit it, and verify metric delta and record history.
5. As admin, delete the test record and verify original counts.
6. Submit fictional test story as staff; confirm viewer cannot see pending story.
7. Approve one as admin; reject a different test story; verify viewer visibility.
8. Create a test user; change role and disable account; verify denied login.
9. Verify viewer cannot modify anything and staff cannot administer users.
10. Check keyboard focus, responsive layouts, screen reader/chart table access, invalid inputs, loading/error/empty states, browser build and logout. Capture actual screenshots and measured human usability evidence.

Use a backup or separate database copy for destructive tests; restore after validation. Do not report seeded stories as real student testimonials.
