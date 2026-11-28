# GearLoop — Software Requirements Specification (SRS)

| Field | Value |
|---|---|
| Project | GearLoop – Sports & Outdoor Gear Rental Management System |
| Course | CSE309, Autumn 2026 – Final Project |
| Version | 2.1 |
| Status | Final |
| Last updated | 28 November 2026 |

### Revision history

| Version | Date | Summary |
|---|---|---|
| 1.0 | Nov 2026 | Initial SRS (Customer / Staff / Admin, scopes in token). |
| 2.0 | 24 Nov 2026 | Automatic lockout removed; two roles (USER, ADMIN); permissions resolved on the server from the database role; session management with refresh rotation; groups with per-member permissions; admin dashboard, audit, security view and CSV export; use cases added; deployment on Vercel + Supabase. |
| 2.1 | 28 Nov 2026 | Final sync with implemented codebase: documented pytest auth/RBAC suite (`backend/tests/test_auth_rbac.py`), added `/admin/login` public page, standardized `/api/v1/auth/refresh` path. |

---

## 1. Introduction

### 1.1 Purpose
This document specifies the functional and non-functional requirements of GearLoop, a secure multi-user web application for managing sports and outdoor gear rentals.

### 1.2 Scope
GearLoop provides a React + TypeScript frontend and a FastAPI backend exposing REST APIs, backed by a Supabase PostgreSQL database and deployed on Vercel. It supports authentication with JWT and revocable sessions, role-based access control (RBAC), ownership and group permissions, gear inventory management, the rental lifecycle, shared group rentals, and an admin dashboard with audit and security features.

### 1.3 Definitions

| Term | Meaning |
|---|---|
| RBAC | Role-Based Access Control |
| Role | A global label stored on the user: `USER` or `ADMIN` |
| Permission | A fine-grained string (e.g. `rental:approve`) granted to a role by the server-side `ROLE_PERMISSIONS` map. Permissions are **not** stored in the token |
| Group | A "Rental Group": a set of users sharing rentals |
| Group Owner | The user who created a group |
| Group Member | A user added to a group with flags `can_create`, `can_update`, `can_assign` |
| Session | A server-side record of one login (device), holding a hashed refresh token |
| Rental | A booking of one or more gear items for a date range. It is the main "record" owned by users |
| Gear Item | A physical rentable unit (e.g. "Tent X, unit #3") |
| Access token | A short-lived JWT (≤ 15 minutes) holding user id and role |
| Refresh token | An opaque random token in an httpOnly cookie, stored hashed on the server |
| Pepper | A server-side secret from an environment variable mixed into password hashing |
| Soft delete | Marking a record as deleted (`deleted_at`) instead of removing the row |

### 1.4 References
- PRD (`docs/01-prd.md`), TDD (`docs/03-tdd.md`)
- CSE309 Autumn 2026 Final Project requirements (faculty document)
- FastAPI security documentation

## 2. Overall Description

### 2.1 Product Perspective
A standalone three-tier web app: React SPA → FastAPI REST API → PostgreSQL (Supabase). The SPA and API are served from the same Vercel domain (`/api/*` is rewritten to the API).

### 2.2 User Classes
Guest, User, Admin (global); Group Owner and Group Member (per group). See PRD Section 4.

### 2.3 Operating Environment
- Frontend: modern browsers (Chrome, Firefox, Edge, Safari), React + TypeScript (Vite).
- Backend: Python 3.11+, FastAPI, SQLModel, running as a Vercel serverless service.
- Database: Supabase PostgreSQL via the connection pooler. SQLite may be used for optional local development only.

### 2.4 Assumptions and Dependencies
- Users have internet access and a modern browser.
- Payments are recorded manually; there is no external payment provider and no email service.
- The shop operates in one timezone (`SHOP_TIMEZONE`, default `Asia/Dhaka`). "Today" is computed in that timezone. Dates are stored as dates and event times as UTC timestamps.

### 2.5 Constraints
- Stack fixed to React + TypeScript and FastAPI.
- Only the deployed Vercel URLs count for evaluation.
- No secrets in source control; only `.env.example` is committed.

## 3. Use Cases

