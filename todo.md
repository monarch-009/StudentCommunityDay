# SCD CRUD Rebuild TODO

- [ ] Define core entities (Users, Events, Tickets, Announcements, Gallery assets, Certificates, Files)
- [ ] Map relationships (User↔Tickets, Event↔Speakers/Sponsors, Billing↔Orders)
- [ ] Finalize required fields and validation rules per entity
- [ ] Decide slug/id strategy (short IDs vs UUID vs Mongo ObjectId)

## Backend
- [ ] Set up config loading (env, secrets, service accounts) with local/dev/prod profiles
- [ ] Design CRUD REST endpoints per entity with pagination/filter/sort
- [ ] Standardize response envelope and error handling
- [ ] Implement input validation (pydantic-like or marshmallow) and sanitation
- [ ] Role-based access control matrix (admin/manager/volunteer/user/billing)
- [ ] Authentication flow (login, register, password reset, session timeout)
- [ ] Authorization middleware (route decorators) for CRUD scopes
- [ ] File upload/download pipeline (storage location, size/type limits, virus/mime checks)
- [ ] Notification service integration (FCM) decoupled behind interface
- [ ] Background tasks for async jobs (email/notifications/exports)
- [ ] Logging/metrics (request logging, error tracking, slow query logging)

## Data & Persistence
- [ ] Review Mongo schema; consider schema versioning/migrations
- [ ] Add indexes for frequent queries (email, registration, event id, ticket code)
- [ ] Seed scripts for baseline data (roles, sample events, sponsors)
- [ ] Backup/restore plan for Mongo

## Frontend (templates/static)
- [ ] Rebuild layout components (navbar, footer, shell) from dynamic data
- [ ] CRUD pages per entity (list, create, edit, view) consuming APIs
- [ ] Form components with client-side validation and helpful errors
- [ ] Reusable table component (search, sort, filter, pagination, bulk actions)
- [ ] Media management UI (upload, preview, delete) for gallery/files
- [ ] Auth pages (login/register/reset) wired to new endpoints
- [ ] Admin dashboards with live stats sourced from APIs
- [ ] Accessibility and responsive checks (mobile-first)

## Security
- [ ] Input validation and escaping on all templates
- [ ] CSRF protection on forms and state-changing endpoints
- [ ] Rate limiting for auth-sensitive routes
- [ ] Secrets management (no secrets in repo; .env.example updates)
- [ ] Content Security Policy review (script/style sources)

## Payments/Billing (if kept)
- [ ] Decide payment provider scope (Razorpay/Cashfree) and abstraction
- [ ] Webhook verification and idempotency handling
- [ ] Reconcile payment status with tickets/orders

## Certificates & Attendance
- [ ] Certificate generation flow (template, fonts, storage, download)
- [ ] Attendance tracking CRUD and QR scan flow redesign

## Notifications
- [ ] Standardize notification templates and variables
- [ ] Token storage/cleanup policy and device metadata

## Testing & QA
- [ ] Unit tests for services and validation
- [ ] Integration tests for key CRUD flows
- [ ] E2E smoke plan for critical user journeys

## DevEx & Ops
- [ ] Local dev setup docs (README, env samples, scripts)
- [ ] Lint/format/test commands and pre-commit
- [ ] Docker/devcontainer (optional) for parity
- [ ] Deployment pipeline steps (build, secrets, migrations, health checks)
- [ ] Monitoring/alerts for prod
