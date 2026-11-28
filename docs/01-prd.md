# GearLoop — Product Requirements Document (PRD)

| Field | Value |
|---|---|
| Project | GearLoop – Sports & Outdoor Gear Rental Management System |
| Course | CSE309, Autumn 2026 – Final Project (secure multi-user application) |
| Version | 2.1 |
| Status | Final |
| Last updated | 28 November 2026 |
| Stack | React + TypeScript (Vite), FastAPI (Python), REST, JWT auth, RBAC, Supabase (PostgreSQL), Vercel |

### Revision history

| Version | Date | Summary |
|---|---|---|
| 1.0 | Nov 2026 | Initial PRD (Customer / Staff / Admin, scopes, Docker deployment). |
| 2.0 | 24 Nov 2026 | Aligned with the CSE309 final-project requirements: two roles (user, admin), session management, groups with per-member permissions, admin dashboard, security features, live deployment on Vercel with Supabase. Staff role, settings screen, reports, and brute-force lockout removed. |
| 2.1 | 28 Nov 2026 | Final sync with implemented codebase: added automated auth/RBAC pytest suite (`backend/tests/test_auth_rbac.py`), marked completed milestones Done. |

---

## 1. Overview

GearLoop is a secure multi-user web application that lets a rental shop manage and rent out sports and outdoor equipment (tents, bikes, kayaks, hiking packs, football kits, etc.).

- **Users** sign up, log in, browse gear, request rentals for a date range, manage their own profile and sessions, and can form **Rental Groups** to share rentals with friends or teams.
- **Admins** manage inventory, approve and process rentals, and run an **admin dashboard** to manage users, moderate content, review the audit log and security events, and export data.
- Access to every feature is controlled on the server by JWT authentication, role-based access control (RBAC), ownership rules and group permissions.

**Core functionality in brief:** users request gear for specific dates; admins approve, issue and receive it back; groups let several users share a rental with different permissions; admins control users and content and can see who did what.

## 2. Problem Statement

Small gear rental shops often track inventory, bookings, and returns on paper or spreadsheets. This causes double bookings, lost items, unclear availability, missed late returns, and no accountability for who did what. When several people rent together (a trekking team or club), there is also no clear way to share responsibility for a booking. GearLoop provides one secure system with clear availability, a rental lifecycle, shared group rentals with fine-grained permissions, and a full activity trail.

## 3. Goals and Non-Goals

### Goals
- Provide secure signup, login, refresh and logout using short-lived JWT access tokens and revocable refresh sessions.
- Enforce roles, ownership rules and group permissions **on the server** for every endpoint.
- Provide a clear rental lifecycle: request → approve → issue → return.
- Prevent double booking of the same gear item.
- Let users share a rental in a group where members have different permissions (create, update, assign) and only the owner manages the group.
- Give admins a dashboard for statistics, user management, moderation, audit log, security view and CSV exports.
- Run fully on live Vercel URLs with a hosted Supabase database and demo accounts.

### Non-Goals (out of scope for this version)
- Online payment gateway (deposit and late fees are recorded, not charged).
- Email notifications and email-based password reset (admins can revoke sessions; there is no "forgot password" flow).
- Machine learning, recommendations, AI/LLM features.
- Native mobile apps, multi-branch or multi-tenant support.
- Staff role, rental settings screen, utilization/popularity reports.
- Group ownership transfer, members leaving on their own, account self-deletion, email change.
- Handling of no-show approved rentals (an admin can cancel them manually).
- Automatic brute-force lockout (optional course item; failed logins are still recorded and visible to admins). Automated auth/RBAC verification is covered by `backend/tests/test_auth_rbac.py` alongside manual `/api/docs` checks.

## 4. Target Users and Roles

### 4.1 Global roles (stored in the database)

| Role | Description |
|---|---|
| **User** | Registered user. Browses gear, requests rentals, manages only their own data, creates and joins groups. |
| **Admin** | Shop owner/manager. Manages gear, categories and rentals, and uses the admin dashboard to manage users and content. |
| Guest (unauthenticated) | Can only view the public gear catalog, register, and log in. |

### 4.2 Group roles (per group)

| Group role | Description |
|---|---|
| **Group Owner** | The user who created the group. Has all member permissions and is the only one who can delete or rename the group and manage members. |
| **Group Member** | Added by the owner with a mix of permissions: `create`, `update`, `assign`. Every member can view the group and its rentals. |

## 5. User Stories

### Guest
- As a guest, I can browse and search the gear catalog and see availability.
- As a guest, I can register and log in.