### 3.1 Actors
Guest, User, Admin, Group Owner, Group Member. An Admin is also a User and can use all user features.

### 3.2 Use Case Overview

| ID | Use case | Primary actor | Related requirements |
|---|---|---|---|
| UC-01 | Register account | Guest | FR-AUTH-1, 2 |
| UC-02 | Log in | Guest | FR-AUTH-3 to 6, 9 to 11 |
| UC-03 | Restore session / refresh token | User | FR-SESS-1 to 3, 7 |
| UC-04 | Log out | User | FR-SESS-4 |
| UC-05 | View and update profile | User | FR-AUTH-7 |
| UC-06 | Change password | User | FR-AUTH-8 |
| UC-07 | View and revoke my sessions | User | FR-SESS-5, 6 |
| UC-08 | Browse and search gear | Guest, User | FR-GEAR-5 to 7 |
| UC-09 | Create rental request | User | FR-RENT-1 to 6 |
| UC-10 | Edit, cancel or delete my rental | User | FR-RENT-7 to 9 |
| UC-11 | Approve or reject rental | Admin | FR-RENT-10, 11 |
| UC-12 | Issue gear | Admin | FR-RENT-12 |
| UC-13 | Process return and late fee | Admin | FR-RENT-13, 14 |
| UC-14 | Manage categories and gear | Admin | FR-GEAR-1 to 4 |
| UC-15 | Create group | User | FR-GRP-1 |
| UC-16 | Manage group members and permissions | Group Owner | FR-GRP-2 to 4 |
| UC-17 | Rename or delete group | Group Owner | FR-GRP-4, 7 |
| UC-18 | Create / edit / cancel a group rental | Group Member | FR-GRP-5, 6 |
| UC-19 | Assign group rental items to members | Group Member | FR-GRP-6 |
| UC-20 | View admin overview statistics | Admin | FR-ADM-2 |
| UC-21 | Search, filter and view users | Admin | FR-ADM-3, 4 |
| UC-22 | Ban / unban user (single or bulk) | Admin | FR-ADM-5, 8, FR-RBAC-6, 7 |
| UC-23 | Change user role | Admin | FR-ADM-6, FR-RBAC-6 |
| UC-24 | Revoke a user's sessions | Admin | FR-ADM-7 |
| UC-25 | Moderate content (list, delete one/many) | Admin | FR-ADM-9, 10 |
| UC-26 | View activity (audit) log | Admin | FR-ADM-11, FR-AUD-1 to 4 |
| UC-27 | View security events | Admin | FR-ADM-12 |
| UC-28 | Export CSV | Admin | FR-ADM-13 |

### 3.3 Detailed Use Cases

**UC-02 Log in**
- **Actor:** Guest. **Precondition:** user has an account.
- **Main flow:**
  1. The guest enters email and password.
  2. The system verifies the password (pepper + argon2).
  3. The system creates a session (recording IP and browser), sets the refresh cookie, returns an access token and the user, and logs `login`.
  4. The SPA stores the token in memory and routes the user to the role-specific home page.
- **Alternate flows:**
  - Unknown email or wrong password: 401 "Invalid email or password"; `login_failed` is logged with the attempted email, IP and browser.
  - Correct password but banned account: 403 "Account is banned"; no session is created.
- **Postcondition:** an active session exists; the audit log has the event.

**UC-03 Restore session / refresh token**
- **Actor:** User (automatic). **Precondition:** refresh cookie present.
- **Main flow:**
  1. On page load the SPA shows a loading state and calls `POST /api/v1/auth/refresh`.
  2. The server hashes the cookie token and finds the session.
  3. The server rotates the refresh token, sets a new cookie and returns a new access token.
  4. The SPA marks the user as authenticated and renders the protected page (no flash of guest content).
- **Alternate flows:** missing, expired or revoked token gives 401 and the SPA treats the user as a guest. Reuse of an already rotated token revokes the whole session and logs `refresh_reuse_detected`. If an API call returns 401, the SPA refreshes once, retries, and otherwise logs the user out with a message.

