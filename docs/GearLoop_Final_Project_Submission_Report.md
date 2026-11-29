![IUB logo](media/image1.png)

# Independent University, Bangladesh

**CSE309 Web Application & Internet**

**Final Project Submission Report**

Submitted by:

**Name**: Abu Bakar Siddique

**Student ID**: 2222678

**Section**: 05

**Team Number**: 10

**Project Title**: GearLoop — Sports and Outdoor Gear Rental Management System

**Vercel URL**: https://gearloop-rouge.vercel.app

**GitHub Repository**: https://github.com/NitolSiddique/GearLoop

**Submitted To**:

**Sayef Reyadh**

Adjunct Lecturer

Department of Computer Science & Engineering

Independent University, Bangladesh

Semester: Autumn 2026

Date of Submission: 28 November 2026

---

## Table of Contents

- [1. Executive Summary](#1-executive-summary)
  - [1.1 Project overview](#11-project-overview)
  - [1.2 What was built since the mid assessment](#12-what-was-built-since-the-mid-assessment)
  - [1.3 Live links](#13-live-links)
- [Part A. Product Requirements (PRD)](#part-a-product-requirements-prd)
  - [A1. Problem Statement](#a1-problem-statement)
  - [A2. Users and Roles](#a2-users-and-roles)
  - [A3. Goals and Success Measures](#a3-goals-and-success-measures)
  - [A4. Scope and Non-Goals](#a4-scope-and-non-goals)
  - [A5. User Stories](#a5-user-stories)
- [Part B. Software Requirements (SRS)](#part-b-software-requirements-srs)
  - [B1. Introduction](#b1-introduction)
  - [B2. Functional Requirements](#b2-functional-requirements)
  - [B3. Non-Functional Requirements](#b3-non-functional-requirements)
  - [B4. Roles and Permission Matrix](#b4-roles-and-permission-matrix)
  - [B5. Use Cases](#b5-use-cases)
  - [B6. Acceptance Criteria](#b6-acceptance-criteria)
  - [B7. Traceability Matrix](#b7-traceability-matrix)
- [Part C. Technical Design (TDD)](#part-c-technical-design-tdd)
  - [C1. Technology Stack](#c1-technology-stack)
  - [C2. System Architecture](#c2-system-architecture)
  - [C3. Backend and Frontend Structure](#c3-backend-and-frontend-structure)
  - [C4. Data Model](#c4-data-model)
  - [C5. API Design](#c5-api-design)
  - [C6. JWT Authentication Design](#c6-jwt-authentication-design)
  - [C7. RBAC Design](#c7-rbac-design)
  - [C8. Admin Dashboard Design](#c8-admin-dashboard-design)
  - [C9. Security Design and Threats](#c9-security-design-and-threats)
  - [C10. Deployment on Vercel](#c10-deployment-on-vercel)
  - [C11. Testing](#c11-testing)
- [Part D. Evidence: Screenshots of the Running Application](#part-d-evidence-screenshots-of-the-running-application)
  - [D1. User Side](#d1-user-side)
  - [D2. Security Behaviour](#d2-security-behaviour)
  - [D3. Admin Dashboard](#d3-admin-dashboard)
  - [D4. Deployment](#d4-deployment)
  - [D5. Tests](#d5-tests)
- [Part E. Project Management and Conclusion](#part-e-project-management-and-conclusion)
  - [E1. How to Run and Test](#e1-how-to-run-and-test)
  - [E2. GitHub Work](#e2-github-work)
  - [E3. Limitations](#e3-limitations)
  - [E4. Future Work](#e4-future-work)
  - [E5. Sources, Libraries and Tools](#e5-sources-libraries-and-tools)

## List of Tables

- Project links
- Users and roles
- Goals and success measures
- User stories
- Definitions
- Authentication, sessions and account
- Authorisation and RBAC
- Admin dashboard
- Audit log
- Domain requirements for gear, rentals and groups
- Non-functional requirements
- Endpoint groups by roles
- Group permissions
- Admin rules
- Use case descriptions
- Acceptance criteria
- Requirement traceability matrix
- Technology stack
- Database tables, columns, keys and indexes
- Complete API endpoint inventory
- Access-token claims
- Admin pages, endpoints, filters, actions and audit events
- Threats, defences and implementation locations
- Environment variable names and purpose
- Automated auth/RBAC tests and recorded results
- GitHub issues, pull requests and feature delivery
- Environment variables and local example values
- Sources, libraries and development tools

## List of Figures and Screenshots

- Figure 1: Use case diagram of GearLoop
- Figure 2: GearLoop application architecture
- Figure 3: GearLoop relational data model
- Figure 4: JWT login, protected request, refresh rotation and logout
- Figure 5: Server-side authorization sequence
- Figure 6: Admin dashboard pages and API groups
- Figure 7: Vercel and Supabase deployment layout
- S1: Signup / login validation error
- S2: Logged-in user rental list (own records only)
- S3: Profile and wrong-current-password rejection
- S4: Active sessions and revoke action
- S5: Group members and permission flags
- S6: RBAC-denied action with application message and 403 response
- S7: Expired access token and masked Authorization header
- S8: Refresh response and HttpOnly cookie attributes
- S9: Banned user rejected on the next request
- S10: Admin overview statistics
- S11: Admin users list with search, filters and pagination
- S12: Admin user detail, sessions and recent activity
- S13: Ban reason dialog and resulting banned state
- S14: Rental and group moderation with filters and bulk action
- S15: Activity log with filters and recorded events
- S16: Security view: failed logins by IP and account
- S17: CSV export downloaded and opened
- S18: Vercel frontend production project and domain
- S19: Vercel API service configuration and environment variable names
- S20: Live API documentation page
- S21: Automated pytest output

---

# 1. Executive Summary

## 1.1 Project overview

**GearLoop** is a secure, multi-user web application that lets a sports and outdoor gear rental shop manage its inventory and rentals. Customers register, browse the gear catalog, request rentals for a date range, and can form **rental groups** to share a booking with a team, where each member has different permissions. Admins approve, issue and receive back rentals, manage gear, and use a dashboard to manage users, moderate content, read the activity log and export CSV files.

**Stack:** React 19 with TypeScript (Vite) frontend, FastAPI (Python 3.12) backend with SQLModel, Supabase PostgreSQL database, deployed on Vercel.

## 1.2 What was built since the mid assessment

- **JWT authentication with refresh and logout:** 15-minute access tokens, a rotating httpOnly refresh cookie with reuse detection, real logout, session list and revoke, profile update and password change (Argon2id with a server-side pepper).

- **Role-based access control:** USER and ADMIN roles, one reusable permission module, ownership rules, group permissions (create, update, assign), owner-only group management, admin safety rules, and banned users rejected on the next request.

- **Admin dashboard:** statistics, users (search, filters, detail, ban and unban with reason, role change, session revoke, bulk actions), rental and group moderation, gear and category management, activity log, security view and CSV exports.

- **Audit logging and security:** an append-only audit log of 27 event types (user, IP, browser, time) and a security view of failed logins. Automatic brute-force lockout was **not** built (see Limitations).

- **Deployment on Vercel:** frontend and API on Vercel with a same-origin /api rewrite, Supabase PostgreSQL, API docs page, seed script with demo accounts, and a pytest suite (6 auth and RBAC tests, all passing).

## 1.3 Live links

Test account user IDs and passwords are not listed here; they are given in the Appendix of the PDF report.

**Table 1: Project links**

| **Item**                    | **Link**                                   |
|-----------------------------|--------------------------------------------|
| GitHub repository           | https://github.com/NitolSiddique/GearLoop  |
| Vercel frontend             | https://gearloop-rouge.vercel.app          |
| Live API                    | https://gearloop-rouge.vercel.app/api      |
| Live API documentation      | https://gearloop-rouge.vercel.app/api/docs |
| Video demo (5 to 8 minutes) |                                            |

# Part A. Product Requirements (PRD)

## A1. Problem Statement

Small sports and outdoor gear rental shops usually track inventory, bookings and returns on paper or in spreadsheets. Staff cannot see at a glance which tent or bike is free on which dates, so the same item gets double booked, items are lost or returned late without anyone noticing, and nobody can show who approved, handed out or changed what. A missing deposit, a disputed booking or a damaged item has no reliable record behind it.

Customers renting together, such as a trekking team or a club, have a second problem. There is no clear way to share responsibility for one booking: one person books and pays, others cannot adjust the order or decide who carries which item, and the shop cannot tell who is accountable. Because rentals involve contact details and deposits, one customer must also never be able to see or change another customer's data. Every double booking or untracked return costs the shop money and customer trust.

## A2. Users and Roles

**Table 2: Users and roles**

| **Role**     | **Who they are**                                                                      | **Main tasks**                                                                                                                                                                                                             | **Must never be able to**                                                                                 |
|--------------|---------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------|
| Visitor      | Anyone not logged in                                                                  | Browse and search the gear catalog, check availability for dates, register, log in                                                                                                                                         | See or change any rental, group, profile or admin data; request a rental                                  |
| User         | A registered customer (role USER)                                                     | Request, edit, cancel and delete own rentals; manage own profile and sessions; change password; create groups                                                                                                              | Read, edit or delete another user's rentals or sessions; approve own rental; use any admin function       |
| Group member | A user added to a group by its owner, with any mix of create, update and assign flags | View the group and its rentals; create group rentals (create); edit or cancel pending group rentals (update); assign items to members (assign)                                                                             | Rename or delete the group, add or remove members, change permissions; do anything a missing flag forbids |
| Group owner  | The user who created the group                                                        | Everything a member can do, plus rename or delete the group, add or remove members and set their permissions                                                                                                               | Act on groups they do not own or belong to                                                                |
| Admin        | Shop owner or manager (role ADMIN)                                                    | Manage gear and categories; approve, reject, issue and return rentals; view statistics; manage, ban and unban users and change roles; moderate and delete rentals and groups; read audit log and security view; export CSV | Change own role; ban themselves or another admin; approve or reject their own rental request              |

## A3. Goals and Success Measures

**Table 3: Goals and success measures**

| **ID** | **Goal**                                                      | **Measure (testable)**                                                                                                                                                                                                                  |
|--------|---------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| G1     | Secure sign-in with short-lived, verifiable tokens            | Access tokens expire within 15 minutes. A missing, malformed, tampered or expired token returns 401 on every protected endpoint (checked by an automated test). Passwords are stored only as Argon2id hashes with a server-side pepper. |
| G2     | Sessions are revocable and take effect immediately            | A user can list and revoke their own sessions. After logout, session revoke or a ban, the next request is rejected (401, or 403 for a banned account). Yes or no check on the live site.                                                |
| G3     | No user can read or change another user's data                | Requesting or deleting another user's rental returns 404 or 403, never the data (automated IDOR test). A user sees only their own rentals and groups in lists.                                                                          |
| G4     | Authorization is enforced on the server and cannot be skipped | 100% of non-public endpoints declare a permission or ownership policy; the application refuses to start if one does not. Group members without a flag receive 403. An admin cannot change their own role or ban another admin (403).    |
| G5     | Rentals are reliable and never double booked                  | An item that is already approved or issued for overlapping dates cannot be booked again (409). Rentals follow Pending, Approved or Rejected, Issued, Returned, with Cancelled possible. Maximum rental length is 14 days.               |
| G6     | Admins can supervise the shop and every action is traceable   | Login, failed login, logout, password change, ban, role change, delete and export each create an audit entry with user, IP, browser and time. Users, rentals and activity export to CSV with the active filters.                        |

## A4. Scope and Non-Goals

**In scope**

- Authentication: registration, login, short-lived access token, rotating refresh session, logout, profile update, password change, session list and revoke.

- Role-based access control with USER and ADMIN roles, ownership rules, rental groups with per-member permissions, and admin safety rules.

- Admin dashboard: statistics, user management, ban and unban, role change, bulk actions, moderation, audit log, security view, CSV exports.

- Domain features: public gear catalog with categories, search, filters and availability; multi-item rentals with date ranges, cost, deposit and late-fee calculation; rental lifecycle; shared group rentals with item assignment.

- Audit logging, input validation, consistent error responses, and live deployment on Vercel with a hosted Supabase database.

**Out of scope**

- Online payments (deposits and late fees are recorded, not charged) and email features, including password reset by email.

- Automatic brute-force lockout: omitted for lack of time; failed logins are logged and shown in the admin security view.

- Group ownership transfer, members leaving by themselves, account self-deletion, email change, staff role, reports, mobile apps, multiple branches, image upload and AI features.

**Assumptions and constraints**

- Current desktop and mobile browsers with cookies enabled; a single shop, with late fee per day, maximum rental days and timezone set by environment variables; demo data only, no real personal information.

- Hosting limits: Vercel serverless functions share no memory, so sessions are stored in the database; Supabase is reached through its connection pooler.

- Fixed course timeline (final submission 28 November 2026), so domain features were kept minimal and security features were built first.

## A5. User Stories

**Table 4: User stories**

| **ID** | **As a (role)** | **I want (action)**                                                                                                          | **So that (benefit)**                                                    |
|--------|-----------------|------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------|
| US-01  | Visitor         | browse and search the gear catalog by category and dates                                                                     | I can see what is available before I sign up                             |
| US-02  | Visitor         | register with my name, email and a strong password                                                                           | I can start renting gear                                                 |
| US-03  | User            | log in, stay logged in, log out, and change my password using my current password                                            | my account stays secure                                                  |
| US-04  | User            | see my active sessions and revoke any of them                                                                                | I can sign out a lost or unknown device                                  |
| US-05  | User            | request a rental of several items for a date range and edit or cancel it while pending                                       | I can plan a trip and change my mind                                     |
| US-06  | User            | see only my own rentals with status, deposit and late fee                                                                    | my bookings stay private                                                 |
| US-07  | User            | create a group and add members with chosen permissions                                                                       | my team can book gear together                                           |
| US-08  | Group owner     | rename or delete my group and add, remove or change members                                                                  | I stay in control of who can do what                                     |
| US-09  | Group member    | create group rentals, edit or cancel pending ones, or assign items to members, but only with the matching permission         | I can help my team without exceeding my rights                           |
| US-10  | Admin           | manage gear and categories, and approve or reject rentals, mark them issued and returned, and see overdue ones               | the catalog is accurate and every item is tracked from request to return |
| US-11  | Admin           | search and filter users, open a user's detail, ban or unban with a reason, change roles and revoke sessions                  | I can deal with abuse quickly                                            |
| US-12  | Admin           | see statistics, moderate rentals and groups (including bulk delete), read the activity log and security view, and export CSV | I can supervise the shop and investigate incidents                       |

# Part B. Software Requirements (SRS)

## B1. Introduction

**Purpose.** This part states exactly what GearLoop shall do. GearLoop is a web application with which users rent sports and outdoor gear, groups share rentals, and administrators approve rentals, manage users and review security events. Every requirement below describes the behaviour of the deployed version submitted for the CSE309 final project and can be tested; how the system is built is described in Part C.

**Intended readers.** The course instructor (assessment), the developer (implementation and tests) and anyone who checks the live application against the screenshots in Part D. Requirement IDs (for example FR-AUTH-08) are the same in B6, B7, the tests and the screenshots.

**Table 5: definitions**

| **Term**          | **Meaning in GearLoop**                                                                                                            |
|-------------------|------------------------------------------------------------------------------------------------------------------------------------|
| **JWT**           | JSON Web Token (RFC 7519): a signed token that carries claims. GearLoop signs with HS256.                                          |
| **Access token**  | Short-lived JWT (at most 15 minutes) sent as Authorization: Bearer. Claims: sub (user id), role, sid (session id), type, iat, exp. |
| **Refresh token** | Random opaque string in an httpOnly cookie, valid 7 days, stored only as a SHA-256 hash and replaced on every use.                 |
| **RBAC**          | Role-based access control: what a caller may do depends on the role, on ownership of a record and on group flags.                  |
| **Role**          | Label on the user record, USER or ADMIN; read from the database on every request.                                                  |
| **Permission**    | String such as rental:approve, granted to a role by the server-side map ROLE_PERMISSIONS. It is not stored in the token.           |
| **Group flags**   | can_create, can_update, can_assign: rights of one group member. The group owner holds all three implicitly.                        |
| **Audit log**     | Append-only table audit_logs of important events with actor, IP address, browser and time.                                         |

**References.** \[1\] RFC 7519, JSON Web Token. \[2\] RFC 8725, JSON Web Token Best Current Practices. \[3\] RFC 9106, Argon2. \[4\] OWASP ASVS 4.0, chapters V2 (Authentication), V3 (Session Management) and V4 (Access Control). \[5\] FastAPI documentation, Security (OAuth2 with password and bearer tokens). \[6\] GearLoop PRD (Part A) and Technical Design (Part C). \[7\] CSE309 Autumn 2026 final project requirements.

## B2. Functional Requirements

Status codes in brackets are returned by the running API. Protected endpoints answer 401 when the caller is not authenticated (FR-AUTH-08).

**Table 6: authentication, sessions and account (FR-AUTH)**

| **ID**     | **Requirement**                                                                                                                                                                                                                                                                               |
|------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| FR-AUTH-01 | The system shall let a visitor register with a full name (2–100 characters), a unique email stored in lower case (duplicate: 409) and an optional phone number, and shall give the new account the role USER.                                                                                 |
| FR-AUTH-02 | The system shall accept only passwords of 8–128 characters with at least one letter and one digit, and shall answer others with 422 and a field-level error list.                                                                                                                             |
| FR-AUTH-03 | The system shall store passwords only as argon2id hashes of an HMAC-SHA256 pre-hash keyed with a server-side pepper (PASSWORD_PEPPER), and shall never store or log a plaintext password.                                                                                                     |
| FR-AUTH-04 | The system shall authenticate a user by email and password, create a session (IP address, browser), set the refresh cookie, return an access token with the profile and permissions, and write login.                                                                                         |
| FR-AUTH-05 | The system shall answer an unknown email and a wrong password with the same 401 message (“Invalid email or password”), take equal time for both, and write login_failed with attempted email, IP and browser.                                                                                 |
| FR-AUTH-06 | The system shall refuse login to a banned account with 403 “Account is banned” and shall not create a session.                                                                                                                                                                                |
| FR-AUTH-07 | The system shall issue access tokens as HS256 JWTs with the claims sub, role, sid, type, iat, exp, valid at most 15 minutes (default 15; a setting outside 1–15 stops the application), signed with JWT_SECRET_KEY (at least 32 characters).                                                  |
| FR-AUTH-08 | The system shall verify signature, expiry, required claims and type of the token on every protected request, accept only HS256, and answer a missing, malformed, tampered or expired token with 401 and WWW-Authenticate: Bearer.                                                             |
| FR-AUTH-09 | The system shall then load the user and the session from the database on every protected request: a missing user, or a missing, revoked or expired session gives 401; a banned user gives 403.                                                                                                |
| FR-AUTH-10 | The system shall send the refresh token (48 random bytes) only in an httpOnly, SameSite=Lax cookie (Secure in production) for the path /api/v1/auth, valid 7 days, and store only its SHA-256 hash.                                                                                           |
| FR-AUTH-11 | The system shall rotate the refresh token on every POST /api/v1/auth/refresh (new cookie, old value invalid, expiry extended by 7 days) and return a new access token.                                                                                                                        |
| FR-AUTH-12 | The system shall treat an already rotated refresh token presented more than 10 seconds after rotation as theft: revoke the session, write refresh_reuse_detected, answer 401. Within the 10-second grace window it shall answer 401 “Refresh token was just rotated, retry” without revoking. |
| FR-AUTH-13 | The system shall let a user log out: the current session is revoked on the server (its access token stops working at once), the cookie is cleared and logout is written (204).                                                                                                                |
| FR-AUTH-14 | The system shall let a user list their active sessions (browser, IP, created, last used, current) and revoke one own session or all others; another user’s session id gives 404; each revocation writes session_revoke.                                                                       |
| FR-AUTH-15 | The system shall let a user view their profile (with role and permissions) and update full name and phone; the email cannot be changed.                                                                                                                                                       |
| FR-AUTH-16 | The system shall change a password only if the current password is correct (else 400 and password_change_failed) and the new one meets FR-AUTH-02 and differs (400); on success it revokes all other sessions and writes password_change.                                                     |
| FR-AUTH-17 | The system shall keep the access token in browser memory only, show a loading state while the session is restored (no flash of guest content), refresh once and retry on a 401, and log the user out with a message if refresh fails or the account is banned.                                |

Automatic account lockout after repeated failed logins is not implemented in this version. Failed logins are recorded and shown to admins instead (FR-AUTH-05, FR-ADM-12); the gap is listed in E3.

**Table 7: authorisation and RBAC (FR-RBAC)**

| **ID**     | **Requirement**                                                                                                                                                                                                                                       |
|------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| FR-RBAC-01 | The system shall support exactly two roles, USER (default) and ADMIN, stored on the user record, and shall take the role for every authorisation decision from the database, never from the token, so that a role change applies on the next request. |
| FR-RBAC-02 | The system shall define the 24 permission constants, the role-to-permission map and the check require_permission(...) in one module (app/rbac) that every protected route uses.                                                                       |
| FR-RBAC-03 | The system shall refuse to start if any route is neither on the public allow-list nor protected by an authentication or permission dependency.                                                                                                        |
| FR-RBAC-04 | The system shall answer missing or invalid authentication with 401 and a missing permission with 403 “Not enough permissions”.                                                                                                                        |
| FR-RBAC-05 | The system shall show a user only their own rentals and those of their groups (admins see all through rental:read:all); lists are filtered by owner in the query, and a record the caller may not see gives 404.                                      |
| FR-RBAC-06 | The system shall let only the owner (for group rentals also a member with update) edit a rental, those or an admin cancel it, and only the owner delete it; a visible record with a disallowed action gives 403.                                      |
| FR-RBAC-07 | The system shall make a group visible only to its owner and members (others: 404; admins: read-only view) and shall give members the flags create, update and assign; the owner holds all three implicitly.                                           |
| FR-RBAC-08 | The system shall let only the group owner rename or delete the group, add or remove members and change member flags; a member gets 403, a non-member 404.                                                                                             |
| FR-RBAC-09 | The system shall prevent an admin from changing their own role, banning themselves or another admin, and approving or rejecting their own rental (403).                                                                                               |
| FR-RBAC-10 | The system shall reject a banned user on the very next request, even with a still-valid access token (403 “Account is banned”).                                                                                                                       |
| FR-RBAC-11 | The system shall show frontend routes, menu items and buttons only for permissions the signed-in user holds and redirect others to a 403 page; the backend checks remain the source of truth.                                                         |

**Table 8: admin dashboard (FR-ADM)**

| **ID**    | **Requirement**                                                                                                                                                                                                                  |
|-----------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| FR-ADM-01 | The system shall protect every /api/v1/admin endpoint with explicit admin permissions (anonymous: 401, USER: 403) and show the admin pages only to users holding the matching permission.                                        |
| FR-ADM-02 | The system shall show an overview: total and banned users, rentals, groups, new ones in the last 7 days, rentals by status, active sessions and failed logins in the last 24 hours.                                              |
| FR-ADM-03 | The system shall list users with search (name or email), filters (role, active or banned), sorting (created, name, email) and pagination.                                                                                        |
| FR-ADM-04 | The system shall show a user detail: profile, ban status and reason, 20 latest rentals and count, groups, active sessions and 20 latest activity entries, never a password hash.                                                 |
| FR-ADM-05 | The system shall ban a user with a mandatory reason (3–500 characters), revoke all of that user’s sessions in the same transaction and write ban; unban writes unban. Banning a banned or unbanning an active user gives 409.    |
| FR-ADM-06 | The system shall let an admin change another user’s role between USER and ADMIN (same role: 409; own role: 403) and write role_change with the old and new role.                                                                 |
| FR-ADM-07 | The system shall let an admin revoke all active sessions of any user and write session_revoke.                                                                                                                                   |
| FR-ADM-08 | The system shall ban or unban up to 100 users per request in one transaction and return the applied ids and the skipped ids with a reason each (self, admin, unknown, already in that state).                                    |
| FR-ADM-09 | The system shall let admins list all rentals (status, date range, owner, group, search) and all groups (search, owner) with pagination for moderation.                                                                           |
| FR-ADM-10 | The system shall let admins soft-delete one or many rentals or groups (up to 100), cancel the PENDING and APPROVED rentals of a deleted group, skip records already deleted, and write delete per record.                        |
| FR-ADM-11 | The system shall show the audit log newest first, paginated (size at most 100), with filters for event types, user, IP prefix, success, date range (shop timezone) and free text.                                                |
| FR-ADM-12 | The system shall show failed logins grouped by IP address and by account (count, distinct accounts or IPs, last attempt) for 1–720 hours (default 24), at most 50 rows each.                                                     |
| FR-ADM-13 | The system shall export users, rentals and activity as CSV with the list filters (at most 50,000 rows), neutralise cells starting with =, +, -, @, tab or carriage return, and write export with dataset, filters and row count. |

**Table 9: audit log (FR-AUD)**

| **ID**    | **Requirement**                                                                                                                                                                                                                                                                                                                                                                                                                           |
|-----------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| FR-AUD-01 | The system shall write an audit event for: register, login, login_failed, logout, refresh_reuse_detected, session_revoke, password_change, password_change_failed, ban, unban, role_change, export, delete, category_change, gear_change, group_create, group_rename, group_delete, member_change, rental_create, rental_update, rental_cancel, rental_approve, rental_reject, rental_issue, rental_return and rental_assign (27 events). |
| FR-AUD-02 | The system shall store with each entry the actor (empty for a failed login with an unknown email), action, entity type and id, success flag, IP address (first X-Forwarded-For entry, otherwise the socket address), browser, JSON details and a UTC timestamp, and shall offer no endpoint that changes or deletes entries.                                                                                                              |
| FR-AUD-03 | The system shall never write keys that contain password, token, hash, pepper or secret into the audit details.                                                                                                                                                                                                                                                                                                                            |

**Table 10: domain requirements for gear, rentals and groups (FR-GEAR, FR-RENT, FR-GRP)**

| **ID**     | **Requirement**                                                                                                                                                                                                                                                                                                          |
|------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| FR-GEAR-01 | The system shall let an admin create, rename and deactivate categories (unique name of 1–100 characters; duplicate: 409); deactivated categories are hidden and never hard-deleted, and anyone may list the active ones.                                                                                                 |
| FR-GEAR-02 | The system shall let an admin create and update gear (name, category, description, size or model, daily rate above 0, deposit of 0 or more, condition NEW/GOOD/FAIR/POOR, status AVAILABLE/MAINTENANCE/RETIRED), change its status and deactivate it (hidden, kept on existing rentals); each change writes gear_change. |
| FR-GEAR-03 | The system shall let anyone, including visitors, list active gear with filters for keyword, category, price range, status and availability for a date range (both dates required), sorted by name, daily rate or creation date, 20 per page by default and 100 at most.                                                  |
| FR-GEAR-04 | The system shall show any visitor a gear item’s details and its booked date ranges (APPROVED or ISSUED rentals that end today or later).                                                                                                                                                                                 |
| FR-RENT-01 | The system shall let a user holding rental:create request a rental of 1–20 distinct gear items for a start and an end date; the request gets the status PENDING and the requester is its owner.                                                                                                                          |
| FR-RENT-02 | The system shall reject a rental that starts before today (shop timezone SHOP_TIMEZONE, default Asia/Dhaka), ends before it starts, or exceeds MAX_RENTAL_DAYS (14) days (422), and items that are unknown or inactive (422) or not AVAILABLE (409).                                                                     |
| FR-RENT-03 | The system shall reject a new or edited rental (409, naming the item) when an item overlaps an APPROVED or ISSUED rental for the same dates; overlapping PENDING requests are allowed and are resolved at approval.                                                                                                      |
| FR-RENT-04 | The system shall compute total cost as the sum of daily rate × days (days = end − start + 1) and total deposit as the sum of deposits, copying rates and deposits onto the rental so later price changes do not alter it.                                                                                                |
| FR-RENT-05 | The system shall let a user list the rentals they created (personal and group) filtered by status, newest first, with pagination.                                                                                                                                                                                        |
| FR-RENT-06 | The system shall let the owner (or, for a group rental, a member with update) edit dates and items of a PENDING rental under FR-RENT-02 and FR-RENT-03; other statuses give 409.                                                                                                                                         |
| FR-RENT-07 | The system shall let the owner, a group member with update or an admin cancel a PENDING or APPROVED rental; other statuses give 409.                                                                                                                                                                                     |
| FR-RENT-08 | The system shall let an owner soft-delete their own rental when it is PENDING, REJECTED, CANCELLED or RETURNED (otherwise 409).                                                                                                                                                                                          |
| FR-RENT-09 | The system shall let an admin approve a PENDING rental that is not their own and whose start date has not passed, after re-checking item status and overlap under a row lock on the gear items.                                                                                                                          |
| FR-RENT-10 | The system shall let an admin reject a PENDING rental that is not their own, with a mandatory reason of 3–500 characters.                                                                                                                                                                                                |
| FR-RENT-11 | The system shall let an admin mark an APPROVED rental as ISSUED, recording notes and whether the deposit was received.                                                                                                                                                                                                   |
| FR-RENT-12 | The system shall let an admin mark an ISSUED rental RETURNED with an optional return date (not in the future) and notes, and store a late fee of LATE_FEE_PER_DAY (default 5) × days after the end date.                                                                                                                 |
| FR-RENT-13 | The system shall allow only the transitions PENDING to APPROVED, REJECTED or CANCELLED; APPROVED to ISSUED or CANCELLED; ISSUED to RETURNED. Any other transition gives 409.                                                                                                                                             |
| FR-RENT-14 | The system shall let an admin list all rentals with filters and list overdue rentals (ISSUED with an end date before today), which are flagged is_overdue.                                                                                                                                                               |
| FR-GRP-01  | The system shall let a user create a group (name of 3–60 characters, unique per owner ignoring case, optional description up to 500 characters) and make the creator its owner.                                                                                                                                          |
| FR-GRP-02  | The system shall let the owner add a member by email with the flags create, update, assign, change the flags and remove the member (clearing that member’s assignments); an unknown email gives 404, a duplicate or the owner 409.                                                                                       |
| FR-GRP-03  | The system shall let a user list the groups they own or belong to with their role and flags, and view a group with its members.                                                                                                                                                                                          |
| FR-GRP-04  | The system shall let the owner or a member with create request a rental for the group, and let the owner and every member view the group’s rentals; group rentals follow FR-RENT-01 to FR-RENT-13.                                                                                                                       |
| FR-GRP-05  | The system shall let the owner or a member with assign assign each item of a PENDING, APPROVED or ISSUED group rental to the owner or a member, or clear it; an outside assignee gives 422, a personal rental 409.                                                                                                       |
| FR-GRP-06  | The system shall let the owner delete a group (soft delete) only while it has no APPROVED or ISSUED rentals (409) and shall cancel its PENDING rentals.                                                                                                                                                                  |

## B3. Non-Functional Requirements

**Table 11: non-functional requirements**

| **ID**      | **Requirement (measurable)**                                                                                                                                                                                                                                     | **How it is checked**                             |
|-------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------|
| NFR-SEC-01  | JWT_SECRET_KEY, PASSWORD_PEPPER and DATABASE_URL (required on Vercel) exist only as environment variables; the repository holds only .env.example. The application stops at startup if a required secret is missing or the JWT key has fewer than 32 characters. | Start without the variable; search the repository |
| NFR-SEC-02  | A failed login gives one generic message, “Invalid email or password”, for an unknown email and a wrong password.                                                                                                                                                | Test T1                                           |
| NFR-SEC-03  | All input is validated on the server with typed schemas; invalid input returns 422 with {detail, errors\[\]}; unexpected errors return a generic 500 with no stack trace or SQL.                                                                                 | Smoke scripts SA, SM; code review                 |
| NFR-SEC-04  | Browser access is limited by CORS to the single origin FRONTEND_ORIGIN; the refresh cookie is httpOnly, SameSite=Lax and Secure in production.                                                                                                                   | Smoke script SA (cookie flags)                    |
| NFR-SEC-05  | All database access uses parameterised ORM queries; no SQL is built from user text.                                                                                                                                                                              | Code review                                       |
| NFR-PERF-01 | Every list endpoint is paginated (default 20, maximum 100; size 101 gives 422); CSV exports are capped at 50,000 rows.                                                                                                                                           | Smoke scripts SD, SM                              |
| NFR-PERF-02 | Target: typical list and search responses in under 500 ms, not counting serverless cold start and the password hash.                                                                                                                                             | Target only; not formally measured                |
| NFR-USE-01  | The layout is responsive (CSS breakpoints from 420 to 760 px); all 19 pages that load data show a loading, error or empty state.                                                                                                                                 | Manual check on desktop and phone width           |
| NFR-REL-01  | Data persists after a restart or redeploy because it is kept in PostgreSQL (Supabase), not in server memory; rentals and groups are soft-deleted, gear and categories deactivated.                                                                               | Manual: reload after redeploy                     |
| NFR-REL-02  | Multi-step changes (ban with session revocation and audit entry, bulk actions, rental approval) are committed in one transaction.                                                                                                                                | Code review; smoke script SM                      |
| NFR-MAIN-01 | One RBAC module (app/rbac); routers hold only the access policy and the business rules live in each feature’s service.py; the frontend uses strict TypeScript and one typed API client.                                                                          | Code review                                       |
| NFR-MAIN-02 | Automated tests: 6 pytest tests for authentication and RBAC (python -m pytest in backend) plus three smoke scripts.                                                                                                                                              | Tests T1–T6: 6 passed                             |
| NFR-DEP-01  | The application runs on Vercel with a Supabase database, is configured only through environment variables, and a seed script creates demo accounts and data.                                                                                                     | Live URL; seed script                             |

## B4. Roles and Permission Matrix

The matrix matches the implementation: roles come from ROLE_PERMISSIONS, ownership from rbac/ownership.py and group rights from rbac/groups.py. A visitor gets 401 on every protected endpoint, a user without the permission 403, and a record that is not visible 404. The Admin column describes an admin who is not a member of the group in question.

**Table 12: endpoint groups by roles**

| **Endpoint group**                                                                       | **Visitor** | **User** | **Group member**       | **Group owner** | **Admin**                      |
|------------------------------------------------------------------------------------------|-------------|----------|------------------------|-----------------|--------------------------------|
| Catalog: categories, gear list, detail, availability                                     | yes         | yes      | yes                    | yes             | yes                            |
| Register, login, refresh                                                                 | yes         | yes      | yes                    | yes             | yes                            |
| Own profile, password, sessions, logout (/auth/\*)                                       | no          | own      | own                    | own             | own                            |
| Create a personal rental (POST /rentals)                                                 | no          | yes      | yes                    | yes             | yes                            |
| Read a rental by id                                                                      | no          | own      | own + group’s          | own + group’s   | all                            |
| Edit a PENDING rental (PUT /rentals/{id})                                                | no          | own      | own; group’s if update | own + group’s   | own only                       |
| Cancel a rental (POST …/cancel)                                                          | no          | own      | own; group’s if update | own + group’s   | any                            |
| Delete a rental (DELETE /rentals/{id})                                                   | no          | own      | own                    | own             | own                            |
| Approve, reject, issue, return, overdue list                                             | no          | no       | no                     | no              | yes (not own: approve, reject) |
| Create group, list own groups                                                            | no          | yes      | yes                    | yes             | yes                            |
| View a group, its members and rentals                                                    | no          | no (404) | yes                    | yes             | yes, read-only                 |
| Create a group rental                                                                    | no          | no       | if create              | yes             | no (404)                       |
| Assign rental items to members                                                           | no          | no       | if assign              | yes             | no (404)                       |
| Rename or delete a group, manage members                                                 | no          | no       | no (403)               | yes             | no (404)                       |
| Create, update, deactivate gear and categories                                           | no          | no       | no                     | no              | yes                            |
| Admin dashboard: stats, users, ban, role, sessions, moderation, audit, security, exports | no          | no       | no                     | no              | yes                            |

**Table 13: group permissions**

| **Group right** | **Who holds it**                           | **What it allows**                                                                                                                                                              |
|-----------------|--------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **View**        | Owner and every member (no flag)           | GET /groups/{id}, GET /groups/{id}/rentals, and GET /rentals/{id} for group rentals                                                                                             |
| **create**      | Owner (implicit) and members with the flag | POST /groups/{id}/rentals: request a rental for the group                                                                                                                       |
| **update**      | Owner (implicit) and members with the flag | PUT /rentals/{id} (PENDING only) and POST /rentals/{id}/cancel for group rentals                                                                                                |
| **assign**      | Owner (implicit) and members with the flag | PUT /rentals/{id}/assignments: give each item to the owner or a member, or clear it                                                                                             |
| **Owner only**  | The owner; cannot be delegated             | PUT and DELETE /groups/{id}; add, change and remove members; deletion is refused (409) while APPROVED or ISSUED rentals exist; the owner cannot be added or removed as a member |

Demo data: the group “Himalaya Trek Crew” is owned by user1; user2 holds create and update; user3 holds assign.

**Table 14: admin rules**

| **Rule**                                                                            | **Response**                                                                                    | **Enforced in**                                        |
|-------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------|--------------------------------------------------------|
| An admin cannot change their own role                                               | 403 “You cannot change your own role”                                                           | admin/service.py: change_role                          |
| An admin cannot ban themselves or another admin (bulk ban skips them with a reason) | 403 “You cannot ban yourself” / “Admins cannot ban another admin”                               | admin/service.py: \_ban_blocker                        |
| An admin cannot approve or reject their own rental                                  | 403                                                                                             | rentals/service.py: approve, reject                    |
| An admin may change another admin’s role (demote)                                   | Allowed; effective on the next request                                                          | admin/service.py: change_role                          |
| Rights inside a group (system admin, not a member)                                  | Read-only view of any group and its rentals; no create, update, assign or owner action (404)    | rbac/groups.py: get_group_access                       |
| Extra moderation rights of an admin                                                 | Cancel any PENDING or APPROVED rental; soft-delete any rental or group; every action is audited | rental:cancel:any, rental:delete:any, group:delete:any |

## B5. Use Cases

Figure 1 shows the actors and the six use cases described in Table 15. Group member, group owner and admin are users with additional rights.

![Actors and six use cases of GearLoop](media/image2.png)

*Figure 1: use case diagram of GearLoop (Visitor, User, Group Owner, Group Member, Admin)*

**Table 15: use case descriptions**

| **UC-01 Log in and refresh the session** |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
|------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Actor**                                | Visitor, who becomes a User (admins use the same flow, also through /admin/login).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| **Preconditions**                        | The account exists and is not banned.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| **Main flow**                            | 1\) The visitor enters email and password on the Login page. 2) The browser sends POST /api/v1/auth/login. 3) The server checks the password (pepper and argon2id), creates a session with IP and browser, sets the httpOnly refresh cookie, returns a 15-minute access token and the profile with permissions, and writes login. 4) The app keeps the token in memory and opens the home page. 5) After the token has expired a request returns 401; the app calls POST /auth/refresh once, receives a new access token and a rotated cookie, and repeats the request. |
| **Alternative and error flows**          | Wrong password or unknown email: 401 “Invalid email or password”, login_failed written. Banned account: 403 “Account is banned”. Malformed input: 422 with field errors. Refresh cookie missing, expired or revoked: 401 and the app logs the user out with “Your session expired, please log in again”. Old refresh token sent after the 10-second grace window: 401, session revoked, refresh_reuse_detected written.                                                                                                                                                 |
| **Postconditions**                       | An active session exists and the audit log holds the event; the user sees only pages allowed by their permissions.                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| **UC-02 Create a rental request**        |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| **Actor**                                | User with rental:create (admins too).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| **Preconditions**                        | Signed in; the gear items are active and AVAILABLE.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| **Main flow**                            | 1\) The user selects gear in the Catalog and opens New rental. 2) The user picks a start and an end date. 3) The app sends POST /api/v1/rentals. 4) The server validates the dates (today or later, end not before start, at most 14 days) and the items, and checks that no item overlaps an APPROVED or ISSUED rental. 5) It computes total cost and deposit, saves the rental as PENDING owned by the user and writes rental_create. 6) The app shows the rental detail.                                                                                             |
| **Alternative and error flows**          | No or expired token: 401. Invalid dates, unknown or duplicate item: 422. Item in MAINTENANCE or RETIRED, or already booked for these dates: 409 naming the item.                                                                                                                                                                                                                                                                                                                                                                                                        |
| **Postconditions**                       | A PENDING rental exists that only its owner and admins can read.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| **UC-03 Change a member’s permissions**  |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| **Actor**                                | Group owner.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| **Preconditions**                        | Signed in as the owner of the group; the person is already a member.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| **Main flow**                            | 1\) The owner opens the group page. 2) The owner switches create, update or assign for a member. 3) The app sends PATCH /api/v1/groups/{id}/members/{user_id}. 4) The server confirms ownership, saves the three flags and writes member_change. 5) The page shows the new flags.                                                                                                                                                                                                                                                                                       |
| **Alternative and error flows**          | A member who is not the owner: 403 “Only the group owner can do this”. Non-member or deleted group: 404. The user is not in the group: 404. Invalid body: 422. No token: 401.                                                                                                                                                                                                                                                                                                                                                                                           |
| **Postconditions**                       | The new flags apply from that member’s next request.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| **UC-04 Denied action**                  |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| **Actor**                                | Group member (example); the same applies to any signed-in user.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| **Preconditions**                        | Signed in as user2, a member of “Himalaya Trek Crew” with create and update, who is not the owner.                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| **Main flow**                            | 1\) user2 tries to rename the group (PUT /api/v1/groups/{id}). 2) The server validates the token and loads the user and the session. 3) The server finds user2’s group access: member, not owner. 4) require_owner raises 403 “Only the group owner can do this”. 5) The app shows the message and the browser network tab shows the 403 response.                                                                                                                                                                                                                      |
| **Alternative and error flows**          | A USER calls an admin endpoint: 403 “Not enough permissions”. A record the user may not see (another user’s rental, a group they are not in): 404. No or invalid token: 401.                                                                                                                                                                                                                                                                                                                                                                                            |
| **Postconditions**                       | No data changes. No audit entry is written for 401, 403 or 404 responses (FR-AUD-01 lists the events that are logged).                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| **UC-05 Ban a user**                     |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| **Actor**                                | Admin with user:ban.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| **Preconditions**                        | Signed in as admin; the target is a USER who is not banned.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| **Main flow**                            | 1\) The admin opens Users (or the user detail) and chooses Ban. 2) The admin enters a reason of 3–500 characters and confirms. 3) The app sends POST /api/v1/admin/users/{id}/ban. 4) The server applies the safety rules, sets the ban fields, revokes all sessions of the user and writes ban, in one transaction. 5) The page shows the banned state and the reason. 6) The banned user’s next request, even with a valid access token, returns 403 “Account is banned”; login also returns 403.                                                                     |
| **Alternative and error flows**          | Target is the admin themselves or another admin: 403. Already banned: 409. Unknown id: 404. Reason shorter than 3 characters: 422. Caller is not an admin: 403.                                                                                                                                                                                                                                                                                                                                                                                                         |
| **Postconditions**                       | The user is banned and has no active session; the ban event records actor, target and reason.                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| **UC-06 Read the audit log**             |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| **Actor**                                | Admin with audit:read (and export:read for CSV).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| **Preconditions**                        | Signed in as admin.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| **Main flow**                            | 1\) The admin opens Audit log. 2) The app sends GET /api/v1/admin/audit?page=1&size=20 and shows the events newest first. 3) The admin sets filters (event types, user id, IP, success, date range, search) and the app reloads from page 1. 4) Optionally the admin chooses Export CSV, which calls GET /api/v1/admin/export/activity.csv with the same filters.                                                                                                                                                                                                       |
| **Alternative and error flows**          | Not an admin: 403; no token: 401. Invalid filter value (bad date, size above 100): 422. No matching events: the page shows an empty state.                                                                                                                                                                                                                                                                                                                                                                                                                              |
| **Postconditions**                       | The log is unchanged (read-only); an export writes one export event with filters and row count.                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |

## B6. Acceptance Criteria

Each criterion is written as Given, When, Then. “Test” uses the keys listed in B7.

**Table 16: acceptance criteria**

| **ID** | **Requirement** | **Given**                                                                        | **When**                                           | **Then**                                                                             | **Test** |
|--------|-----------------|----------------------------------------------------------------------------------|----------------------------------------------------|--------------------------------------------------------------------------------------|----------|
| AC-01  | FR-AUTH-08      | an access token that is expired, has altered signature characters, or is missing | the caller requests GET /auth/me                   | 401 in every case; no user data is returned                                          | T2       |
| AC-02  | FR-AUTH-05      | an existing email with a wrong password, and an unknown email                    | each logs in                                       | both get 401 “Invalid email or password”; login_failed is written                    | T1, SA   |
| AC-03  | FR-RBAC-05      | user1 owns a personal rental                                                     | user2 requests it by id, or sends DELETE for it    | 404 both times; the rental is unchanged                                              | T3       |
| AC-04  | FR-RBAC-08      | user2 is a member with create and update and is not the owner                    | user2 renames or deletes the group                 | 403 “Only the group owner can do this”                                               | T4       |
| AC-05  | FR-GRP-04       | user3 is a member without create                                                 | user3 posts a group rental                         | 403 naming the missing permission                                                    | SD       |
| AC-06  | FR-RBAC-04      | a signed-in USER                                                                 | the user calls any /admin endpoint                 | 403 “Not enough permissions” (all 20 admin endpoints probed)                         | SM       |
| AC-07  | FR-RBAC-10      | an admin bans user3 who holds a valid token                                      | user3 calls GET /auth/me, then logs in             | 403 both times; sessions are revoked                                                 | T6       |
| AC-08  | FR-RBAC-09      | admin1 and admin2 are admins                                                     | admin1 bans admin2, or changes own role            | 403 both times (“Admins cannot ban another admin”)                                   | T5       |
| AC-09  | FR-AUTH-12      | a refresh token was rotated more than 10 seconds ago                             | the old token is sent again                        | 401, session revoked, refresh_reuse_detected written, access token now 401           | SA       |
| AC-10  | FR-RENT-03      | a kayak is APPROVED for days 10–12                                               | another user requests it for days 11–13            | 409 naming the kayak                                                                 | SD       |
| AC-11  | FR-RENT-12      | an ISSUED rental 3 days past its end date                                        | an admin marks it returned                         | status RETURNED and late fee 15 (3 × 5)                                              | SD       |
| AC-12  | FR-ADM-13       | an admin filters users by role ADMIN                                             | the admin exports users.csv                        | only matching rows; formula cells get a leading '; export is written                 | SM       |
| AC-13  | FR-AUTH-16      | a signed-in user                                                                 | changes the password with a wrong current password | 400 “Current password is incorrect”; password_change_failed written; nothing changes | SA       |

## B7. Traceability Matrix

Table 17 links every requirement to the endpoint or screen that implements it, the test that checks it and the screenshot (Part D) that shows it. A dash means that no screenshot is required for the requirement. “Manual” means there is no automated test.

**Test key.** T1 test_login_success_and_failure, T2 test_token_rejection_missing_tampered_expired, T3 test_rbac_rental_ownership_idor, T4 test_rbac_group_owner_only_actions, T5 test_rbac_admin_safety_self_role_and_ban_admin, T6 test_rbac_banned_user_rejected_on_next_request (pytest, backend/tests/test_auth_rbac.py; result on 28 November 2026: 6 passed in 4.09 s, screenshot S21). SA, SD, SM: the assert-based scripts smoke_auth.py, smoke_domain.py, smoke_admin.py in backend/scripts, run by hand on a temporary database.

**Table 17: requirement, endpoint or screen, test, screenshot**

| **Requirement** | **Endpoint or screen**                                                                          | **Test**   | **Screenshot** |
|-----------------|-------------------------------------------------------------------------------------------------|------------|----------------|
| FR-AUTH-01      | POST /auth/register; Register page                                                              | SA         | S1             |
| FR-AUTH-02      | POST /auth/register (422); Register page                                                        | SA         | S1             |
| FR-AUTH-03      | security.hash_password (register, login, change password)                                       | T1, SA     | —              |
| FR-AUTH-04      | POST /auth/login; Login page, /admin/login                                                      | T1, SA     | S1             |
| FR-AUTH-05      | POST /auth/login (401)                                                                          | T1, SA     | S16            |
| FR-AUTH-06      | POST /auth/login (403)                                                                          | T6, SA, SM | S9             |
| FR-AUTH-07      | security.create_access_token; login and refresh responses                                       | SA         | S7             |
| FR-AUTH-08      | deps.get_current_auth on every protected route                                                  | T2, SA     | S7             |
| FR-AUTH-09      | deps.get_current_auth (user, ban and session checks)                                            | T6, SA     | S9             |
| FR-AUTH-10      | Refresh cookie set by login and refresh                                                         | T1, SA     | S8             |
| FR-AUTH-11      | POST /auth/refresh                                                                              | SA         | S8             |
| FR-AUTH-12      | POST /auth/refresh (reuse detection)                                                            | SA         | —              |
| FR-AUTH-13      | POST /auth/logout; NavBar                                                                       | SA         | —              |
| FR-AUTH-14      | GET /auth/sessions, DELETE /auth/sessions/{id}, POST /auth/sessions/revoke-others; Profile page | SA         | S4             |
| FR-AUTH-15      | GET, PUT /auth/me; Profile page                                                                 | SA         | S3             |
| FR-AUTH-16      | POST /auth/change-password; Profile page                                                        | SA         | S3             |
| FR-AUTH-17      | services/client.ts, AuthContext, ProtectedRoute                                                 | Manual     | S7, S8         |
| FR-RBAC-01      | rbac/permissions.py; PATCH /admin/users/{id}/role                                               | SM         | S12            |
| FR-RBAC-02      | require_permission in rbac/permissions.py                                                       | SA, SM     | —              |
| FR-RBAC-03      | assert_route_policies in main.py startup                                                        | all pytest | —              |
| FR-RBAC-04      | All protected routes                                                                            | T2, SA, SM | S6, S7         |
| FR-RBAC-05      | GET /rentals/me, GET /rentals/{id}; My Rentals, Rental Detail                                   | T3, SD     | S2             |
| FR-RBAC-06      | PUT, DELETE /rentals/{id}, POST /rentals/{id}/cancel                                            | T3, SD     | S6             |
| FR-RBAC-07      | GET /groups, GET /groups/{id}; Groups, Group Detail                                             | SD         | S5             |
| FR-RBAC-08      | PUT, DELETE /groups/{id}, /groups/{id}/members…; Group Detail                                   | T4, SD     | S6             |
| FR-RBAC-09      | admin/service.py; rentals/service.py approve and reject                                         | T5, SM, SD | —              |
| FR-RBAC-10      | deps.get_current_auth (ban check)                                                               | T6, SA, SM | S9             |
| FR-RBAC-11      | ProtectedRoute, NavBar, 403 page                                                                | Manual     | S6             |
| FR-ADM-01       | /api/v1/admin/\*; all Admin pages                                                               | SM         | S10            |
| FR-ADM-02       | GET /admin/stats; Admin Overview                                                                | SM         | S10            |
| FR-ADM-03       | GET /admin/users; Admin Users                                                                   | SM         | S11            |
| FR-ADM-04       | GET /admin/users/{id}; Admin User Detail                                                        | SM         | S12            |
| FR-ADM-05       | POST /admin/users/{id}/ban, …/unban; ban dialog                                                 | T6, SM     | S13            |
| FR-ADM-06       | PATCH /admin/users/{id}/role; Admin User Detail                                                 | T5, SM     | S12            |
| FR-ADM-07       | DELETE /admin/users/{id}/sessions; Admin User Detail                                            | SM         | S12            |
| FR-ADM-08       | POST /admin/users/bulk-ban, bulk-unban; Admin Users                                             | SM         | S11            |
| FR-ADM-09       | GET /admin/rentals, GET /admin/groups; Admin Rentals, Admin Groups                              | SM         | S14            |
| FR-ADM-10       | DELETE /admin/rentals/{id}, /admin/groups/{id}, …/bulk-delete                                   | SM         | S14            |
| FR-ADM-11       | GET /admin/audit; Admin Audit                                                                   | SM         | S15            |
| FR-ADM-12       | GET /admin/security; Admin Security                                                             | SM         | S16            |
| FR-ADM-13       | GET /admin/export/users.csv, rentals.csv, activity.csv                                          | SM         | S17            |
| FR-AUD-01       | audit.log_event calls in all services                                                           | SA, SD, SM | S15            |
| FR-AUD-02       | audit_logs table; no update or delete endpoint                                                  | SM         | S15            |
| FR-AUD-03       | audit/service.py: log_event key filter                                                          | SA         | —              |
| FR-GEAR-01      | /categories endpoints; Admin Categories                                                         | SA         | —              |
| FR-GEAR-02      | POST, PUT, PATCH, DELETE /gear; Admin Gear                                                      | SD         | —              |
| FR-GEAR-03      | GET /gear; Catalog                                                                              | SD         | —              |
| FR-GEAR-04      | GET /gear/{id}, GET /gear/{id}/availability; Gear Detail                                        | SD         | —              |
| FR-RENT-01      | POST /rentals; New Rental                                                                       | SD         | S2             |
| FR-RENT-02      | rentals/service.py: validate_dates, load_requestable_gear                                       | SD         | —              |
| FR-RENT-03      | rentals/availability.py: find_overlap                                                           | SD         | —              |
| FR-RENT-04      | rentals/service.py: \_price                                                                     | SD         | —              |
| FR-RENT-05      | GET /rentals/me; My Rentals                                                                     | SD         | S2             |
| FR-RENT-06      | PUT /rentals/{id}; Rental Detail                                                                | SD         | —              |
| FR-RENT-07      | POST /rentals/{id}/cancel; Rental Detail                                                        | SD         | —              |
| FR-RENT-08      | DELETE /rentals/{id}; My Rentals                                                                | SD         | —              |
| FR-RENT-09      | POST /rentals/{id}/approve; Admin Rentals                                                       | SD         | —              |
| FR-RENT-10      | POST /rentals/{id}/reject; Admin Rentals                                                        | SD         | —              |
| FR-RENT-11      | POST /rentals/{id}/issue; Admin Rentals                                                         | SD         | —              |
| FR-RENT-12      | POST /rentals/{id}/return; Admin Rentals                                                        | SD         | —              |
| FR-RENT-13      | rentals/service.py: TRANSITIONS, move_to                                                        | SD         | —              |
| FR-RENT-14      | GET /rentals, GET /rentals/overdue; Admin Rentals                                               | SD, SM     | S14            |
| FR-GRP-01       | POST /groups; Groups                                                                            | SD         | S5             |
| FR-GRP-02       | POST, PATCH, DELETE /groups/{id}/members…; Group Detail                                         | SD         | S5             |
| FR-GRP-03       | GET /groups, GET /groups/{id}; Groups, Group Detail                                             | SD         | S5             |
| FR-GRP-04       | GET, POST /groups/{id}/rentals; Group Detail                                                    | SD         | S5             |
| FR-GRP-05       | PUT /rentals/{id}/assignments; Group Detail                                                     | SD         | —              |
| FR-GRP-06       | DELETE /groups/{id}; Group Detail                                                               | SD, SM     | —              |

# Part C. Technical Design (TDD)

Purpose. This part explains how the submitted GearLoop application is structured and how its deployed implementation handles requests, data, authentication, permissions, administration, security and testing. The descriptions below were checked against the supplied ZIP and the GitHub main branch at commit 7f3ed4bf7eec2b5fe9749112e365fe5069a9342a (28 November 2026).

Implementation boundary. GearLoop is a browser-based single-page application with one FastAPI API service and a PostgreSQL database. The API is the authority for access decisions; the frontend permission checks only control navigation and presentation.

## C1. Technology Stack

The versions below are the versions recorded in the supplied local inspection context on 28 November 2026. Frontend package versions are resolved by package-lock.json; backend requirements are mostly range-based rather than fully pinned, so the installed backend versions should be treated as the inspected environment, not a guarantee that every deployment installs identical versions.

**Table 18: technology stack**

| **Component**                   | **Technology / inspected version**                                         | **Reason / use**                                                                                                                                         |
|---------------------------------|----------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Frontend UI**                 | React 19.3.0 + react-dom 19.3.0                                            | Component-based single-page UI for the public catalog, renter workflows and admin screens.                                                               |
| **Language and routing**        | TypeScript 7.0.2; React Router DOM 7.18.7                                  | Typed component and service contracts; client-side route composition and protected routes.                                                               |
| **Runtime and build**           | Node.js 26.13.0; Vite 8.3.2; native CSS                                    | Node provides the frontend build runtime; Vite builds the SPA and responsive styling is maintained in index.css without a separate UI component library. |
| **Backend runtime / API**       | Python 3.12.10 (project requires \>=3.10); FastAPI 0.165.0; Uvicorn 0.54.0 | FastAPI exposes REST routes and OpenAPI docs; Uvicorn serves the ASGI application locally and in the Vercel FastAPI service.                             |
| **ORM / validation**            | SQLModel 0.0.50; SQLAlchemy 2.1.9; Pydantic 2.14.4                         | SQLModel models and parameterized queries; Pydantic request/response validation.                                                                         |
| **Database driver / database**  | psycopg 3.3.9; Supabase PostgreSQL                                         | psycopg connects through the Supabase transaction pooler; local development can fall back to SQLite.                                                     |
| **Password and token security** | argon2-cffi 25.1.0; PyJWT 2.15.1                                           | Argon2id password hashing after HMAC-SHA256 pepper pre-hash; HS256 JWT access tokens.                                                                    |
| **Testing / hosting**           | pytest 9.2.0; Vercel                                                       | Backend auth/RBAC tests use pytest and an isolated SQLite database; Vercel hosts the frontend and API services.                                          |

## C2. System Architecture

The browser loads the React application from the Vercel frontend service. Requests under /api are routed by the root vercel.json to the FastAPI backend service; the application and API therefore share the deployed origin. The frontend does not connect directly to Supabase and does not contain a database key.

![](media/image3.png)

*Figure 2: GearLoop application architecture*

Browser to frontend. The browser requests the SPA entry page and static JavaScript, CSS and image assets from Vercel. React Router then changes screens client-side while API data is loaded through the shared API client.

Browser to API. Protected requests include an Authorization: Bearer access token held in JavaScript memory, while fetch uses credentials: include. The refresh cookie is HttpOnly, SameSite=Lax and scoped to /api/v1/auth, so browser JavaScript cannot read its value.

API to database. Feature services use SQLModel/SQLAlchemy sessions and the psycopg 3 driver to query PostgreSQL. In production the engine uses NullPool and prepare_threshold=None to work with the Supabase transaction pooler.

Audit writes. Security-sensitive operations call log_event() and add an audit_logs row to the same database transaction as the corresponding operation. The audit log is a table in PostgreSQL, not a separate logging server or external event bus.

## C3. Backend and Frontend Structure

The repository is split into backend and frontend projects. The backend follows feature modules with thin routers and service-layer business logic; the frontend separates pages, reusable components, API services, authentication state and TypeScript types.

**Backend folder tree (two levels)**

```
backend/
├── main.py # FastAPI app, middleware, router registration, lifespan
├── requirements.txt / requirements-dev.txt
├── app/
│ ├── admin/ # router.py, service.py, schemas.py
│ ├── audit/ # models.py, service.py
│ ├── auth/ # models.py, router.py, schemas.py, service.py
│ ├── categories/ # models.py, router.py, schemas.py, service.py
│ ├── gear/ # models.py, router.py, schemas.py, service.py
│ ├── groups/ # models.py, router.py, schemas.py, service.py
│ ├── rbac/ # permissions.py, ownership.py, groups.py
│ ├── rentals/ # models.py, router.py, schemas.py, service.py, availability.py
│ ├── users/ # models.py, schemas.py
│ ├── common.py, config.py, database.py, deps.py
│ ├── errors.py, security.py, seed.py
├── scripts/ # smoke_auth.py, smoke_domain.py, smoke_admin.py
└── tests/ # test_auth_rbac.py
```

**Frontend folder tree (two levels)**

```
frontend/
├── index.html, package.json, package-lock.json, vite.config.ts, vercel.json
└── src/
├── auth/ # AuthContext.tsx, ProtectedRoute.tsx
├── components/ # Layout, NavBar, DataTable, forms, dialogs, status UI
├── pages/public/ # catalog, gear detail, login, register, admin login
├── pages/user/ # rentals, groups, group detail, profile
├── pages/admin/ # overview, users, rentals, groups, gear, categories, audit, security
├── services/ # client.ts, auth, profile, gear, rentals, groups, admin, categories
├── types/ # user, gear, rental, group, admin, common
├── utils/ # gearImages.ts
├── App.tsx, main.tsx, index.css
```

Backend responsibilities. main.py creates the FastAPI application, configures CORS and exception handlers, registers feature routers and runs the startup route-policy assertion and SQLModel.metadata.create_all(). Each feature router declares its dependencies and delegates to the feature service. Database queries and business rules live in services; there is no separate repository directory or repository class layer in this version. security.py owns hashing and JWT helpers, deps.py loads the caller and session, and the rbac package centralizes role, ownership and group checks.

Frontend responsibilities. App.tsx maps URL paths to pages and wraps protected routes in ProtectedRoute. AuthContext restores the session and exposes user permissions; services contain fetch calls and response typing; components are reused by pages. client.ts keeps the access token in module memory, attaches it to requests and performs a single-flight refresh when a protected request returns 401.

## C4. Data Model

The database contains nine SQLModel tables. Primary keys are integer IDs except auth_sessions.id, which is a UUID. Foreign keys connect account, rental, gear, group and audit records; rental_items snapshots price and deposit values so later edits to a gear item do not rewrite an earlier booking.

![](media/image4.png)

*Figure 3: GearLoop relational data model (nine SQLModel tables)*

**Table 19: database tables, columns, keys and indexes**

| **Table**         | **Columns and types (principal fields)**                                                                                                                                                                                                                                                                                                                                                             | **Keys, constraints and indexes**                                                                                                                       |
|-------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------|
| **users**         | id INT PK; full_name VARCHAR(100); email VARCHAR(255); phone VARCHAR(20) NULL; password_hash TEXT; role VARCHAR(10); is_banned BOOL; ban_reason VARCHAR(500) NULL; banned_at TIMESTAMP NULL; banned_by INT NULL; last_login_at; created_at; updated_at.                                                                                                                                              | email UNIQUE + index; role and is_banned indexed; banned_by self-FK to users.id.                                                                        |
| **auth_sessions** | id UUID PK; user_id INT; token_hash VARCHAR(64); prev_token_hash VARCHAR(64) NULL; rotated_at NULL; ip VARCHAR(45); user_agent VARCHAR(300); created_at; last_used_at; expires_at; revoked_at NULL.                                                                                                                                                                                                  | user_id indexed; token_hash UNIQUE + index; prev_token_hash indexed; user_id FK to users.id.                                                            |
| **categories**    | id INT PK; name VARCHAR(100); description VARCHAR(1000) NULL; is_active BOOL; created_at; updated_at.                                                                                                                                                                                                                                                                                                | name UNIQUE + index; deactivation uses is_active rather than hard delete.                                                                               |
| **gear_items**    | id INT PK; category_id INT; name VARCHAR(120); description VARCHAR(2000) NULL; size_model VARCHAR(100) NULL; daily_rate DECIMAL(10,2); deposit_amount DECIMAL(10,2); condition VARCHAR(10); status VARCHAR(12); is_active BOOL; created_at; updated_at.                                                                                                                                              | category_id, name, status and is_active indexed; category_id FK to categories.id.                                                                       |
| **rentals**       | id INT PK; owner_id INT; group_id INT NULL; start_date DATE; end_date DATE; status VARCHAR(10); total_cost, total_deposit, late_fee DECIMAL(10,2); deposit_received BOOL; rejection_reason VARCHAR(500) NULL; issue_notes, return_notes VARCHAR(1000) NULL; approved_by, issued_by, returned_by, deleted_by INT NULL; issued_at, returned_at, cancelled_at, deleted_at NULL; created_at; updated_at. | owner_id, group_id, dates, status and deleted_at indexed; owner/group and actor fields reference users/groups.                                          |
| **rental_items**  | id INT PK; rental_id INT; gear_item_id INT; daily_rate_snapshot DECIMAL(10,2); deposit_snapshot DECIMAL(10,2); assigned_to INT NULL.                                                                                                                                                                                                                                                                 | rental_id and gear_item_id indexed; UNIQUE(rental_id, gear_item_id); FKs to rentals, gear_items and users.                                              |
| **groups**        | id INT PK; name VARCHAR(60); description VARCHAR(500) NULL; owner_id INT; deleted_at NULL; created_at; updated_at.                                                                                                                                                                                                                                                                                   | name and owner_id indexed; owner_id FK to users.id; duplicate active names are checked in service logic, not by a declared composite UNIQUE constraint. |
| **group_members** | id INT PK; group_id INT; user_id INT; can_create BOOL; can_update BOOL; can_assign BOOL; added_at.                                                                                                                                                                                                                                                                                                   | group_id and user_id indexed; UNIQUE(group_id, user_id); FKs to groups and users.                                                                       |
| **audit_logs**    | id INT PK; actor_id INT NULL; action VARCHAR(50); entity_type VARCHAR(30) NULL; entity_id INT NULL; success BOOL; ip VARCHAR(45); user_agent VARCHAR(300); details JSON; created_at.                                                                                                                                                                                                                 | actor_id, action, ip and created_at indexed; actor_id FK to users.id; no update/delete API.                                                             |

Storage rules. The role is stored in users.role and read from the database on every protected request. A ban is represented by is_banned, ban_reason, banned_at and banned_by; the ban operation also revokes the user’s active auth_sessions. A refresh token is never stored in plaintext: auth_sessions stores its SHA-256 hash and the previous hash used for reuse detection. Group ownership is represented by groups.owner_id; non-owner members are rows in group_members with three independent Boolean flags. Audit details are stored as JSON and filtered by log_event() so detail keys containing password, token, hash, pepper or secret are not persisted.

Schema lifecycle. The FastAPI lifespan calls SQLModel.metadata.create_all(engine), which creates missing tables. No Alembic migration history or schema migration runner is present; changes to existing production columns therefore require a planned database-side migration rather than relying on create_all() to alter them.

## C5. API Design

The API version prefix is /api/v1. Health is exposed at /api/health, interactive documentation at /api/docs and the OpenAPI document at /api/openapi.json. The inventory below lists the 66 application endpoints found in the submitted route inventory; generated documentation routes are not counted as business endpoints.

Error format. Normal HTTPException responses use {"detail":"Error message"}; 401 responses also include WWW-Authenticate: Bearer. Validation failures use HTTP 422 with detail "Validation failed" and an errors array containing field and message. Unexpected server errors are returned as {"detail":"Internal server error"}.

**Table 20: complete API endpoint inventory (success status / error statuses)**

| **Method** | **Path**                                    | **Authentication / access**  | **Request body fields**                                                                     | **Success / errors**          |
|------------|---------------------------------------------|------------------------------|---------------------------------------------------------------------------------------------|-------------------------------|
| **GET**    | /api/health                                 | Public                       | —                                                                                           | 200                           |
| **POST**   | /api/v1/auth/register                       | Public                       | full_name, email, phone?, password                                                          | 201 / 409, 422                |
| **POST**   | /api/v1/auth/login                          | Public                       | OAuth2 form: username, password                                                             | 200 / 401, 403, 422           |
| **POST**   | /api/v1/auth/refresh                        | Cookie only                  | —                                                                                           | 200 / 401, 403                |
| **POST**   | /api/v1/auth/logout                         | Authenticated                | —                                                                                           | 204 / 401, 403                |
| **GET**    | /api/v1/auth/me                             | Authenticated                | —                                                                                           | 200 / 401, 403                |
| **PUT**    | /api/v1/auth/me                             | Authenticated                | full_name, phone?                                                                           | 200 / 401, 403, 422           |
| **POST**   | /api/v1/auth/change-password                | Authenticated                | current_password, new_password                                                              | 204 / 400, 401, 403, 422      |
| **GET**    | /api/v1/auth/sessions                       | Authenticated                | —                                                                                           | 200 / 401, 403                |
| **POST**   | /api/v1/auth/sessions/revoke-others         | Authenticated                | —                                                                                           | 200 / 401, 403                |
| **DELETE** | /api/v1/auth/sessions/{session_id}          | Own session                  | —                                                                                           | 204 / 401, 403, 404, 422      |
| **GET**    | /api/v1/categories                          | Public                       | —                                                                                           | 200                           |
| **POST**   | /api/v1/categories                          | Admin: category:write        | name, description?                                                                          | 201 / 401, 403, 409, 422      |
| **GET**    | /api/v1/categories/{category_id}            | Public                       | —                                                                                           | 200 / 404, 422                |
| **PUT**    | /api/v1/categories/{category_id}            | Admin: category:write        | name, description?                                                                          | 200 / 401, 403, 404, 409, 422 |
| **DELETE** | /api/v1/categories/{category_id}            | Admin: category:write        | —                                                                                           | 204 / 401, 403, 404, 422      |
| **GET**    | /api/v1/gear                                | Public                       | No body; query filters                                                                      | 200 / 422                     |
| **POST**   | /api/v1/gear                                | Admin: gear:write            | category_id, name, description?, size_model?, daily_rate, deposit_amount, condition, status | 201 / 401, 403, 404, 422      |
| **GET**    | /api/v1/gear/{gear_id}                      | Public                       | —                                                                                           | 200 / 404, 422                |
| **PUT**    | /api/v1/gear/{gear_id}                      | Admin: gear:write            | category_id, name, description?, size_model?, daily_rate, deposit_amount, condition, status | 200 / 401, 403, 404, 422      |
| **PATCH**  | /api/v1/gear/{gear_id}/status               | Admin: gear:write            | status                                                                                      | 200 / 401, 403, 404, 422      |
| **DELETE** | /api/v1/gear/{gear_id}                      | Admin: gear:write            | —                                                                                           | 204 / 401, 403, 404, 422      |
| **GET**    | /api/v1/gear/{gear_id}/availability         | Public                       | —                                                                                           | 200 / 404, 422                |
| **POST**   | /api/v1/rentals                             | rental:create                | start_date, end_date, gear_item_ids                                                         | 201 / 401, 403, 404, 409, 422 |
| **GET**    | /api/v1/rentals/me                          | rental:read:own              | —                                                                                           | 200 / 401, 403, 422           |
| **GET**    | /api/v1/rentals/overdue                     | Admin: rental:read:all       | —                                                                                           | 200 / 401, 403, 422           |
| **GET**    | /api/v1/rentals                             | Admin: rental:read:all       | —                                                                                           | 200 / 401, 403, 422           |
| **GET**    | /api/v1/rentals/{rental_id}                 | Own / group / admin-visible  | —                                                                                           | 200 / 401, 403, 404, 422      |
| **PUT**    | /api/v1/rentals/{rental_id}                 | Owner / group update         | start_date, end_date, gear_item_ids                                                         | 200 / 401, 403, 404, 409, 422 |
| **POST**   | /api/v1/rentals/{rental_id}/cancel          | Owner / group update / admin | —                                                                                           | 200 / 401, 403, 404, 409, 422 |
| **DELETE** | /api/v1/rentals/{rental_id}                 | Owner only                   | —                                                                                           | 204 / 401, 403, 404, 409, 422 |
| **POST**   | /api/v1/rentals/{rental_id}/approve         | Admin; not own rental        | —                                                                                           | 200 / 401, 403, 404, 409, 422 |
| **POST**   | /api/v1/rentals/{rental_id}/reject          | Admin; not own rental        | reason                                                                                      | 200 / 401, 403, 404, 409, 422 |
| **POST**   | /api/v1/rentals/{rental_id}/issue           | Admin                        | notes?, deposit_received                                                                    | 200 / 401, 403, 404, 409, 422 |
| **POST**   | /api/v1/rentals/{rental_id}/return          | Admin                        | return_date?, notes?                                                                        | 200 / 401, 403, 404, 409, 422 |
| **PUT**    | /api/v1/rentals/{rental_id}/assignments     | Group assign flag            | assignments (\[{gear_item_id, user_id?}\])                                                  | 200 / 401, 403, 404, 409, 422 |
| **POST**   | /api/v1/groups                              | group:create                 | name, description?                                                                          | 201 / 401, 403, 409, 422      |
| **GET**    | /api/v1/groups                              | Authenticated                | —                                                                                           | 200 / 401, 403                |
| **GET**    | /api/v1/groups/{group_id}                   | Member / owner; admin read   | —                                                                                           | 200 / 401, 403, 404, 422      |
| **PUT**    | /api/v1/groups/{group_id}                   | Group owner                  | name, description?                                                                          | 200 / 401, 403, 404, 409, 422 |
| **DELETE** | /api/v1/groups/{group_id}                   | Group owner                  | —                                                                                           | 204 / 401, 403, 404, 409, 422 |
| **POST**   | /api/v1/groups/{group_id}/members           | Group owner                  | email, can_create, can_update, can_assign                                                   | 201 / 401, 403, 404, 409, 422 |
| **PATCH**  | /api/v1/groups/{group_id}/members/{user_id} | Group owner                  | can_create, can_update, can_assign                                                          | 200 / 401, 403, 404, 422      |
| **DELETE** | /api/v1/groups/{group_id}/members/{user_id} | Group owner                  | —                                                                                           | 204 / 401, 403, 404, 422      |
| **GET**    | /api/v1/groups/{group_id}/rentals           | Member / owner; admin read   | —                                                                                           | 200 / 401, 403, 404, 422      |
| **POST**   | /api/v1/groups/{group_id}/rentals           | Group create flag            | start_date, end_date, gear_item_ids                                                         | 201 / 401, 403, 404, 409, 422 |
| **GET**    | /api/v1/admin/stats                         | Admin: stats:read            | —                                                                                           | 200 / 401, 403                |
| **GET**    | /api/v1/admin/users                         | Admin: user:read             | —                                                                                           | 200 / 401, 403, 422           |
| **POST**   | /api/v1/admin/users/bulk-ban                | Admin: user:ban              | ids, reason                                                                                 | 200 / 401, 403, 422           |
| **POST**   | /api/v1/admin/users/bulk-unban              | Admin: user:ban              | ids                                                                                         | 200 / 401, 403, 422           |
| **GET**    | /api/v1/admin/users/{user_id}               | Admin: user:read             | —                                                                                           | 200 / 401, 403, 404, 422      |
| **POST**   | /api/v1/admin/users/{user_id}/ban           | Admin: user:ban              | reason                                                                                      | 200 / 401, 403, 404, 409, 422 |
| **POST**   | /api/v1/admin/users/{user_id}/unban         | Admin: user:ban              | —                                                                                           | 200 / 401, 403, 404, 409, 422 |
| **PATCH**  | /api/v1/admin/users/{user_id}/role          | Admin: user:role             | role (USER or ADMIN)                                                                        | 200 / 401, 403, 404, 409, 422 |
| **DELETE** | /api/v1/admin/users/{user_id}/sessions      | Admin: session:revoke:any    | —                                                                                           | 200 / 401, 403, 404, 422      |
| **GET**    | /api/v1/admin/rentals                       | Admin: rental:read:all       | —                                                                                           | 200 / 401, 403, 422           |
| **POST**   | /api/v1/admin/rentals/bulk-delete           | Admin: rental:delete:any     | ids                                                                                         | 200 / 401, 403, 422           |
| **DELETE** | /api/v1/admin/rentals/{rental_id}           | Admin: rental:delete:any     | —                                                                                           | 200 / 401, 403, 422           |
| **GET**    | /api/v1/admin/groups                        | Admin: group:read:all        | —                                                                                           | 200 / 401, 403, 422           |
| **POST**   | /api/v1/admin/groups/bulk-delete            | Admin: group:delete:any      | ids                                                                                         | 200 / 401, 403, 422           |
| **DELETE** | /api/v1/admin/groups/{group_id}             | Admin: group:delete:any      | —                                                                                           | 200 / 401, 403, 422           |
| **GET**    | /api/v1/admin/audit                         | Admin: audit:read            | —                                                                                           | 200 / 401, 403, 422           |
| **GET**    | /api/v1/admin/security                      | Admin: security:read         | —                                                                                           | 200 / 401, 403, 422           |
| **GET**    | /api/v1/admin/export/users.csv              | Admin: export + user read    | —                                                                                           | 200 / 401, 403, 422           |
| **GET**    | /api/v1/admin/export/rentals.csv            | Admin: export + rental read  | —                                                                                           | 200 / 401, 403, 422           |
| **GET**    | /api/v1/admin/export/activity.csv           | Admin: export + audit read   | —                                                                                           | 200 / 401, 403, 422           |

Pagination. List routes use page \>= 1 and size between 1 and 100, default 20, through page_params(). The public gear catalog additionally supports keyword, category, price, status, availability date range and sorting filters. User, rental, group and audit administration lists apply the filter contracts described in C8.

## C6. JWT Authentication Design
![](media/image5.png)

*Figure 4: JWT login, protected request, refresh rotation and logout*

Login and session creation. POST /api/v1/auth/login accepts an OAuth2 form username and password. The service normalizes the email, verifies the password and creates an auth_sessions row with a new refresh-token hash, client IP and user agent; the response returns an access token and sets the refresh cookie. For an unknown email, verify_dummy() performs a dummy Argon2 verification before the same generic 401 message is returned, reducing account-enumeration timing differences.

Password storage. security.py computes HMAC-SHA256 over the submitted password using PASSWORD_PEPPER, then passes that pre-hash to argon2-cffi PasswordHasher (Argon2id). Only the resulting Argon2 hash is saved in users.password_hash; the pepper is required from the server environment.

**Table 21: access-token claims**

| **Claim** | **Value / type**    | **Purpose**                                                                    |
|-----------|---------------------|--------------------------------------------------------------------------------|
| **sub**   | String user ID      | Identifies the account; the API reloads that account from the database.        |
| **role**  | USER or ADMIN       | Included as a UI hint only; it is not trusted for server authorization.        |
| **sid**   | UUID session ID     | Links the access token to one auth_sessions record.                            |
| **type**  | access              | The decoder rejects tokens with a different type.                              |
| **iat**   | Issued-at timestamp | Required claim used to establish token issuance time.                          |
| **exp**   | Expiry timestamp    | Required claim; token lifetime is configured for 1 to 15 minutes (default 15). |

Signing and verification. PyJWT encodes HS256 tokens with JWT_SECRET_KEY; startup requires this secret and rejects a value shorter than 32 characters. The decoder explicitly allows only HS256 and requires exp, iat, sub and sid plus type="access". Every protected request then loads the user and AuthSession from the database; missing user/session, session-owner mismatch, revoked session or expired session returns 401, while a banned user returns 403.

Refresh storage and rotation. The refresh token is generated from 48 random bytes and sent only in an HttpOnly, SameSite=Lax cookie; Secure is enabled in production according to COOKIE_SECURE. The database stores a SHA-256 hash, never the raw token. On refresh, the current hash is replaced, the prior hash and rotation time are retained, and session expiry is extended by the configured refresh lifetime (default seven days).

Reuse and frontend recovery. A previous token used within the 10-second grace period produces 401 "Refresh token was just rotated, retry" without revoking the session; client.ts waits 500 ms and retries. Reuse after the grace period revokes the session and writes refresh_reuse_detected. The frontend coalesces concurrent refresh operations, retries a protected request once after a 401, and ends the local session if refresh fails; a 403 "Account is banned" also ends the session.

Logout and browser storage. POST /api/v1/auth/logout revokes the current session and clears the cookie; the access token therefore stops being accepted on the next protected request. The access token is held only in a module-scoped JavaScript variable, not localStorage or sessionStorage. The refresh cookie is HttpOnly and path-scoped to /api/v1/auth; SameSite=Lax and the same-origin Vercel rewrites reduce cross-site request exposure, while the cookie is not directly readable by scripts.

## C7. RBAC Design

![](media/image6.png)

*Figure 5: Server-side authorization sequence*

Authorization order. (1) Verify the access-token signature, required claims, type and expiry. (2) Load the current user and the referenced login session; reject banned users and missing, revoked or expired sessions. (3) Read User.role from PostgreSQL and map it through ROLE_PERMISSIONS. (4) Apply resource visibility and owner rules. (5) For group operations, check group ownership or the specific member flag before invoking the feature service.

Roles and permissions. The implementation has exactly two account roles: USER and ADMIN. USER receives six permissions: rental:create, rental:read:own, rental:update:own, rental:cancel:own, rental:delete:own and group:create. ADMIN inherits those and adds 18 administrative permissions: rental:read:all, rental:approve, rental:issue, rental:return, rental:cancel:any, rental:delete:any, gear:write, category:write, group:read:all, group:delete:any, user:read, user:ban, user:role, session:revoke:any, stats:read, audit:read, security:read and export:read.

Reusable check. Protected routes declare require_permission(...); get_current_auth supplies the database-backed caller. The checker compares the required set with the server-side permission set and returns 403 when a permission is missing. The is_policy marker also allows assert_route_policies(app) to verify at startup that every non-public API route has an authentication or permission policy.

**Code excerpt: reusable require_permission dependency**

```
from fastapi import Depends, HTTPException, status
from app.deps import CurrentAuth, get_current_auth

def require_permission(*required: str):
"""401 from auth dependency; 403 when the role lacks a permission."""
def checker(auth: CurrentAuth = Depends(get_current_auth)) -> CurrentAuth:
if not set(required) <= permissions_for(auth.user.role):
raise HTTPException(status.HTTP_403_FORBIDDEN, "Not enough permissions")
return auth

checker.is_policy = True
return checker
```

Ownership and group checks. Rental list queries filter by the caller’s owner ID and group membership; get_visible_rental returns 404 when a rental is not visible, preventing an unauthorised caller from learning that another user’s record exists. A group owner implicitly has create, update and assign rights. Other members receive the three independent flags in group_members; group rename, deletion and member management remain owner-only. An administrator may read a group through group:read:all, but this read access does not make the administrator its owner.

Adding a permission. Add a named constant to Perm, include it in USER_PERMISSIONS or ADMIN_PERMISSIONS as appropriate, attach require_permission() to the relevant router operation, and add an automated test for allowed and denied callers. If the operation concerns a user-owned resource or group membership, update the ownership/group helper rather than relying on a frontend-only check.

Special rules. A user’s current database role applies on the next request even if an older access token contains a different role claim. Admin service logic rejects self-role-change, self-ban and ban of another admin; rental approval/rejection rejects an administrator’s own rental. A ban revokes all active sessions and get_current_auth rejects a banned user immediately on the next request.

## C8. Admin Dashboard Design

![](media/image7.png)

*Figure 6: Admin dashboard pages and their API groups*

Endpoint notation. Paths shown without the leading prefix are suffixes under /api/v1; the complete method, path and status inventory is in Table 20.

**Table 22: admin pages, endpoints, filters, actions and audit events**

| **Page**                | **API endpoints**                                                                                                                                              | **Filters / paging**                                                                                                      | **Actions and audit events**                                                                                                                                     |
|-------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Overview**            | GET /api/v1/admin/stats                                                                                                                                        | No list filter; summary counts include totals, banned users, rentals by status, active sessions and recent failed logins. | Read-only; no action event.                                                                                                                                      |
| **Users**               | GET /admin/users; POST /users/{id}/ban or unban; POST /users/bulk-ban or bulk-unban; DELETE /users/{id}/sessions; GET /export/users.csv                        | q, role, status, sort, order, page, size (default 20).                                                                    | Ban/unban, revoke sessions, bulk moderation and export; writes ban, unban, session_revoke and export.                                                            |
| **User detail**         | GET /admin/users/{id}; PATCH /users/{id}/role; user ban/unban and session-revoke routes                                                                        | One selected user; detail contains profile, ban state/reason, latest rentals, groups, sessions and latest activity.       | Role change, ban/unban and session revocation; writes role_change, ban, unban and session_revoke.                                                                |
| **Rentals**             | GET /admin/rentals; /rentals/{id}/approve, reject, issue, return, cancel; DELETE /admin/rentals/{id}; POST /admin/rentals/bulk-delete; GET /export/rentals.csv | q, status, start_from, end_to, owner_id, group_id, page, size.                                                            | Approve/reject/issue/return/cancel, soft-delete and export; writes rental_approve, rental_reject, rental_issue, rental_return, rental_cancel, delete and export. |
| **Groups**              | GET /admin/groups; DELETE /admin/groups/{id}; POST /admin/groups/bulk-delete                                                                                   | q, owner_id, page, size.                                                                                                  | Soft-delete a group or batch; writes delete for affected groups.                                                                                                 |
| **Gear and categories** | GET/POST/PUT/PATCH/DELETE /api/v1/gear/\*; GET/POST/PUT/DELETE /api/v1/categories/\*                                                                           | Catalog pagination and keyword/category/price/status/availability filters; categories are listed separately.              | Create/update/status/deactivate gear and create/update/deactivate categories; writes gear_change and category_change.                                            |
| **Audit**               | GET /admin/audit; GET /admin/export/activity.csv                                                                                                               | action(s), user_id, IP prefix, success, date_from/date_to, q, page, size.                                                 | Read filtered activity and export it; export writes export with dataset, filters and row count.                                                                  |
| **Security**            | GET /admin/security?hours=...                                                                                                                                  | hours from 1 to 720 (default 24); top failed-login groups by IP and account.                                              | Read-only security view; no write event.                                                                                                                         |

List pagination is shared: page starts at 1 and size is 1–100 (default 20). User, rental and audit CSV exports reuse their list filters and are limited to 50,000 rows. CSV cells whose first character is =, +, -, @, tab or carriage return are prefixed with an apostrophe to reduce spreadsheet formula injection.

Bulk moderation accepts up to 100 IDs and returns applied IDs plus skipped IDs with a reason for each skipped record. The user ban/unban service performs a batch in one database transaction; duplicate IDs are de-duplicated. The UI can therefore report both the number of successful operations and the skipped records instead of presenting an all-or-nothing success message.

## C9. Security Design and Threats

**Table 23: threats, defences and implementation locations**

| **Threat**                            | **Defence / actual limitation**                                                                                                                                                                 | **Code location**                                                 |
|---------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------|
| **Password database leak**            | Argon2id hash of an HMAC-SHA256 pepper pre-hash; pepper is a required server environment variable, not stored in the user row.                                                                  | backend/app/security.py; config.py                                |
| **Stolen access token**               | Access JWT lifetime is capped at 15 minutes; token stays in JS memory; each request checks user, ban state and session revocation in DB.                                                        | backend/app/security.py; deps.py; frontend/src/services/client.ts |
| **Stolen refresh token**              | HttpOnly, SameSite=Lax and configurable Secure cookie; only SHA-256 hash stored; refresh rotates; later reuse revokes session and is audited.                                                   | backend/app/auth/router.py; auth/service.py; auth/models.py       |
| **Brute-force login**                 | No automatic lockout is implemented. Failed logins are recorded with email/IP/browser and summarized in the Admin Security view.                                                                | backend/app/auth/service.py; admin/service.py                     |
| **Privilege escalation**              | Database-backed role mapping, centralized require_permission dependency and startup route-policy assertion.                                                                                     | backend/app/rbac/permissions.py; backend/main.py                  |
| **IDOR / another user’s record**      | Rental lists are filtered by owner/group; invisible rental or group returns 404; mutations apply owner or group-flag checks.                                                                    | backend/app/rbac/ownership.py; rbac/groups.py; feature services   |
| **Cross-site scripting (XSS)**        | Access token is not stored in web storage; React renders data through JSX escaping; refresh cookie is HttpOnly. No separate Content-Security-Policy configuration is defined in the repository. | frontend/src/services/client.ts; React page/components            |
| **Cross-site request forgery (CSRF)** | Refresh cookie uses SameSite=Lax and is scoped to /api/v1/auth; deployed frontend and API share one origin. No synchronizer CSRF token is implemented.                                          | backend/app/auth/router.py; backend/main.py; root vercel.json     |
| **CORS misuse**                       | CORS credentials are enabled only for the single configured FRONTEND_ORIGIN; allowed methods and headers are broad but the allowed origin is not a wildcard.                                    | backend/main.py; backend/app/config.py                            |
| **Secrets committed to Git**          | .env is ignored; .env.example contains placeholders; JWT_SECRET_KEY and PASSWORD_PEPPER are required at startup; secret values are not documented here.                                         | /.gitignore; /.env.example; backend/app/config.py                 |
| **SQL injection**                     | Data access uses SQLModel/SQLAlchemy expression queries and bound parameters; no raw interpolated SQL statement is used in feature services.                                                    | backend/app/\*/service.py                                         |
| **Over-posting / mass assignment**    | Pydantic request schemas allow only operation-specific fields; clients do not set database IDs, role, ban status or rental owner through general request payloads.                              | backend/app/\*/schemas.py; feature routers                        |

Database access note. The application connects to Supabase through the server-side DATABASE_URL; the frontend does not use a Supabase anonymous key. The repository does not execute ALTER TABLE ... ENABLE ROW LEVEL SECURITY or create Supabase policies, so the enabled state of RLS in the hosted project cannot be proven from this source review. Treat RLS as a separate deployment-console/database verification item; the code-level authorization described above is enforced by FastAPI.

## C10. Deployment on Vercel

![](media/image8.png)

*Figure 7: Vercel and Supabase deployment layout*

Vercel layout. The root vercel.json declares two services in one Vercel project: backend (root backend, framework fastapi, entrypoint main:app) and frontend (root frontend, framework vite). A top-level rewrite sends /api/(.\*) to the backend service and other paths to the frontend service; the frontend service applies an SPA fallback to /index.html while excluding API and asset paths. The frontend build command in package.json is npm run build, which executes tsc && vite build.

API discovery and local development. The frontend calls relative /api/v1/... URLs, so the deployed browser uses the same origin and no hard-coded API host is required. In local development, vite.config.ts proxies /api to http://localhost:8000. The API documentation is available at https://gearloop-rouge.vercel.app/api/docs and the health route is /api/health.

Database connection. Production uses Supabase PostgreSQL through the transaction pooler. database.py converts postgres:// or postgresql:// URLs to postgresql+psycopg://, configures NullPool and disables prepared statements with prepare_threshold=None. When VERCEL is set and DATABASE_URL is missing, the application raises a RuntimeError rather than silently using local SQLite.

**Table 24: environment variable names and purpose (values intentionally omitted)**

| **Variable**                    | **Purpose**                                                                                         |
|---------------------------------|-----------------------------------------------------------------------------------------------------|
| **DATABASE_URL**                | Supabase PostgreSQL transaction-pooler connection string; required in production.                   |
| **JWT_SECRET_KEY**              | HS256 signing secret; required and at least 32 characters.                                          |
| **PASSWORD_PEPPER**             | Server-side HMAC-SHA256 pepper for password pre-hashing; required.                                  |
| **ACCESS_TOKEN_EXPIRE_MINUTES** | Access JWT lifetime; default 15 and allowed range 1–15.                                             |
| **REFRESH_TOKEN_EXPIRE_DAYS**   | Refresh-session lifetime; default 7 days.                                                           |
| **FRONTEND_ORIGIN**             | Single allowed browser origin for credentialed CORS; defaults to local Vite origin.                 |
| **COOKIE_SECURE**               | Controls the Secure flag on the refresh cookie; enable for HTTPS production.                        |
| **MAX_RENTAL_DAYS**             | Maximum permitted rental duration; default 14.                                                      |
| **LATE_FEE_PER_DAY**            | Daily late-return fee used by rental return calculation; default 5.                                 |
| **SHOP_TIMEZONE**               | Timezone used for shop-date and late-fee calculations; default Asia/Dhaka.                          |
| **SEED_ADMIN_PASSWORD**         | Seed-only password for demo administrator accounts; used by python -m app.seed.                     |
| **SEED_USER_PASSWORD**          | Seed-only password for demo user accounts; used by python -m app.seed.                              |
| **VERCEL**                      | Platform-provided flag; when present, database.py requires DATABASE_URL instead of SQLite fallback. |

Redeployment. For a Vercel project connected to this GitHub repository, commit and push the reviewed changes to its configured production branch, then confirm that both services build successfully. A manual redeploy can also be initiated from the Vercel deployment view. After deployment, check the public catalog, /api/health, /api/docs, login, refresh and one protected operation; never paste database credentials, signing secrets, pepper values or refresh tokens into the report.

## C11. Testing

Automated strategy. The repository includes one backend pytest module, backend/tests/test_auth_rbac.py. It uses FastAPI TestClient with a temporary SQLite database and seeded demonstration data, so authentication and authorization tests do not mutate the production Supabase database. Run the suite after installing backend/requirements.txt and backend/requirements-dev.txt.

```
cd backend
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
python -m pytest -v
```

**Table 25: automated auth/RBAC tests and recorded results**

| **Test**                                           | **Behaviour covered**                                                                                       | **Recorded result** |
|----------------------------------------------------|-------------------------------------------------------------------------------------------------------------|---------------------|
| **test_login_success_and_failure**                 | Valid login, access token and HttpOnly cookie; wrong password and unknown email return the same 401 detail. | PASS                |
| **test_token_rejection_missing_tampered_expired**  | Missing, malformed, signature-tampered and expired access tokens are rejected with 401.                     | PASS                |
| **test_rbac_rental_ownership_idor**                | A different user cannot read another user’s personal rental; delete is denied or hidden.                    | PASS                |
| **test_rbac_group_owner_only_actions**             | A group member with create/update flags still cannot rename or delete the owner’s group.                    | PASS                |
| **test_rbac_admin_safety_self_role_and_ban_admin** | An administrator cannot change their own role or ban another administrator.                                 | PASS                |
| **test_rbac_banned_user_rejected_on_next_request** | A user’s existing access token is rejected after ban; subsequent login is also blocked.                     | PASS                |

Recorded run. The supplied report context records a Windows Python 3.12.10 run on 28 November 2026: 6 tests collected, 6 passed in 4.09 seconds. This result is the supplied execution evidence; the six tests are backend tests only.

Manual and missing coverage. The project includes smoke scripts for authentication, domain and admin flows and exposes Swagger UI at /api/docs for manual API checks. No frontend unit, browser automation or end-to-end test suite is present in the repository, and no separate live-site manual test transcript was included in the supplied evidence. Automatic login lockout is also not implemented: failed attempts are audited and surfaced in the security dashboard, but the suite does not claim a lockout test.

# Part D. Evidence: Screenshots of the Running Application

This part reserves the exact screenshot locations required by the submission template. Replace each pale-blue box with a screenshot captured from the deployed Vercel application or the relevant Vercel/GitHub evidence page. Keep the browser address bar visible and show the signed-in account or role where relevant. Mask passwords, access-token values, refresh-cookie values, secret keys and database credentials before inserting any image.

*Each screenshot is numbered S1–S21 and linked to the corresponding requirement IDs used in Part B. The placeholders are intentional and must be replaced before the final PDF is submitted.*

## D1. User Side

Capture the user-facing flows using a normal USER account. The screenshot must make clear which account is signed in without exposing credentials.

**S1. Signup and login validation**

Show the registration page with a field-level validation error (for example, a password that fails the length/letter/digit rule). Include the login entry point or a separate adjacent login capture if the page cannot show both states.

![](media/image9.png)![](media/image10.png)

**Requirement IDs:** FR-AUTH-01, FR-AUTH-02, FR-AUTH-04

**S2. Logged-in user rental list**

Show a signed-in USER viewing the My Rentals page, including status and rental data belonging to that account only. Do not expose another user’s records.![](media/image11.png)

**Requirement IDs:** FR-RBAC-05, FR-RENT-05

**S3. Profile and password-change validation**

Show the profile details and change-password form with an incorrect current password rejected. Do not show the entered password.![](media/image12.png)![](media/image10.png)

**Requirement IDs:** FR-AUTH-15, FR-AUTH-16

**S4. Active sessions and revoke action**

Show the ![](media/image13.png)sessions list with browser/IP metadata and the revoke control. Mask any sensitive IP portion if needed for the public report.

**Requirement IDs:** FR-AUTH-14

**S5. Group members and permissions**

Show the group detail page, member list and the create/update/assign permissions for members.![](media/image14.png) ![](media/image15.png)**Requirement IDs:** FR-RBAC-07, FR-RBAC-08, FR-GRP-02, FR-GRP-03

**S6. RBAC-denied action**

Show the application’s forbidden/permission error and the matching HTTP 403 response in the browser Network panel for a member attempting an action they do not hold permission to perform.

![](media/image16.png)

**Requirement IDs:** FR-RBAC-04, FR-RBAC-06, FR-RBAC-08, FR-RBAC-11

## D2. Security Behaviour

Use the browser developer tools for the network and cookie evidence. Token and cookie values must be masked; only the presence, attributes, request outcome and status code should remain visible.

**S7. Expired access token rejected**

Show a protected request carrying an Authorization: Bearer header with the token value masked, and the resulting HTTP 401 after expiry.![](media/image16.png)

**Requirement IDs:** FR-AUTH-07, FR-AUTH-08, FR-RBAC-04

**S8. Refresh token rotation**

Show the POST refresh request returning a new access token (mask its value) and the browser Application/Cookies view proving the refresh cookie is HttpOnly, SameSite=Lax and scoped to the authentication path. Do not expose the cookie value.

**Requirement IDs:** FR-AUTH-10, FR-AUTH-11, FR-AUTH-17

**S9. Banned user rejected on next request**

Show an account after an administrator bans it and the next protected request being rejected with the banned-account response.

**Requirement IDs:** FR-AUTH-06, FR-AUTH-09, FR-RBAC-10, FR-ADM-05

## D3. Admin Dashboard

Use an ADMIN account and non-sensitive seeded demonstration data. Include the result of each administrative action, not only the input dialog.

**S10. Admin overview statistics**

Show the Admin Overview page with total/banned users, rental and group statistics, recent activity and failed-login counts.![](media/image17.png)

**Requirement IDs:** FR-ADM-01, FR-ADM-02

**S11. Admin users list**

Show user search, role/status filters, sorting and pagination.![](media/image18.png)**Requirement IDs:** FR-ADM-03, FR-ADM-08

**S12. Admin user detail**

Show the selected user profile, ban status, active sessions and recent activity. Do not show password hashes or secrets![](media/image19.png).

**Requirement IDs:** FR-ADM-04, FR-ADM-06, FR-ADM-07

**S13. Ban dialog and resulting state**

Show a ban dialog with a reason entered, followed by the user’s banned status or the confirmation state. Do not include any real private user data.![](media/image20.png)

**Requirement IDs:** FR-ADM-05, FR-AUTH-09, FR-RBAC-10

**S14. Rental and group moderation**

Show the moderation list with filters and a bulk action result that distinguishes applied and skipped records.![](media/image21.png)

**Requirement IDs:** FR-ADM-09, FR-ADM-10, FR-RENT-14

**S15. Activity log with filters**

Show the newest-first activity log with one or more filters and the events generated by the demonstration actions.![](media/image22.png)

**Requirement IDs:** FR-ADM-11, FR-AUD-01, FR-AUD-02

**S16. Security view: failed logins**

Show failed login attempts grouped by IP and by account, with counts and last-attempt details.![](media/image23.png)

**Requirement IDs:** FR-AUTH-05, FR-ADM-12

**S17. CSV export**

Show an export action and the downloaded CSV opened in a spreadsheet or text viewer. Ensure there are no private passwords, tokens or unnecessary personal records.![](media/image24.png)

**Requirement IDs:** FR-ADM-13, FR-AUD-01

## D4. Deployment

Capture the live Vercel production configuration. Environment variable names may be visible, but values must be hidden.

**S18. Vercel frontend production deployment**

Show the production frontend deployment and the live GearLoop domain in the Vercel project dashboard.![](media/image25.png)

**Requirement IDs:** NFR-DEP-01

**S19. Vercel API configuration**

Show the backend/API Vercel service and the names of configured environment variables. Hide every variable value, including DATABASE_URL, JWT_SECRET_KEY and PASSWORD_PEPPER.![](media/image26.png)

**Requirement IDs:** NFR-DEP-01, NFR-SEC-01, NFR-SEC-04

**S20. Live API documentation**

Show the live Swagger UI/API documentation page at the deployed /api/docs path.![](media/image27.png)

**Requirement IDs:** NFR-DEP-01

## D5. Tests

**S21. Automated test output**

Show the backend pytest command/output with all six authentication and RBAC tests and the final “6 passed” result.

**Requirement IDs:** NFR-MAIN-02, FR-AUTH-08, FR-RBAC-05, FR-RBAC-08, FR-RBAC-09, FR-RBAC-10

# Part E. Project Management and Conclusion

This part records the reproducible setup, verified repository history, known limitations, next development priorities and technical references for GearLoop. It distinguishes implementation evidence from items that still require manual confirmation.

## E1. How to Run and Test

The instructions below use Windows PowerShell, matching the supplied development environment. The project can also be run on other operating systems with equivalent Python virtual-environment and shell commands. The local runtime versions inspected on 28 November 2026 were Python 3.12.10 and Node.js 26.13.0.

**Prerequisites**

| **Tool**        | **Version / requirement**                                                        | **Purpose**                                                    |
|-----------------|----------------------------------------------------------------------------------|----------------------------------------------------------------|
| Python          | 3.12.10 inspected; Python 3.10+ required by project metadata                     | Run FastAPI, seed data and pytest.                             |
| Node.js and npm | Node.js 26.13.0 inspected; npm installed with Node.js                            | Install packages and run/build the React application.          |
| Git             | Installed and used for repository operations                                     | Clone, branch, commit and push source changes.                 |
| Database        | SQLite for local development, or Supabase PostgreSQL for production-like testing | Persist users, sessions, gear, rentals, groups and audit data. |

Step 1 — Obtain the source and configure the environment. Clone the GitHub repository or extract the submitted ZIP. From the project root, copy .env.example to .env and replace the placeholders with development-only values. Do not commit .env. For a local-only run, the backend can fall back to a SQLite file when DATABASE_URL is omitted outside Vercel; set DATABASE_URL to the SQLite example below if you prefer the setting to be explicit. To use Supabase locally, replace it with your own transaction-pooler connection string.

```
cd GearLoop
copy .env.example .env
notepad .env
```

**Table 27: environment variables and safe local example values**

| **Variable**                | **Example / meaning**                                                                           |
|-----------------------------|-------------------------------------------------------------------------------------------------|
| DATABASE_URL                | sqlite:///./gearloop.db for local SQLite; production uses the Supabase transaction-pooler URL.  |
| JWT_SECRET_KEY              |                                                                                                 |
| PASSWORD_PEPPER             |                                                                                                 |
| ACCESS_TOKEN_EXPIRE_MINUTES | 15 (valid range: 1–15).                                                                         |
| REFRESH_TOKEN_EXPIRE_DAYS   | 7\.                                                                                             |
| FRONTEND_ORIGIN             | http://localhost:5173 for local Vite development.                                               |
| COOKIE_SECURE               | false for localhost; true for HTTPS production.                                                 |
| MAX_RENTAL_DAYS             | 14\.                                                                                            |
| LATE_FEE_PER_DAY            | 5 (currency amount per overdue day in the configured shop context).                             |
| SHOP_TIMEZONE               | Asia/Dhaka.                                                                                     |
| SEED_ADMIN_PASSWORD         | Set a strong development-only password used by the seed script for demo administrator accounts. |
| SEED_USER_PASSWORD          | Set a strong development-only password used by the seed script for demo user accounts.          |

The values above are examples, not production credentials. In production, Vercel must have DATABASE_URL, JWT_SECRET_KEY and PASSWORD_PEPPER configured for the backend service. The production cookie must be Secure. The backend refuses to start on Vercel if DATABASE_URL is missing and rejects an insufficient JWT_SECRET_KEY or an access-token lifetime outside 1–15 minutes.

Step 2 — Create the backend virtual environment and install dependencies. These commands do not require PowerShell script activation, so they also avoid execution-policy problems with Activate.ps1.

```
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-dev.txt
.\.venv\Scripts\python.exe -m app.seed
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000
```

The seed command creates the schema and the demonstration accounts, categories, gear, rentals and group data using SEED_ADMIN_PASSWORD and SEED_USER_PASSWORD. The local API and interactive documentation are available at http://localhost:8000 and http://localhost:8000/api/docs; the health endpoint is http://localhost:8000/api/health.

Step 3 — Start the frontend in a second PowerShell window. The Vite development server proxies /api requests to the local FastAPI server at port 8000.

```
cd frontend
npm ci
npm run dev
```

Open the local frontend address printed by Vite (normally http://localhost:5173). Keep the backend and frontend terminals running while using the local application. To verify a production build, run the following command from the frontend directory:

| npm run build |
|---------------|

Step 4 — Run the automated backend tests. The test module sets its own temporary SQLite database and isolated test secrets; it does not use or mutate the production Supabase database.

```
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

The recorded run supplied for this report was executed on 28 November 2026 with Python 3.12.10 and pytest 9.2.0. It collected six tests and reported 6 passed in 4.09 seconds. The tests cover login success/failure, missing/tampered/expired token rejection, rental ownership, group-owner-only actions, admin safety rules and immediate rejection of a banned user.

Step 5 — Test accounts. The seed script provides demonstration accounts for the ADMIN and USER roles. Use the dedicated Admin Login path for an administrator and the standard Login page for a user. Test account user IDs and passwords are intentionally not repeated in this Word/Markdown report; the submission template directs the team to provide them only in the PDF report Appendix. Do not commit demo passwords to GitHub.

## E2. GitHub Work

The repository history and GitHub issue/PR collections were checked for this report. Two merged pull requests are recorded: PR \#2 for the initial documentation and PR \#4 for category CRUD. The category pull request closes Issue \#3; the documentation pull request closes Issue \#1. The later authentication, RBAC, rental, group, admin, test and deployment work is visible in the main-branch commit history, but no corresponding pull requests are recorded for those commits; they are listed as direct commits rather than being assigned invented PR numbers.

**Table 26: GitHub issues, pull requests and feature delivery**

| **Issue / PR**     | **Date**    | **Work item**                                         | **What it delivered**                                                                                                                                               | **Repository record**                                                                                  |
|--------------------|-------------|-------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------|
| Issue \#1 / PR \#2 | 13 Oct 2026 | docs: add PRD, SRS, and TDD for GearLoop              | Merged. Added docs/01-prd.md, docs/02-srs.md and docs/03-tdd.md.                                                                                                    | https://github.com/NitolSiddique/GearLoop/issues/1 \| https://github.com/NitolSiddique/GearLoop/pull/2 |
| Issue \#3 / PR \#4 | 4 Nov 2026  | feat: build category CRUD REST API (#3)               | Merged. Added category model, schemas, CRUD endpoints, database configuration and the initial React category UI.                                                    | https://github.com/NitolSiddique/GearLoop/issues/3 \| https://github.com/NitolSiddique/GearLoop/pull/4 |
| Direct commits     | 25 Nov 2026 | Backend checkpoint and security foundation            | 30aa112. Added backend auth, RBAC, audit, admin, gear, rentals, groups, configuration and smoke scripts.                                                            | https://github.com/NitolSiddique/GearLoop/commit/30aa112                                               |
| Direct commits     | 25 Nov 2026 | Frontend foundation and authentication                | 7185b81, a5a0e00. Added React authentication foundation, services, route integration and login/register screens.                                                    | https://github.com/NitolSiddique/GearLoop/commit/7185b81                                               |
| Direct commits     | 26 Nov 2026 | Catalog, rental and group workflows                   | e66c3b1, ec0025b, aabe860. Added public gear catalog/detail, renter rental flows, group management and item assignment.                                             | https://github.com/NitolSiddique/GearLoop/commit/e66c3b1                                               |
| Direct commits     | 26 Nov 2026 | Profile, sessions and admin moderation                | b01a9c7, 4e08fc0, 0b0566c. Added profile/session management, admin pages, moderation actions and frontend refinement.                                               | https://github.com/NitolSiddique/GearLoop/commit/b01a9c7                                               |
| Direct commits     | 27 Nov 2026 | Session restore, accessibility and UI redesign        | 2d32b7f, 0fe4756, 4bdf568. Fixed session restoration, improved accessibility and navigation, redesigned public UI and gear image fallbacks.                         | https://github.com/NitolSiddique/GearLoop/commit/2d32b7f                                               |
| Direct commits     | 28 Nov 2026 | Deployment, formatting, tests and final documentation | bbe126e, ef2c386, 1e39a9b, 66d672e, 7656171, 25bc15e, 7f3ed4b. Fixed Vercel/API configuration, added pytest coverage, UI improvements and synchronized PRD/SRS/TDD. | https://github.com/NitolSiddique/GearLoop/commit/7f3ed4b                                               |

Work over time. The repository began with the initial setup and documentation commits in October 2026. Category CRUD was completed through Issue \#3 and PR \#4 on 4 November. The major final implementation phase took place from 25 to 28 November: backend security and domain modules were checkpointed first, then frontend authentication, gear, rentals, groups, profile/session management and admin moderation were completed; final commits addressed deployment rewrites, session restoration, interface refinements, automated auth/RBAC tests and documentation consistency.

Commit attribution. The supplied full commit history attributes the post-mid-assessment implementation commits from 25–28 November to Abu Bakar Siddique. Earlier setup/documentation/category commits are attributed in the history to NitolSiddique. The supplied history does not contain a separate task-by-task contribution record for other team members; this report therefore does not invent an individual division of work beyond the available Git metadata.

## E3. Limitations

The following items are incomplete, not implemented, or not independently verified in the supplied source and test evidence. They are disclosed so the implementation is not overstated.

> • Automatic brute-force login lockout is not implemented. Failed login attempts are recorded and displayed in the admin security view, but the system does not automatically lock an account after a configured number of failures.
>
> • The backend uses SQLModel.metadata.create_all() during startup to create missing tables. No Alembic migration history or migration runner is included, so changes to existing production columns require a separately planned database-side migration.
>
> • The automated test suite contains six backend authentication/RBAC tests in one pytest module. The repository has smoke scripts for authentication, domain and admin flows, but the supplied result evidence confirms only the six pytest tests; comprehensive automated tests for every rental lifecycle, admin filter/export and frontend screen are not demonstrated.
>
> • No frontend unit-test, browser automation or end-to-end test suite is included in the repository. The supplied evidence also does not include a separate live-site manual test transcript.
>
> • The backend uses server-side DATABASE_URL and FastAPI authorization. The submitted code does not execute Supabase ALTER TABLE ... ENABLE ROW LEVEL SECURITY statements or create Supabase policies; the actual RLS state of the hosted project could not be verified from the repository and must be checked in the Supabase dashboard/database.
>
> • There is no implemented payment gateway: deposits and late fees are calculated and recorded, not charged online. Email notifications and email-based password reset are also outside the current scope.
>
> • Gear imagery is selected from frontend fallback mappings; users cannot upload gear photos through the application. Multiple shop branches, mobile native applications, group ownership transfer, account self-deletion and email changes are also not implemented.
>
> • The access token is held in browser memory and the refresh token is HttpOnly with SameSite=Lax. These reduce persistence and direct script access to the refresh token, but an active XSS vulnerability could still act within the user session. Security hardening and browser-level security testing are not exhaustive.
>
> • The recorded automated tests use an isolated SQLite database. They do not constitute a concurrency/load test of the production Supabase transaction pooler or a complete test of simultaneous rental approval/refresh-token reuse scenarios.
>
> • No unresolved reproducible functional bug was documented in the supplied final inspection notes. This should not be interpreted as proof that the application is defect-free; further exploratory and browser testing remains necessary.

## E4. Future Work

The following improvements are proposed in priority order, beginning with security and production reliability.

> 1\. Implement login throttling and account lockout with configurable thresholds, progressive delays and audit events to reduce password-guessing risk.
>
> 2\. Introduce Alembic migrations and a versioned schema-change workflow so production database upgrades are reproducible and reviewable.
>
> 3\. Add frontend unit tests and browser-based end-to-end tests (for example, Playwright) covering authentication, session refresh, rental flows, group permissions and administrator actions.
>
> 4\. Expand backend integration tests for refresh-token reuse, transaction rollback, rental overlap under concurrent requests, all group permission combinations, bulk moderation and CSV export filtering.
>
> 5\. Explicitly provision and verify Supabase Row Level Security and database grants for every production table, document the intended policy model, and add a deployment checklist that confirms RLS status.
>
> 6\. Add continuous integration to run Python tests, linting, TypeScript checks and Vite production builds before changes are merged or deployed.
>
> 7\. Add secure email-based password reset and optional transactional email notifications for rental approval, rejection, issue and return events.
>
> 8\. Integrate a payment provider only after defining refund, deposit, late-fee, reconciliation and audit requirements; until then, continue to treat all amounts as recorded amounts rather than payments.
>
> 9\. Add operational monitoring, database backup/restore drills, structured error tracking and alerts for repeated failed logins, refresh-token reuse and unusual administrative activity.

## E5. Sources, Libraries and Tools

The following sources and packages were used by, referenced in, or inspected for the GearLoop implementation. Backend versions are the versions observed in the supplied local environment on 28 November 2026; requirements.txt contains ranges rather than exact pins for most backend libraries. Frontend versions are resolved in package-lock.json.

**Table 28: sources, libraries and development tools**

| **Source / tool**                                 | **Version or reference**                                                                                                         | **Use in this project**                                                                                                                                                                                       |
|---------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Python                                            | 3.12.10 observed; project metadata requires Python \>=3.10                                                                       | Backend runtime and test execution.                                                                                                                                                                           |
| Node.js                                           | 26.13.0 observed                                                                                                                 | Frontend package runtime and Vite commands.                                                                                                                                                                   |
| React / react-dom                                 | 19.3.0                                                                                                                           | Frontend component and DOM rendering.                                                                                                                                                                         |
| TypeScript                                        | 7.0.2                                                                                                                            | Typed frontend source and build checks.                                                                                                                                                                       |
| Vite / React plugin                               | 8.3.2 / 6.1.1                                                                                                                    | Frontend development server and production build.                                                                                                                                                             |
| React Router DOM                                  | 7.18.7                                                                                                                           | Client-side route navigation and protected page routing.                                                                                                                                                      |
| FastAPI / Uvicorn                                 | 0.165.0 / 0.54.0 observed                                                                                                        | REST API framework and ASGI server.                                                                                                                                                                           |
| SQLModel / SQLAlchemy / Pydantic                  | 0.0.50 / 2.1.9 / 2.14.4 observed                                                                                                 | Relational models, SQL queries and request/response validation.                                                                                                                                               |
| psycopg                                           | 3.3.9 observed                                                                                                                   | PostgreSQL driver used for the Supabase transaction-pooler connection.                                                                                                                                        |
| PyJWT / argon2-cffi                               | 2.15.1 / 25.1.0 observed                                                                                                         | HS256 JWT signing/verification and Argon2id password hashing.                                                                                                                                                 |
| python-dotenv / tzdata                            | 1.2.4 / 2026.6 observed                                                                                                          | Environment-file loading and timezone data.                                                                                                                                                                   |
| pytest                                            | 9.2.0 observed                                                                                                                   | Automated backend authentication and RBAC test suite.                                                                                                                                                         |
| Supabase PostgreSQL                               | Hosted database service                                                                                                          | Production relational database, reached through the transaction pooler.                                                                                                                                       |
| Vercel                                            | Hosting platform                                                                                                                 | Frontend and FastAPI service deployment with rewrites.                                                                                                                                                        |
| Git and GitHub                                    | Git 2.55.0.windows.5 observed; GitHub repository                                                                                 | Version control, commits, issues, pull requests and repository hosting.                                                                                                                                       |
| FastAPI Swagger UI / Browser DevTools             | /api/docs; browser developer tools                                                                                               | Manual API inspection and network/cookie evidence capture.                                                                                                                                                    |
| RFC 7519 / RFC 8725                               | https://www.rfc-editor.org/rfc/rfc7519 ; https://www.rfc-editor.org/rfc/rfc8725                                                  | JWT format and JWT best current practices.                                                                                                                                                                    |
| RFC 9106 / OWASP ASVS 4.0                         | https://www.rfc-editor.org/rfc/rfc9106 ; https://owasp.org/www-project-application-security-verification-standard/               | Argon2 specification and application security verification guidance.                                                                                                                                          |
| FastAPI / SQLModel / PyJWT / Argon2 documentation | https://fastapi.tiangolo.com ; https://sqlmodel.tiangolo.com ; https://pyjwt.readthedocs.io ; https://argon2-cffi.readthedocs.io | Framework, ORM and security-library reference material.                                                                                                                                                       |
| React / TypeScript / Vite documentation           | https://react.dev ; https://www.typescriptlang.org/docs ; https://vite.dev/guide/                                                | Frontend framework, language and build-tool references.                                                                                                                                                       |
| Supabase / Vercel documentation                   | https://supabase.com/docs ; https://vercel.com/docs                                                                              | Hosted database and deployment configuration references.                                                                                                                                                      |
| AI-assisted development tools                     | Claude Sonnet; Cursor using Grok 4.7; OpenAI Codex; ChatGPT (GPT-6)                                                              | AI-assisted development and documentation support. Suggestions were reviewed against the repository and available test results; Git history does not attribute individual code lines to a particular AI tool. |

## Demonstration group and permission roles

The seed data includes the group “Himalaya Trek Crew”, owned by user1@gearloop-demo.com. It is useful for demonstrating the group permission checks and the difference between ownership and delegated member flags:

> **• user1@gearloop-demo.com — Group owner:** has all group rights implicitly, including creating and updating group rentals, assigning items, renaming or deleting the group, and managing members.
>
> **• user2@gearloop-demo.com — Member:** has the create and update flags; can create and update/cancel eligible pending group rentals, but cannot assign items or manage the group itself.
>
> **• user3@gearloop-demo.com — Member:** has the assign flag only; can assign rental items to members but cannot create or update group rentals or manage the group.

**Evaluator guidance:** use the administrator account to inspect the admin dashboard, moderation, audit and security views. Use the three regular accounts to compare personal data isolation and group permissions.