### User
- As a user, I can register, log in, log out and stay logged in through automatic token refresh.
- As a user, I can update my profile and change my password (current password required).
- As a user, I can see my active sessions (device, IP, last used) and revoke any of them.
- As a user, I can request a rental for one or more items for a date range, edit it while it is pending, cancel it, and delete it from my history.
- As a user, I can see only my own rentals with status, deposit and late fees.
- As a user, I can create a group, add members and choose what each member may do.

### Group Owner
- As a group owner, I can rename or delete my group.
- As a group owner, I can add and remove members and change their permissions.

### Group Member
- As a member with `create`, I can create rental requests for the group.
- As a member with `update`, I can edit or cancel the group's pending rentals.
- As a member with `assign`, I can assign gear items of a group rental to members.
- As any member, I can view the group, its members and its rentals.

### Admin
- As an admin, I can create, update and deactivate gear items and categories.
- As an admin, I can approve or reject rentals, mark them issued and returned, and see overdue rentals.
- As an admin, I can see overview statistics for users, banned users, records, groups and new items in the last 7 days.
- As an admin, I can search and filter users, view a user's detail (records, groups, sessions, recent activity), and ban/unban with a reason, change roles, revoke sessions, and ban/unban in bulk.
- As an admin, I can list all rentals and groups with filters and delete one or many (moderation).
- As an admin, I can view the activity (audit) log and a security view of failed logins, and export users, records and activity to CSV.

## 6. Features

### 6.1 Must Have (required by the course and core to the product)
1. Signup and login with argon2/bcrypt-hashed passwords and a server-side pepper.
2. Short-lived JWT access token (≤ 15 minutes) containing user id and role, verified on every protected request.
3. Refresh with an httpOnly cookie, rotation, revocation, real logout, and listing/revoking of sessions.
4. Frontend session handling: restore session without a guest flash, refresh or logout on rejected token.
5. Profile update and password change (current password required, failed attempts recorded).
6. Roles (user, admin) in the database, enforced on the server by one reusable RBAC module.
7. Ownership rules for records; group membership permissions; owner-only group management.
8. Safety rules: admin cannot change own role or ban another admin; banned users rejected on the next request.
9. Gear catalog with categories, search, filter, pagination and availability check.
10. Rental request with date range and multi-item support, lifecycle (Pending → Approved/Rejected → Issued → Returned, plus Cancelled), double-booking prevention, cost and deposit calculation.
11. Groups with per-member permissions and shared group rentals.
12. Admin dashboard: statistics, users (list/search/filter/pagination/detail), ban/unban with reason, role change, revoke sessions, bulk ban/unban, content moderation with delete one/many, activity log, security view, CSV exports.
13. Audit logging of login, failed login, logout, password change, role change, ban, delete and export events with user, IP address, browser and time.
14. Consistent error responses, input validation, CORS limited to the frontend, no secrets in the repository (`.env.example` only).
15. Live deployment on Vercel (frontend and API with docs page) with hosted Supabase database, environment variables, demo accounts and sample data.
16. Responsive UI with loading, error and empty states and no console errors on main pages.

### 6.2 Should Have
- Late fee calculation and overdue flag for issued rentals past their end date.
- Gear condition notes on issue and return.

### 6.3 Could Have (future)
- Email notifications and password reset by email, payment gateway, gear image upload, reviews, QR check-in, group ownership transfer.

## 7. Permissions Summary

### 7.1 Role × Permission (global)

Public endpoints (gear catalog, categories, register, login, refresh) need no permission. Profile, own-session and own-group listing endpoints require only authentication and operate on the current user.

| Permission | User | Admin |
|---|:--:|:--:|
| `rental:create` | ✅ | ✅ |
| `rental:read:own` | ✅ | ✅ |
| `rental:update:own` | ✅ | ✅ |
| `rental:cancel:own` | ✅ | ✅ |
| `rental:delete:own` | ✅ | ✅ |
| `group:create` | ✅ | ✅ |
| `rental:read:all` | ❌ | ✅ |
| `rental:approve` (approve/reject) | ❌ | ✅ |
| `rental:issue` | ❌ | ✅ |
| `rental:return` | ❌ | ✅ |
| `rental:cancel:any` | ❌ | ✅ |
| `rental:delete:any` | ❌ | ✅ |
| `gear:write` | ❌ | ✅ |
| `category:write` | ❌ | ✅ |
| `group:read:all` | ❌ | ✅ |
| `group:delete:any` | ❌ | ✅ |
| `user:read` | ❌ | ✅ |
| `user:ban` | ❌ | ✅ |
| `user:role` | ❌ | ✅ |
| `session:revoke:any` | ❌ | ✅ |
| `stats:read` | ❌ | ✅ |
| `audit:read` | ❌ | ✅ |
| `security:read` | ❌ | ✅ |
| `export:read` | ❌ | ✅ |

### 7.2 Group permissions (per member)