**UC-09 Create rental request**
- **Actor:** User. **Precondition:** logged in with `rental:create`.
- **Main flow:**
  1. The user selects gear items and a start and end date.
  2. The system validates dates (start is today or later, end not before start, length ≤ maximum days).
  3. The system checks every item is `AVAILABLE` and has no overlapping `APPROVED`/`ISSUED` rental.
  4. The system computes total cost and deposit and creates the rental as `PENDING` owned by the user.
- **Alternate flows:** invalid input gives 422; unavailable or overlapping item gives 409 naming the item; no token gives 401.

**UC-11 Approve or reject rental**
- **Actor:** Admin. **Precondition:** the rental is `PENDING`; the admin is not its owner.
- **Main flow:** the admin opens the queue, selects a request; the system re-checks overlap inside a transaction; the admin approves; status becomes `APPROVED`; `rental_approve` is logged.
- **Alternate flows:** rejection requires a reason (`rental_reject`). A conflict that appeared since creation gives 409. A non-pending rental gives 409. The admin's own rental gives 403.

**UC-16 Manage group members and permissions**
- **Actor:** Group Owner.
- **Main flow:** the owner opens the group, adds a member by email and chooses flags `create`, `update`, `assign`; later changes flags or removes the member.
- **Alternate flows:** a non-owner member receives 403; a non-member receives 404; unknown email gives 404; duplicate member gives 409; the owner cannot be removed.

**UC-18 Create / edit / cancel a group rental**
- **Actor:** Group Member. **Precondition:** member of the group with the required flag.
- **Main flow:** a member with `create` submits a rental for the group (same validation as UC-09); a member with `update` edits or cancels it while allowed by its status; every member can view it.
- **Alternate flows:** missing flag gives 403 with a message naming the required permission; non-member gives 404.

**UC-22 Ban / unban user**
- **Actor:** Admin. **Precondition:** target is a non-admin user other than the actor.
- **Main flow:** the admin enters a reason and confirms; the system sets the ban, revokes all of the user's sessions, and logs `ban`; the banned user's next request is rejected with 403. Unban clears the flag and logs `unban`.
- **Alternate flows:** banning self or another admin gives 403. In bulk mode, ineligible targets are skipped and returned with a reason; eligible targets are banned in one transaction.

**UC-25 Moderate content**
- **Actor:** Admin. **Main flow:** the admin lists rentals or groups with filters, selects one or many, confirms deletion; records are soft-deleted and `delete` events are logged.
- **Alternate flows:** a record that is already deleted is skipped and reported. Deleting a group also cancels its `PENDING` and `APPROVED` rentals (released gear becomes available again). Deleting a rental that is `ISSUED` is allowed for moderation but the confirmation dialog warns that the gear is still out.

**UC-26/27/28 Audit, security view, export**
- **Actor:** Admin. **Main flow:** the admin opens the activity log and filters by event, user, IP or time; opens the security view (failed logins by IP and by account); exports users, rentals or activity as CSV using the same filters. Each export is itself logged as `export`.

## 4. Functional Requirements

Priority tags: **[M]** Must, **[S]** Should.

### 4.1 Authentication and Account (FR-AUTH)
- **FR-AUTH-1 [M]** The system shall allow a guest to register with full name, email, optional phone, and password. New accounts receive the `USER` role.
- **FR-AUTH-2 [M]** Email shall be unique (case-insensitive, stored lowercase). Passwords shall be 8–128 characters with at least one letter and one digit. Passwords are hashed with argon2id (or bcrypt) after mixing in the server-side pepper, and are never stored or logged in plain text.
- **FR-AUTH-3 [M]** The system shall authenticate users with email and password, create a session recording IP address and browser (user agent), set the refresh cookie, return an access token, and log a `login` event.
- **FR-AUTH-4 [M]** A failed login shall return the same 401 message for unknown email and wrong password and log a `login_failed` event with the attempted email, IP and browser.
- **FR-AUTH-5 [M]** Failed logins shall be recorded with IP address and browser and shall be visible to admins in the security view (FR-ADM-12). Automatic lockout is out of scope.
- **FR-AUTH-6 [M]** A banned user shall not be able to log in or use any endpoint (HTTP 403 "Account is banned").
- **FR-AUTH-7 [M]** A logged-in user shall view their profile (including role and permissions) and update their full name and phone. Email is not editable.
- **FR-AUTH-8 [M]** A logged-in user shall change their password by supplying the current password and a valid new password different from the current one. A wrong current password shall return 400 "Current password is incorrect", log `password_change_failed`, and not change anything. Success shall log `password_change` and revoke all the user's other sessions.
- **FR-AUTH-9 [M]** The access token shall be an HS256 JWT expiring in at most 15 minutes, containing user id (`sub`), role, session id (`sid`), issued-at and expiry.
- **FR-AUTH-10 [M]** Every protected endpoint shall verify the token signature, expiry and type. Missing, malformed, tampered or expired tokens shall return 401 with `WWW-Authenticate: Bearer`.
- **FR-AUTH-11 [M]** After decoding the token the server shall load the user and the session from the database. A banned user shall get 403; a revoked or expired session shall get 401. The role used for authorization shall come from the database, not from the token claim.

### 4.2 Sessions and Refresh (FR-SESS)
- **FR-SESS-1 [M]** The refresh token shall be a random opaque value sent only in an httpOnly, Secure, SameSite=Lax cookie scoped to the auth path, valid for 7 days. Only its SHA-256 hash is stored.
- **FR-SESS-2 [M]** `POST /api/v1/auth/refresh` shall rotate the refresh token (new value, old value invalidated) and return a new access token.
- **FR-SESS-3 [M]** Presenting an already-rotated refresh token shall be treated as theft: the session is revoked and `refresh_reuse_detected` is logged. A short grace window (10 seconds) shall avoid false positives from two tabs refreshing at once.
- **FR-SESS-4 [M]** Logout shall revoke the current session on the server (so its access token also stops working), clear the cookie, and log `logout`.
- **FR-SESS-5 [M]** A user shall list their active sessions (browser, IP, created, last used, current flag).
- **FR-SESS-6 [M]** A user shall revoke any of their own sessions, or all others. Revoking another user's session shall return 404.
- **FR-SESS-7 [M]** The frontend shall keep the access token in memory only, show a loading state while the session is being restored (no guest flash), refresh once and retry on a 401, and log the user out when refresh fails or the server reports a banned account.

### 4.3 Authorization: RBAC, Ownership, Safety (FR-RBAC)
- **FR-RBAC-1 [M]** The system shall support the roles `USER` and `ADMIN`, stored on the user record. New users default to `USER`.
- **FR-RBAC-2 [M]** One reusable backend module shall define the permission constants, the role-to-permission map (`ROLE_PERMISSIONS`) and a dependency `require_permission(...)` used by routes (see PRD Section 7 for the matrix).
- **FR-RBAC-3 [M]** Every route shall declare its access policy: public, authenticated, or a required permission. A startup check shall inspect all routes and refuse to start the application if one has no declared policy.
- **FR-RBAC-4 [M]** Missing permission shall return 403; missing or invalid authentication shall return 401.
- **FR-RBAC-5 [M]** Ownership: users can read, change and delete only their own records (rentals, profile, sessions). A record the user may not see shall return 404; a visible record on which the action is not allowed shall return 403.
- **FR-RBAC-6 [M]** An admin shall not change their own role and shall not ban themselves or another admin. An admin shall not approve or reject their own rental.
- **FR-RBAC-7 [M]** A banned user shall be rejected on the very next request with a valid token.
- **FR-RBAC-8 [M]** Frontend routes, menus and buttons shall be shown or hidden by role and permissions; backend checks remain the source of truth.