| Action in a group | Owner | Member with flag |
|---|:--:|:--:|
| View group, members, group rentals | ✅ | ✅ (any member) |
| Create group rental | ✅ | `create` |
| Edit or cancel a pending group rental | ✅ | `update` |
| Assign gear items to members | ✅ | `assign` |
| Rename group | ✅ | ❌ |
| Delete group | ✅ | ❌ |
| Add/remove members, change their permissions | ✅ | ❌ |

### 7.3 Safety rules
- An admin cannot change their own role.
- An admin cannot ban themselves or another admin.
- A banned user is rejected on the very next request, even with a valid token.
- A user cannot read, change or delete another user's records (they receive 404).
- An admin cannot approve or reject their own rental request.

## 8. Key User Flows

**Auth flow:** Register → Login → receive a ≤15-minute access token (kept in memory) and an httpOnly refresh cookie → the app calls refresh on reload to restore the session → on a rejected token the app refreshes once, otherwise logs out → logout revokes the session on the server.

**Rental flow**
1. User searches gear for dates → sees available items.
2. User submits a rental request → status `PENDING`.
3. Admin reviews → `APPROVED` or `REJECTED` (with reason).
4. Customer arrives; admin marks `ISSUED` and records condition and deposit.
5. Customer returns; admin marks `RETURNED`; a late fee is computed if overdue.

**Group flow:** Owner creates a group → adds members with chosen permissions → a member with `create` submits a group rental → a member with `assign` assigns items to members → admin processes the rental as usual.

**Moderation flow:** Admin opens the dashboard → filters users or content → bans a user with a reason (sessions are revoked immediately) or deletes records → actions appear in the activity log → admin exports filtered data as CSV.

## 9. Success Metrics

- 100% of non-public endpoints enforce authentication and an explicit permission or ownership check (a startup check fails if a route has no declared policy).
- Missing, invalid, tampered and expired tokens always return 401.
- A banned user is rejected on the next request (verified in the live demo).
- Zero double bookings for overlapping approved/issued rentals (verified by manual checks on the live site).
- Every feature in Section 6.1 works on the live Vercel URLs.
- A user can complete a rental request in under 2 minutes.
- At least 2 admin and 3 user demo accounts, plus one group with mixed permissions, available on the live site.
- RBAC rules (401, 403, 404, ban, group flags) demonstrated manually on the live site with the demo accounts.

## 10. Assumptions and Constraints

- The stack stays React with TypeScript and FastAPI. The database is a hosted Supabase PostgreSQL instance.
- Only what is live on the deployed Vercel URLs counts; localhost is for development only.
- Single shop/location. Currency, late fee per day and maximum rental days are configured through environment variables.
- Payments are recorded manually (deposit received: yes/no).
- Demo accounts and data contain no real personal information. Passwords are never committed to the repository or README.

## 11. Risks

| Risk | Mitigation |
|---|---|
| Very short timeline (viva 26 Nov, submission 28 Nov) | Build security and admin features first; keep the gear/rental domain minimal; defer all Could-Have items. |
| Security mistakes (RBAC scattered, token handling) | One RBAC module, server-side checks, startup route-policy check, automated pytest auth/RBAC suite (`backend/tests/test_auth_rbac.py`), and manual 401/403/404 checks. |
| Availability logic bugs | Centralize the date-overlap check in one service and check it manually with overlapping dates. |
| Serverless limits (cold starts, no shared memory) | DB-backed sessions instead of in-memory state; NullPool for Supabase pooler. |
| SPA deep links and cookies failing on Vercel | Same-origin `/api` rewrite, SPA fallback to `index.html`, verify on live URL early. |
| Code the author cannot explain in the viva | Keep modules small and layered; document the design (this PRD, SRS, TDD). |

## 12. Milestones

| Milestone | Deliverable | Target |
|---|---|---|
| M1 | Project idea and name finalized (GearLoop) | Done |
| M2 | PRD, SRS, TDD in `docs/`; categories CRUD, Supabase and Vercel rewrite set up | Done / updated 24 Nov |
| M3 | Users, argon2 + pepper, login/register, JWT, refresh sessions, RBAC module, audit log; protect categories | Done (28 Nov 2026) |
| M4 | Gear, rentals, groups with permissions; admin dashboard APIs and pages; seed data | Done (28 Nov 2026) |
| Viva | Code defence viva (JWT flow, RBAC module, random code) | Done |
| M5 | Live deployment verified on Vercel, README with test accounts, automated pytest suite | Done (28 Nov 2026) |
| M6 | `docs/FINAL_REPORT.md` (PRD, SRS and TDD of the finished work) and its PDF with screenshots (user side, admin dashboard, request denied by RBAC, expired token rejected, activity log); 5–8 minute video on the live URL; final submission form | In progress (by 28 Nov 2026) |