### 4.4 Groups (FR-GRP)
- **FR-GRP-1 [M]** A user shall create a group (name 3–60 characters, optional description). The creator becomes the Group Owner.
- **FR-GRP-2 [M]** The owner shall add members by email and set flags `can_create`, `can_update`, `can_assign`. Every member can view the group, its members and its rentals.
- **FR-GRP-3 [M]** Flag meanings: `create` — create rentals for the group; `update` — edit or cancel the group's pending rentals; `assign` — assign rental items to members. The owner implicitly has all three.
- **FR-GRP-4 [M]** Only the owner shall delete or rename the group, add or remove members, or change member permissions. A member attempting these gets 403; a non-member gets 404. The owner cannot be removed.
- **FR-GRP-5 [M]** A user shall list their groups (owned or member) and view a group's detail including members and permissions.
- **FR-GRP-6 [M]** Group rentals follow the rental rules of Section 4.6 and are visible to all members. Creating requires `create`; editing or cancelling requires `update`; assigning items to members requires `assign` (assignee must be the owner or a member).
- **FR-GRP-7 [M]** Deleting a group is a soft delete. It shall be refused (409) while the group has `APPROVED` or `ISSUED` rentals; `PENDING` group rentals shall be cancelled automatically.

### 4.5 Gear and Category Management (FR-GEAR)
- **FR-GEAR-1 [M]** Admins shall create, update, and deactivate categories (unique name, description).
- **FR-GEAR-2 [M]** Admins shall create, update, and deactivate gear items with: name, category, description, size/model, daily rate, deposit amount, condition, status.
- **FR-GEAR-3 [M]** Gear status values: `AVAILABLE`, `MAINTENANCE`, `RETIRED`. Admins change the status (e.g. send to maintenance).
- **FR-GEAR-4 [M]** Gear and categories are never hard-deleted; deactivated ones are hidden from the catalog but remain on existing rentals.
- **FR-GEAR-5 [M]** All visitors, including guests, shall list and search gear by category, keyword, price range, and availability for a date range.
- **FR-GEAR-6 [M]** Results shall be paginated (default 20, max 100) and sortable (name, daily rate, created).
- **FR-GEAR-7 [M]** A gear detail endpoint shall show the item and the dates on which it is already booked.

### 4.6 Rental Management (FR-RENT)
- **FR-RENT-1 [M]** A user with `rental:create` shall create a rental request with one or more gear items, a start date, and an end date. The creator is the owner of the record.
- **FR-RENT-2 [M]** The system shall validate: start date is today or later, end date is not before start date, duration ≤ `MAX_RENTAL_DAYS` (default 14), items exist, are active and `AVAILABLE`.
- **FR-RENT-3 [M]** The system shall reject (409) a request if any item overlaps another rental in `APPROVED` or `ISSUED` status for the same dates (BR-1).
- **FR-RENT-4 [M]** Total cost = sum of (daily rate × days) over items; total deposit = sum of item deposits. Rates are snapshotted on the rental.
- **FR-RENT-5 [M]** New rentals have status `PENDING`.
- **FR-RENT-6 [M]** Users list only their own rentals (including group rentals they created) with a status filter and pagination.
- **FR-RENT-7 [M]** The owner (or, for group rentals, a member with `update`) shall edit dates and items while the rental is `PENDING`, with the same validation.
- **FR-RENT-8 [M]** The owner (or a member with `update` for group rentals) shall cancel a rental while it is `PENDING` or `APPROVED`. Admins may cancel any rental in these statuses.
- **FR-RENT-9 [M]** The owner shall delete (soft) their own rental when it is `PENDING`, `REJECTED`, `CANCELLED` or `RETURNED`.
- **FR-RENT-10 [M]** Admins shall approve a `PENDING` rental; the overlap check shall be repeated inside a transaction with row locks.
- **FR-RENT-11 [M]** Admins shall reject a `PENDING` rental with a mandatory reason.
- **FR-RENT-12 [M]** Admins shall mark an `APPROVED` rental as `ISSUED` and record issue condition notes and whether the deposit was received.
- **FR-RENT-13 [M]** Admins shall mark an `ISSUED` rental as `RETURNED`, recording the return date and condition notes.
- **FR-RENT-14 [S]** If returned after the end date, the system shall compute a late fee (days late × `LATE_FEE_PER_DAY`) and store it.
- **FR-RENT-15 [S]** `ISSUED` rentals past their end date shall be flagged overdue (computed on read) and listed for admins.
- **FR-RENT-16 [M]** Status transitions shall follow the state machine in Section 7; invalid transitions return 409.
- **FR-RENT-17 [M]** Admins shall list all rentals with filters (status, date range, owner, group, search).

### 4.7 Admin Dashboard (FR-ADM)
- **FR-ADM-1 [M]** All admin endpoints shall require explicit admin permissions; the admin UI shall be reachable only by admins.
- **FR-ADM-2 [M]** An overview shall show counts of users, banned users, records (rentals), groups, and how many users, rentals and groups were created in the last 7 days.
- **FR-ADM-3 [M]** Admins shall list users with search (name/email), filters (role, status active/banned) and pagination.
- **FR-ADM-4 [M]** A user detail view shall show profile, role, status and ban reason, the user's rentals, groups (owned and member), active sessions and recent activity.
- **FR-ADM-5 [M]** Admins shall ban a user with a mandatory reason, and unban. Banning revokes all the user's sessions immediately.
- **FR-ADM-6 [M]** Admins shall change another user's role (never their own).
- **FR-ADM-7 [M]** Admins shall revoke all active sessions of a user.
- **FR-ADM-8 [M]** Admins shall ban or unban several users at once; the response lists applied and skipped targets with reasons.
- **FR-ADM-9 [M]** Admins shall list all rentals and all groups with filters (search, owner, status, date range) and pagination.
- **FR-ADM-10 [M]** Admins shall delete one or many rentals or groups (soft delete), whatever their status. Deleting a group shall cancel its `PENDING` and `APPROVED` rentals. Each deletion is logged as a `delete` event. (The stricter rules in FR-RENT-9 and FR-GRP-7 apply to owners, not to admin moderation.)
- **FR-ADM-11 [M]** Admins shall view the audit log with pagination, filters (event type, user, IP, success, time range) and search.
- **FR-ADM-12 [M]** A security view shall show failed logins grouped by IP address and by account (counts, distinct accounts, last attempt) for a selectable period.
- **FR-ADM-13 [M]** Admins shall export users, rentals and activity as CSV. Exports shall respect the current filters, neutralize spreadsheet formula injection (cells starting with `=`, `+`, `-`, `@`), and be logged as `export` with the filters and row count.
- **FR-ADM-14 [M]** The admin UI shall provide pages for overview, users, user detail, rentals, groups, gear, categories, audit log and security.

### 4.8 Audit (FR-AUD)
- **FR-AUD-1 [M]** The system shall log at least: `register`, `login`, `login_failed`, `logout`, `password_change`, `password_change_failed`, `role_change`, `ban`, `unban`, `delete`, `export`, `session_revoke`, `refresh_reuse_detected`, plus domain events (`rental_create`, `rental_approve`, `rental_reject`, `rental_issue`, `rental_return`, `rental_cancel`, `gear_change`, `category_change`, `group_create`, `group_rename`, `group_delete`, `member_change`).
- **FR-AUD-2 [M]** Each entry shall store actor (nullable for failed logins), action, entity type and id, success flag, IP address, browser (user agent), details (JSON) and timestamp.
- **FR-AUD-3 [M]** The audit log is append-only: no endpoint updates or deletes entries.
- **FR-AUD-4 [M]** Passwords, tokens, hashes and the pepper shall never be written to the log or to `details`.

## 5. External Interface Requirements

### 5.1 User Interface
- Responsive React SPA with role-specific navigation, guards and dashboards.
- Public pages: Home/Catalog, Gear Detail, Login, Admin Login (`/admin/login`), Register.
- User pages: My Rentals, New Rental, Rental Detail, Groups, Group Detail, Profile (including password change and sessions).
- Admin pages: Overview, Users, User Detail, Rentals, Groups, Gear, Categories, Audit Log, Security.
- Also: 403 and 404 pages, a session-loading screen, clear validation messages, and loading/error/empty states on every data page. No console errors on main pages.

### 5.2 API Interface
- RESTful JSON API under `/api/v1`. Interactive docs at `/api/docs`.
- OAuth2 password form for login and Bearer access tokens.
- Consistent error body: `{ "detail": "message" }`; validation errors add an `errors` array of `{field, message}`.

### 5.3 Database Interface
- SQLModel (SQLAlchemy) with PostgreSQL on Supabase through the transaction pooler.

## 6. Non-Functional Requirements

### 6.1 Security (NFR-SEC)
- **NFR-SEC-1** Passwords hashed with argon2id (or bcrypt) plus a pepper from an environment variable; never logged.
- **NFR-SEC-2** Access tokens ≤ 15 minutes; refresh tokens 7 days, stored hashed, rotated on use.
- **NFR-SEC-3** All input validated server-side with Pydantic schemas; the client is never trusted.
- **NFR-SEC-4** CORS allows only the configured frontend origin; cookies are httpOnly, Secure (in production) and SameSite=Lax.
- **NFR-SEC-5** SQL injection prevented by the ORM / parameterized queries.
- **NFR-SEC-6** Secrets (JWT key, pepper, database URL) live in environment variables. The repository contains only `.env.example`.
- **NFR-SEC-7** Failed logins are recorded with IP and browser so abuse is visible in the security view. Automatic lockout is out of scope.
- **NFR-SEC-8** HTTPS only in deployment (provided by Vercel).
- **NFR-SEC-9** Errors never expose stack traces, SQL or secrets; unexpected errors return a generic 500.
- **NFR-SEC-10** The Supabase tables shall have Row Level Security enabled with no public policies, so the database cannot be reached through Supabase's public REST API; the backend connects with a server-side role.

### 6.2 Performance (NFR-PERF)
- Typical API responses under 500 ms for list/search with up to 10,000 gear records (excluding serverless cold starts and the login hash).
- Paginated list endpoints (default 20, max 100 per page).

### 6.3 Reliability and Data Integrity (NFR-REL)
- Rental creation, approval, ban (flag + session revocation + audit) and bulk operations run in database transactions.
- Soft delete for rentals and groups; deactivate (not delete) users, gear and categories.

### 6.4 Usability (NFR-USE)
- A first-time user should complete a rental request in under 2 minutes without instruction.
- Responsive layout for desktop and mobile widths.

### 6.5 Maintainability (NFR-MAINT)
- Layered backend by feature (router, service, models, schemas) with shared `rbac`, `security`, `audit` modules. Routers contain no queries or business rules; these live in each feature's `service.py`.
- Frontend split into `src/components/` and `src/pages/` (one component per file), types in `src/types/`, API calls in `src/services/`; `App.tsx` only holds routing.
- TypeScript strict mode; a central typed API client.
- Linting and formatting (ruff, ESLint).

### 6.6 Verification (NFR-TEST)
- Core auth and RBAC flows are verified by the automated pytest suite (`backend/tests/test_auth_rbac.py`, `backend/requirements-dev.txt`), alongside manual verification through the OpenAPI docs (`/api/docs`) and the live verification checklist in the TDD (401/403/404 cases, ban on next request, group flags, safety rules, audit entries).

### 6.7 Deployment and Portability (NFR-DEP)
- Deployed on Vercel (frontend and API) with a hosted Supabase database; configuration through environment variables; a seed script creates demo accounts and sample data; README lists test accounts (email and role, no passwords).

## 7. Rental Status State Machine

| From | To | Actor |
|---|---|---|
| (new) | `PENDING` | User (or group member with `create`) |
| `PENDING` | `APPROVED` / `REJECTED` | Admin (not for own rental) |
| `PENDING` / `APPROVED` | `CANCELLED` | Owner, member with `update` (group), Admin |
| `APPROVED` | `ISSUED` | Admin |
| `ISSUED` | `RETURNED` | Admin |

`OVERDUE` is a derived flag on `ISSUED` rentals where today (shop timezone) > end date. Deleting is a separate soft-delete flag, not a status.

## 8. Business Rules

- BR-1: A gear item cannot be in two overlapping `APPROVED`/`ISSUED` rentals.
- BR-2: Rental days = (end date − start date) + 1.
- BR-3: Late fee = late days × `LATE_FEE_PER_DAY` (environment configuration), stored on return.
- BR-4: Items in `MAINTENANCE` or `RETIRED`, or deactivated, cannot be newly requested.
- BR-5: Users, gear, categories, rentals and groups are never hard-deleted by the application.
- BR-6: Maximum rental duration is `MAX_RENTAL_DAYS` (default 14).
- BR-7: A user's own records are invisible to other users (404); group rentals are visible to group members.
- BR-8: An admin cannot change their own role, cannot ban self or another admin, and cannot approve/reject their own rental.
- BR-9: Only the group owner manages the group and its members; the owner cannot be removed.
- BR-10: Overlapping `PENDING` rentals are allowed; the conflict is resolved at approval.

## 9. Data Requirements (summary)

Entities: User, Session, Category, GearItem, Rental, RentalItem, Group, GroupMember, AuditLog. Detailed schema is in the TDD.

## 10. Error Handling Conventions

| Status | Meaning |
|---|---|
| 400 | Business-input error that is not a schema violation (e.g. wrong current password) |
| 401 | Missing/invalid/expired token, revoked session, wrong credentials |
| 403 | Authenticated but not permitted; banned account; safety-rule violations; group member without required flag |
| 404 | Resource does not exist or is not visible to the user |
| 409 | Conflict: double booking, invalid status transition, duplicate email/name/member, blocked delete |
| 422 | Validation error |
| 500 | Generic unexpected error (no details) |

## 11. Acceptance Criteria (samples)

- Given no token, when calling `GET /api/v1/rentals/me`, then the response is 401.
- Given a tampered or expired access token, when calling any protected endpoint, then the response is 401.
- Given a user token, when calling `POST /api/v1/gear` or `GET /api/v1/admin/users`, then the response is 403.
- Given user A's rental, when user B requests it by id, then the response is 404.
- Given an item approved for 10–12 Nov, when another user requests it for 11–13 Nov, then the response is 409.
- Given a group member without `can_create`, when posting a group rental, then the response is 403.
- Given a group member (not owner), when renaming or deleting the group or adding a member, then the response is 403.
- Given an admin, when banning another admin or changing their own role, then the response is 403.
- Given an admin bans a user, when that user's next request arrives with a still-valid token, then the response is 403 and their sessions are revoked.
- Given a wrong password, when logging in, then the response is 401 and a `login_failed` event with IP and browser is visible in the audit log and security view.
- Given a rotated refresh token is presented again after the grace window, then the session is revoked and `refresh_reuse_detected` is logged.
- Given a user changes their password with the wrong current password, then the change is refused and `password_change_failed` is logged.
- Given an issued rental with end date in the past, when an admin marks it returned, then a late fee is calculated and stored.
- Given an admin exports `users.csv` with a filter, then only filtered rows are returned and an `export` event is logged.

## Appendix A — Coverage of the course requirements

| Course requirement | Covered by |
|---|---|
| Signup/login with hashing and pepper | FR-AUTH-1, 2, 3 |
| Access token ≤15 min with user id and role, verified on every request | FR-AUTH-9 to 11 |
| Refresh cookie, rotation, revocation, logout, list/revoke sessions | FR-SESS-1 to 6 |
| Frontend session handling, no flash of guest | FR-SESS-7 |
| Password change and profile | FR-AUTH-7, 8 |
| Failed login recording | FR-AUTH-4, 5, FR-ADM-12 |
| Two roles in database, banned rejected on next request | FR-RBAC-1, 7, FR-AUTH-6 |
| One reusable RBAC module | FR-RBAC-2, 3 |
| Ownership rules for records | FR-RBAC-5, BR-7 |
| Admin cannot change own role or ban another admin | FR-RBAC-6, BR-8 |
| Groups, member permissions, owner-only management | FR-GRP-1 to 7 |
| Admin dashboard (stats, users, actions, moderation, audit, security, CSV) | FR-ADM-1 to 14 |
| Audit events with IP, browser, time | FR-AUD-1 to 4 |
| Validation, consistent errors, CORS, no secrets in repo | NFR-SEC-3, 4, 6, 9, Section 10 |
| Live deployment, env vars, seed data, README test accounts | NFR-DEP, NFR-SEC-6 |

## Appendix B — Known limitations
- No email service, so no email password reset or notifications.
- No no-show handling for approved rentals beyond manual cancellation.
- Group ownership transfer and leaving a group are not supported.
- No automatic brute-force lockout (optional course item; automated auth/RBAC tests are included in `backend/tests/test_auth_rbac.py`).
