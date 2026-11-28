# GearLoop — Technical Design Document (TDD)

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
| 1.0 | Nov 2026 | Initial design (scopes in JWT, Docker Compose, Alembic). |
| 2.0 | 24 Nov 2026 | Redesigned to match the repository and the course requirements: SQLModel + Supabase, Vercel deployment, permissions resolved server-side, refresh sessions with rotation, groups, admin dashboard, RLS. |
| 2.1 | 28 Nov 2026 | Final sync with implemented codebase: added pytest auth/RBAC suite, synced project structure, frontend routes, config casing, and marked Phases 1–6 Done. |

---

## 1. Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React + TypeScript (strict), Vite, React Router, native `fetch` wrapper, plain CSS (responsive) |
| Backend | Python 3.11+, FastAPI, Uvicorn (Vercel serverless service) |
| ORM / models | SQLModel (SQLAlchemy 2 + Pydantic v2), psycopg 3 |
| Database | Supabase PostgreSQL through the transaction pooler (`NullPool`) |
| Auth | PyJWT (HS256), `argon2-cffi` (argon2id) with a server-side pepper |
| Verification | Automated: `pytest` (`backend/tests/test_auth_rbac.py`); Manual: Swagger UI (`/api/docs`) and the live checklist (Section 11) |
| Quality | ruff, ESLint, TypeScript strict |
| Hosting | Vercel (one project, two services: frontend and backend) |

Note: libraries such as `passlib` and `python-jose` are avoided because they are poorly maintained.

## 2. Architecture

```
Browser (React SPA)
   │  same origin: https://<project>.vercel.app
   ├── /            → static frontend (SPA fallback to index.html)
   └── /api/*       → rewrite → FastAPI service (serverless)
                            │  SQLModel / psycopg (NullPool)
                            ▼
                     Supabase PostgreSQL (pooler, RLS on, no public policies)
```

Because the SPA and API share one origin, the refresh cookie is first-party. CORS is still restricted to `FRONTEND_ORIGIN` (used for local development with a Vite proxy or a separate origin).

### 2.1 Backend layering
Feature folders, each with `models.py`, `schemas.py`, `service.py` and `router.py`. **Routers contain no database queries and no business rules:** they receive the request, declare the access policy (`require_permission`), call one service function and return the result. Every query, rule and transaction lives in the feature's `service.py` (`auth`, `categories`, `gear`, `rentals`, `groups`, `admin`). Shared modules (`security`, `rbac`, `deps`, `audit`) are reused everywhere. This was a mark deduction on the mid project, so it is kept strictly: a quick `grep` for `session.exec|select(|session.add` in `router.py` files must find nothing.

## 3. Project Structure

```
GearLoop/
├── vercel.json                  # services, /api rewrite, and frontend SPA rewrite (`source: "/((?!api/|assets/).*)"`)
├── .env.example                 # placeholders only
├── README.md                    # live URLs, test accounts (email + role), run/test instructions
├── docs/                        # 01-prd.md, 02-srs.md, 03-tdd.md
├── backend/
│   ├── main.py                  # app, CORS, exception handlers, router registration, lifespan (create_all), local StaticFiles mount for frontend/dist
│   ├── requirements.txt
│   ├── requirements-dev.txt     # pytest
│   ├── app/
│   │   ├── config.py            # Settings from env (fails fast if secrets missing)
│   │   ├── database.py          # engine (NullPool), get_session (raises RuntimeError if VERCEL is set without DATABASE_URL)
│   │   ├── security.py          # hash/verify password (+pepper), JWT create/decode, refresh token helpers
│   │   ├── rbac/                # the ONE authorization module (package)
│   │   │   ├── permissions.py   #   Role, Perm constants, ROLE_PERMISSIONS, require_permission, route-policy check
│   │   │   ├── ownership.py     #   get_visible_rental, can_change, require_change (own records)
│   │   │   └── groups.py        #   GroupAccess, get_group_access, require_owner, require_flag
│   │   ├── deps.py              # get_current_auth, SessionDep, client_info (IP, user agent)
│   │   ├── errors.py            # exception handlers
│   │   ├── common.py            # pagination, CSV helper, utcnow, shop-timezone today
│   │   ├── audit/               # models.py (AuditLog), service.py (log_event)
│   │   ├── users/               # models.py (User), schemas.py
│   │   ├── auth/                # models.py (AuthSession), service.py, router.py, schemas.py
│   │   ├── categories/          # models, schemas, service (queries + rules), router (thin)
│   │   ├── gear/                # models, schemas, service, router
│   │   ├── rentals/             # models, schemas, availability (overlap check), service, router
│   │   ├── groups/              # models, schemas, service, router
│   │   ├── admin/               # router.py (thin) + service.py (stats, users, moderation, audit, security, export)
│   │   └── seed.py              # python -m app.seed
│   └── tests/
│       └── test_auth_rbac.py    # pytest auth & RBAC suite (isolated SQLite test DB)
└── frontend/
    └── src/                     # (SPA fallback rewrite to /index.html lives in root vercel.json)
        ├── main.tsx, App.tsx    # only the router and providers; no UI pieces or fetch calls here
        ├── types/               # TypeScript types, one file per area: user.ts, gear.ts, rental.ts, group.ts, admin.ts, common.ts
        ├── services/            # API calls only (no JSX): client.ts (token store, refresh), auth.ts, categories.ts, gear.ts, rentals.ts, groups.ts, profile.ts, admin.ts
        ├── auth/                # AuthContext.tsx, ProtectedRoute.tsx
        ├── utils/               # gearImages.ts (catalog photo fallback mapping)
        ├── components/          # reusable pieces, one component per file: Layout, NavBar, DataTable, Pagination, Spinner, ErrorBanner, EmptyState, ConfirmDialog, FormField, PasswordInput, StatusBadge, ReasonDialog, AssignmentDialog, GroupRentalForm, GroupRentalEditForm, AdminRentalActions
        └── pages/               # one file per screen: public/, user/, admin/ (pages compose components and call services)
```

### 3.1 Folder structure rules (from the mid-project feedback)
- **Frontend:** UI is split into `src/components/` and `src/pages/` (one component per file); `App.tsx` only wires routes. TypeScript types live in `src/types/`. API calls live in `src/services/`, never inside components.
- **Backend:** business rules and database queries live in each feature's `service.py`; `router.py` files stay thin.

## 4. Database Design

PostgreSQL on Supabase. Tables are created with `SQLModel.metadata.create_all` in the app lifespan (idempotent) and populated by the seed script. There is no Alembic; a schema change after launch means altering tables manually in Supabase or recreating them (acceptable for this project and noted as a limitation). Timestamps are UTC `timestamptz`; rental dates are `date`.

### 4.1 Tables

**users**
| Column | Type | Notes |
|---|---|---|
| id | int PK | |
| full_name | varchar(100) | |
| email | varchar(255) | unique, stored lowercase |
| phone | varchar(20) null | |
| password_hash | text | argon2id of HMAC(pepper, password) |
| role | enum `USER`/`ADMIN` | default `USER` |
| is_banned | bool | default false |
| ban_reason | text null | |
| banned_at | timestamptz null | |
| banned_by | int FK users null | |
| last_login_at | timestamptz null | |
| created_at, updated_at | timestamptz | |

**auth_sessions**
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | used as `sid` in the access token |
| user_id | FK users | index |
| token_hash | char(64) | SHA-256 of current refresh token, unique |
| prev_token_hash | char(64) null | previous token, for reuse detection |
| rotated_at | timestamptz null | for the grace window |
| ip | varchar(45) | |
| user_agent | varchar(300) | |
| created_at, last_used_at, expires_at | timestamptz | sliding 7 days |
| revoked_at | timestamptz null | |

**categories** (existing): id, name (unique), description, is_active, timestamps.

**gear_items**: id, category_id FK, name, description, size_model, daily_rate numeric(10,2), deposit_amount numeric(10,2), condition enum `NEW/GOOD/FAIR/POOR`, status enum `AVAILABLE/MAINTENANCE/RETIRED`, is_active, timestamps. Indexes on category, status, name.

**rentals**: id, owner_id FK users (record owner), group_id FK null, start_date, end_date, status enum `PENDING/APPROVED/REJECTED/ISSUED/RETURNED/CANCELLED`, total_cost, total_deposit, deposit_received bool, late_fee numeric default 0, rejection_reason, issue_notes, return_notes, approved_by / issued_by / returned_by FK null, issued_at, returned_at, cancelled_at, deleted_at null, deleted_by null, timestamps. Indexes: (owner_id), (group_id), (status), (start_date, end_date).

**rental_items**: id, rental_id FK, gear_item_id FK, daily_rate_snapshot, deposit_snapshot, assigned_to FK users null. Unique (rental_id, gear_item_id).

**groups**: id, name varchar(60), description, owner_id FK users, deleted_at null, timestamps. Unique active name per owner.

**group_members**: id, group_id FK, user_id FK, can_create bool, can_update bool, can_assign bool, added_at. Unique (group_id, user_id). The owner is implicit (`groups.owner_id`) and not stored here.

**audit_logs** (append-only): id, actor_id FK null, action varchar(50), entity_type varchar(30) null, entity_id int null, success bool default true, ip varchar(45), user_agent varchar(300), details jsonb, created_at. Indexes: (created_at), (action, created_at), (actor_id), (ip).

### 4.2 Relationships
`users 1─* rentals`, `rentals 1─* rental_items *─1 gear_items`, `categories 1─* gear_items`, `users 1─* groups` (owner), `groups *─* users` via `group_members`, `groups 1─* rentals`, `users 1─* auth_sessions`, `users 1─* audit_logs`.

### 4.3 Supabase security
After tables exist, run `ALTER TABLE <t> ENABLE ROW LEVEL SECURITY;` for every table and add no policies. This blocks Supabase's public REST API (anon key) from reading data. The backend connects through the pooler connection string with a server-side role, which is unaffected. The frontend never uses a Supabase key.

## 5. Authentication Design

### 5.1 Password hashing with pepper
```python
def _prehash(password: str) -> str:
    return hmac.new(settings.password_pepper.encode(), password.encode(), hashlib.sha256).hexdigest()

def hash_password(password): return ph.hash(_prehash(password))          # argon2id
def verify_password(password, stored): 
    try: return ph.verify(stored, _prehash(password))
    except VerifyMismatchError: return False
```
The pepper is an environment variable (never in the database or repository). A fixed dummy hash is verified when the email is unknown, so response time does not reveal which emails exist. Argon2 parameters are tuned so a login stays well within the serverless time limit.

### 5.2 Access token
HS256 JWT signed with `JWT_SECRET_KEY`. Claims: `sub` (user id), `role`, `sid` (session id), `iat`, `exp`, `type="access"`. Lifetime = `ACCESS_TOKEN_EXPIRE_MINUTES` (default 15; startup fails if > 15). Decoding always passes `algorithms=["HS256"]` explicitly. The `role` claim is only a hint for the UI; the server authorizes with the role loaded from the database.

### 5.3 Token verification on every protected request (`deps.get_current_auth`)
```python
def get_current_auth(request, session: SessionDep, token = Depends(oauth2_scheme)):   # auto_error=False
    if not token: raise unauthorized()                      # 401 + WWW-Authenticate: Bearer
    try: claims = decode_access_token(token)                # checks signature, exp, type
    except jwt.PyJWTError: raise unauthorized()
    user = session.get(User, int(claims["sub"]))
    if not user: raise unauthorized()
    if user.is_banned: raise HTTPException(403, "Account is banned")
    auth_session = session.get(AuthSession, claims["sid"])
    if (not auth_session or auth_session.user_id != user.id
        or auth_session.revoked_at or auth_session.expires_at < utcnow()):
        raise unauthorized()
    return CurrentAuth(user=user, session=auth_session)
```
Effects: a ban takes effect on the next request; logout, "revoke session" and password change invalidate access tokens immediately; a role change takes effect on the next request.

### 5.4 Login (`POST /auth/login`, OAuth2 form)
1. Normalize the email (lowercase) and load the user.
2. Verify the password (a dummy hash is verified when no user exists, so timing does not reveal valid emails).
3. On failure: log `login_failed` (details: attempted email, reason `unknown_email|bad_password`; actor is null when the email is unknown) and return 401 "Invalid email or password".
4. If the password is correct but `is_banned`: log `login_failed` (reason `banned`) and return 403.
5. On success: set `last_login_at`, create an `AuthSession` (random refresh token, hash stored, IP, user agent, `expires_at = now + 7 days`), set the cookie, log `login`, and return `{access_token, token_type, expires_in, user}`.

Client IP: first entry of `X-Forwarded-For` (Vercel sets this at the edge), falling back to the socket address. User agent: `User-Agent` header truncated to 300 characters.

### 5.5 Refresh cookie and rotation (`POST /auth/refresh`)
Cookie: `refresh_token=<random 48-byte urlsafe>; HttpOnly; Secure (env COOKIE_SECURE); SameSite=Lax; Path=/api/v1/auth; Max-Age=604800`. SameSite=Lax plus a POST-only endpoint means other sites cannot trigger a refresh with the cookie.

```
h = sha256(cookie)
s = session where token_hash == h
if s is None:
    r = session where prev_token_hash == h
    if r and now - r.rotated_at <= 10s:   401 (retry; do not revoke)  # two tabs racing
    if r:                                 revoke r; log refresh_reuse_detected; 401
    401
if s.revoked_at or s.expires_at < now: 401
if user.is_banned: revoke s; 403
new = random token
s.prev_token_hash = h; s.token_hash = sha256(new); s.rotated_at = now
s.last_used_at = now; s.expires_at = now + 7d
set new cookie; return {access_token, expires_in, user}
```
The frontend keeps a single in-flight refresh promise per tab and retries once on the grace-window 401, so concurrent requests do not cause logout.

### 5.6 Logout, sessions, password change
- `POST /auth/logout`: set `revoked_at` on the current session, clear the cookie, log `logout`.
- `GET /auth/sessions`: own sessions that are not revoked/expired, with `is_current`.
- `DELETE /auth/sessions/{id}` and `POST /auth/sessions/revoke-others`: own sessions only; another user's session id returns 404; logs `session_revoke`.
- `POST /auth/change-password`: verify the current password (wrong → log `password_change_failed`, 400); validate the new one (8–128, one letter, one digit, not equal to current); store the new hash; revoke all other sessions; log `password_change`.

### 5.7 Frontend session handling
```
AuthContext state: { status: "loading" | "authenticated" | "guest", user, permissions }
on app start: status = "loading"; call POST /auth/refresh (cookie)
   success → store access token in memory, status = "authenticated"
   failure → status = "guest"
ProtectedRoute: loading → <Spinner/> (no guest flash, no premature redirect);
   guest → redirect to /login?next=…; wrong role/permission → /403
api client: attaches Authorization: Bearer <token>; on 401 → one refresh (shared promise) and retry once;
   refresh failure → clear state, redirect to /login with "Session expired";
   403 "Account is banned" → logout and show message
```
The access token is held only in memory (never `localStorage`), so XSS cannot read a long-lived credential; the refresh token is inaccessible to JavaScript.

## 6. RBAC Design

### 6.1 One reusable module (`app/rbac/`)
All authorization lives in the `app/rbac` package: `permissions.py` (constants, role map, `require_permission`), `ownership.py` (own records) and `groups.py` (group flags). Everything is imported from `app.rbac`, and no other file compares roles or checks ownership on its own.
```python
class Role(StrEnum): USER = "USER"; ADMIN = "ADMIN"

class Perm:                       # permission constants
    RENTAL_CREATE="rental:create"; RENTAL_READ_OWN="rental:read:own"; RENTAL_UPDATE_OWN="rental:update:own"
    RENTAL_CANCEL_OWN="rental:cancel:own"; RENTAL_DELETE_OWN="rental:delete:own"; GROUP_CREATE="group:create"
    RENTAL_READ_ALL="rental:read:all"; RENTAL_APPROVE="rental:approve"; RENTAL_ISSUE="rental:issue"
    RENTAL_RETURN="rental:return"; RENTAL_CANCEL_ANY="rental:cancel:any"; RENTAL_DELETE_ANY="rental:delete:any"
    GEAR_WRITE="gear:write"; CATEGORY_WRITE="category:write"
    GROUP_READ_ALL="group:read:all"; GROUP_DELETE_ANY="group:delete:any"
    USER_READ="user:read"; USER_BAN="user:ban"; USER_ROLE="user:role"; SESSION_REVOKE_ANY="session:revoke:any"
    STATS_READ="stats:read"; AUDIT_READ="audit:read"; SECURITY_READ="security:read"; EXPORT_READ="export:read"

USER_PERMS  = frozenset({Perm.RENTAL_CREATE, Perm.RENTAL_READ_OWN, Perm.RENTAL_UPDATE_OWN,
                         Perm.RENTAL_CANCEL_OWN, Perm.RENTAL_DELETE_OWN, Perm.GROUP_CREATE})
ADMIN_PERMS = USER_PERMS | {…all admin permissions…}
ROLE_PERMISSIONS = {Role.USER: USER_PERMS, Role.ADMIN: ADMIN_PERMS}

def require_permission(*required: str):
    def checker(auth: CurrentAuth = Depends(get_current_auth)) -> CurrentAuth:
        if not set(required) <= ROLE_PERMISSIONS[auth.user.role]:
            raise HTTPException(403, "Not enough permissions")
        return auth
    return checker
# usage: @router.get("/users", dependencies=[Depends(require_permission(Perm.USER_READ))])
```
Public routes declare no dependency and are listed in an explicit `PUBLIC_ROUTES` allow-list. Authenticated-only routes use `Depends(get_current_auth)`.

**Startup route-policy check:** `assert_route_policies(app)` runs in the lifespan, iterates over `app.routes`, and raises if a route is neither in `PUBLIC_ROUTES` nor has `get_current_auth` or `require_permission` in its dependency tree. This enforces FR-RBAC-3 at startup alongside the pytest suite.

### 6.2 Ownership helpers (`rbac/ownership.py`)
- `get_visible_rental(session, rental_id, auth)`: returns the rental if the user owns it, is a member/owner of its group, or has `rental:read:all`; otherwise 404.
- `can_change(...)` / `require_change(session, rental, user, flag)`: the owner passes; for group rentals a member with the given flag passes; otherwise 403 (visible but not allowed).
- Lists (`/rentals/me`, `/groups`) filter by the current user in the query itself, so other users' records never appear.

### 6.3 Group permission helpers (`rbac/groups.py`)
```python
@dataclass
class GroupAccess: group: Group; is_owner: bool; can_create: bool; can_update: bool; can_assign: bool

def get_group_access(session, group_id, user) -> GroupAccess:   # 404 if not owner/member
def require_owner(access):                  # 403 "Only the group owner can do this"
def require_flag(access, "create"):         # 403 "Requires the 'create' permission in this group"
```
The owner gets `True` for all flags.

### 6.4 Safety rules (in `admin/service.py`)

| Rule | Check | Result |
|---|---|---|
| Admin changes own role | `target.id == actor.id` | 403 |
| Admin bans self or another admin | `target.id == actor.id or target.role == ADMIN` | 403 (skipped in bulk) |
| Admin approves/rejects own rental | `rental.owner_id == actor.id` | 403 |
| Banned user acts | checked in `get_current_auth` | 403 |

Because the actor always remains an admin when changing another user's role, the system can never end up with zero admins.

## 7. REST API

Base path `/api/v1`. Docs at `/api/docs`. Errors: `{"detail": "…"}`. List responses: `{items, total, page, size}`.

### 7.1 Auth

| Method | Path | Access | Description |
|---|---|---|---|
| POST | `/auth/register` | public | Create `USER` account |
| POST | `/auth/login` | public | Login (form: `username`=email, `password`) |
| POST | `/auth/refresh` | public (cookie) | Rotate refresh token, new access token |
| POST | `/auth/logout` | authenticated | Revoke current session |
| GET | `/auth/me` | authenticated | Profile, role, permissions |
| PUT | `/auth/me` | authenticated | Update full name, phone |
| POST | `/auth/change-password` | authenticated | Change password |
| GET | `/auth/sessions` | authenticated | List own sessions |
| DELETE | `/auth/sessions/{id}` | authenticated (own) | Revoke one session |
| POST | `/auth/sessions/revoke-others` | authenticated | Revoke all but current |

### 7.2 Categories and Gear

| Method | Path | Access |
|---|---|---|
| GET | `/categories`, `/categories/{id}` | public |
| POST / PUT / DELETE | `/categories`, `/categories/{id}` | `category:write` (DELETE = deactivate) |
| GET | `/gear` (q, category_id, min_price, max_price, available_from, available_to, sort, order, page, size) | public |
| GET | `/gear/{id}`, `/gear/{id}/availability` | public |
| POST / PUT | `/gear`, `/gear/{id}` | `gear:write` |
| PATCH | `/gear/{id}/status` | `gear:write` |
| DELETE | `/gear/{id}` | `gear:write` (deactivate) |

### 7.3 Rentals

| Method | Path | Access |
|---|---|---|
| POST | `/rentals` | `rental:create` |
| GET | `/rentals/me` | `rental:read:own` (status filter, pagination) |
| GET | `/rentals` | `rental:read:all` (status, from, to, owner_id, group_id, q) |
| GET | `/rentals/overdue` | `rental:read:all` |
| GET | `/rentals/{id}` | `rental:read:own` + visibility (404 otherwise), or `rental:read:all` |
| PUT | `/rentals/{id}` | `rental:update:own` (owner) or group `update`; only while `PENDING` |
| POST | `/rentals/{id}/cancel` | `rental:cancel:own` (owner / group `update`) or `rental:cancel:any` |
| DELETE | `/rentals/{id}` | `rental:delete:own`; soft delete in terminal states or `PENDING` |
| POST | `/rentals/{id}/approve` | `rental:approve` |
| POST | `/rentals/{id}/reject` | `rental:approve` (reason required) |
| POST | `/rentals/{id}/issue` | `rental:issue` |
| POST | `/rentals/{id}/return` | `rental:return` |
| PUT | `/rentals/{id}/assignments` | group `assign` (group rentals only) |

Static paths `/rentals/me` and `/rentals/overdue` are declared **before** `/rentals/{id}` so they are not parsed as an id.

### 7.4 Groups

| Method | Path | Access |
|---|---|---|
| POST | `/groups` | `group:create` |
| GET | `/groups` | authenticated (owned or member) |
| GET | `/groups/{id}` | owner/member (404 otherwise) or `group:read:all` |
| PUT | `/groups/{id}` | owner only (rename, description) |
| DELETE | `/groups/{id}` | owner only (soft delete) |
| POST | `/groups/{id}/members` | owner only (email + flags) |
| PATCH | `/groups/{id}/members/{user_id}` | owner only (flags) |
| DELETE | `/groups/{id}/members/{user_id}` | owner only |
| GET | `/groups/{id}/rentals` | any member |
| POST | `/groups/{id}/rentals` | member with `create` |

### 7.5 Admin (`/admin`)

| Method | Path | Permission |
|---|---|---|
| GET | `/admin/stats` | `stats:read` |
| GET | `/admin/users` (q, role, status, sort, page, size) | `user:read` |
| GET | `/admin/users/{id}` | `user:read` |
| POST | `/admin/users/{id}/ban`, `/unban` | `user:ban` |
| PATCH | `/admin/users/{id}/role` | `user:role` |
| DELETE | `/admin/users/{id}/sessions` | `session:revoke:any` |
| POST | `/admin/users/bulk-ban`, `/bulk-unban` | `user:ban` |
| GET | `/admin/rentals` | `rental:read:all` |
| DELETE | `/admin/rentals/{id}`; POST `/admin/rentals/bulk-delete` | `rental:delete:any` |
| GET | `/admin/groups` | `group:read:all` |
| DELETE | `/admin/groups/{id}`; POST `/admin/groups/bulk-delete` | `group:delete:any` |
| GET | `/admin/audit` (event, user_id, ip, success, from, to, q, page, size) | `audit:read` |
| GET | `/admin/security` (hours) | `security:read` |
| GET | `/admin/export/users.csv`, `/rentals.csv`, `/activity.csv` | `export:read` + the matching read permission |

## 8. Core Business Logic

### 8.1 Availability and double booking
Two ranges overlap when `a.start <= b.end AND a.end >= b.start`.
```
overlap(item_ids, start, end, exclude_rental_id=None):
  select rental_items join rentals
  where gear_item_id in item_ids and rentals.status in ('APPROVED','ISSUED')
    and rentals.deleted_at is null and rentals.start_date <= :end and rentals.end_date >= :start
```
At creation the check rejects with 409. At approval it is repeated inside the transaction after `SELECT … FROM gear_items WHERE id IN (…) ORDER BY id FOR UPDATE` (ordered to avoid deadlocks), so two admins cannot approve conflicting rentals at once. The concurrency path relies on Postgres row locks and is checked manually on the live database.

### 8.2 Pricing and late fee
`days = (end − start).days + 1`; `total_cost = Σ rate_snapshot × days`; `total_deposit = Σ deposit_snapshot`. Late days at return = `max(0, return_date − end_date)`; `late_fee = late_days × LATE_FEE_PER_DAY`. "Today" uses `SHOP_TIMEZONE`.

### 8.3 Rental state machine
```python
TRANSITIONS = {
  "PENDING":  {"APPROVED", "REJECTED", "CANCELLED"},
  "APPROVED": {"ISSUED", "CANCELLED"},
  "ISSUED":   {"RETURNED"},
}
```
Any other transition raises 409. Each successful transition writes an audit event in the same transaction.

### 8.4 Group rules
- Group rentals set `group_id`; `owner_id` is the member who created it.
- `assignments`: list of `{gear_item_id, user_id|null}`; each `user_id` must be the group owner or a member.
- Group delete: refuse (409) if any non-deleted rental of the group is `APPROVED`/`ISSUED`; otherwise cancel its `PENDING` rentals and set `deleted_at`.

### 8.5 Admin operations
- **Ban:** in one transaction set `is_banned`, `ban_reason`, `banned_at`, `banned_by`; set `revoked_at` on all the user's sessions; log `ban`.
- **Bulk ban:** loops over ids, skips self/admins/already banned/not found, applies the rest in one transaction, returns `{applied: [...], skipped: [{id, reason}]}`.
- **Moderation delete:** soft delete of any rental or group whatever its status, with one `delete` audit event per record. Deleting a group also cancels its `PENDING` and `APPROVED` rentals (so the gear is released); `ISSUED` rentals are left as they are. Owners keep the stricter rules (Section 8.4).
- **Role change:** refuses self; logs `role_change` with old and new role.

### 8.6 Filtered list queries and CSV export
Each admin list (users, rentals, audit) is built by one query-builder function that takes a filter object. The list endpoint adds pagination; the CSV endpoint reuses the same builder without pagination (capped at 50,000 rows) and streams the result with `StreamingResponse`. Cells starting with `=`, `+`, `-` or `@` are prefixed with `'`. The export logs `export` with the filter and row count.

### 8.7 Security view queries
```sql
-- by IP
SELECT ip, count(*) AS failures, count(DISTINCT details->>'email') AS accounts, max(created_at) AS last_attempt
FROM audit_logs WHERE action='login_failed' AND created_at >= :since GROUP BY ip ORDER BY failures DESC LIMIT 50;
-- by account
SELECT details->>'email' AS email, count(*) AS failures, count(DISTINCT ip) AS ips, max(created_at) AS last_attempt
FROM audit_logs WHERE action='login_failed' AND created_at >= :since GROUP BY 1 ORDER BY failures DESC LIMIT 50;
```

## 9. Frontend Design

### 9.1 Routes and guards

| Route | Access |
|---|---|
| `/`, `/gear/:id` | public |
| `/login`, `/register` | guest only (redirects authenticated users) |
| `/admin/login` | public (admin portal login) |
| `/my-rentals`, `/rentals/new`, `/rentals/:id` | authenticated |
| `/groups`, `/groups/:id` | authenticated |
| `/profile` (tabs: details, password, sessions) | authenticated |
| `/admin` (overview) | admin |
| `/admin/users`, `/admin/users/:id` | admin |
| `/admin/rentals`, `/admin/groups` | admin |
| `/admin/gear`, `/admin/categories` | admin |
| `/admin/audit`, `/admin/security` | admin |
| `/403`, `*` | public (forbidden / not found pages) |

`ProtectedRoute({ role?, permission? })` reads `AuthContext`; `permissions` come from `/auth/me` and only drive UI visibility. The nav bar shows items by role; admin links appear only for admins.

### 9.2 UX requirements
Every data page implements loading, error and empty states; forms show server validation messages (`errors[]`); destructive actions use a confirm dialog; tables paginate; layout is responsive at mobile widths; the console must be free of errors on main pages. The admin user table supports row selection for bulk ban/unban and shows the reason dialog.

### 9.3 SPA deep links on Vercel
Direct visits to `/admin/users` or `/my-rentals` must return `index.html`. A catch-all rewrite to `/index.html` (excluding `/api/*`) is configured for the frontend service and verified on the live URL.

## 10. Error Handling and Logging

- A global handler returns `{"detail": "Internal server error"}` for unexpected exceptions and logs the stack trace on the server only.
- `RequestValidationError` returns 422 with `{"detail": "Validation failed", "errors": [{"field", "message"}]}`.
- `HTTPException` bodies are `{"detail": "…"}`; 401 responses include `WWW-Authenticate: Bearer`.
- Audit logging uses one `log_event(session, actor, action, entity, success, request, details)` helper that strips any key named like `password`, `token`, `hash` or `pepper`.

## 11. Verification Strategy

Core auth and RBAC rules are verified by the automated pytest suite (`backend/tests/test_auth_rbac.py` using an isolated SQLite test database). Correctness is also checked manually using the OpenAPI docs and the demo accounts, mainly on the live deployment.

| Area | Manual check |
|---|---|
| Tokens | No token → 401; edited/garbage token → 401; wait for expiry or shorten `ACCESS_TOKEN_EXPIRE_MINUTES` locally → 401, then refresh works |
| RBAC | Log in as a user and call `POST /gear` and `GET /admin/users` in Swagger → 403 |
| Ownership | As user2, open user1's rental id → 404 |
| Groups | user2 (no `assign`) tries to assign → 403; user3 (no `create`) creates a group rental → 403; a non-owner renames or deletes the group → 403 |
| Safety rules | Admin changes own role → 403; admin bans admin → 403 |
| Ban | Ban a logged-in user; their next request → 403 and sessions are gone |
| Sessions | Rotation (cookie value changes), logout, list and revoke sessions, password change with wrong current password |
| Double booking | Request overlapping dates for an approved item → 409 |
| Audit | Each action above appears in the audit log with IP and browser |

## 12. Deployment (Vercel + Supabase)

### 12.1 Vercel
One Vercel project from the repository root. `vercel.json` defines the frontend and backend services and rewrites `/api/*` to the backend, so the app and API share an origin. The backend exposes `/api/docs` and `/api/openapi.json`. Environment variables are set in the Vercel dashboard, not in the repository.

### 12.2 Supabase
1. Create the project; copy the **transaction pooler** connection string as `DATABASE_URL`.
2. The app creates tables on startup (`create_all`). Run `python -m app.seed` once against `DATABASE_URL`.
3. Enable RLS on all tables with no policies (Section 4.3).
4. Keep `NullPool` and disabled prepared statements (already configured) for the pooler.

### 12.3 Environment variables (`.env.example` contains placeholders only)

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | Supabase pooler connection string |
| `JWT_SECRET_KEY` | Signing key (≥ 32 random bytes) |
| `PASSWORD_PEPPER` | Server-side pepper for password hashing |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | ≤ 15 (default 15) |
| `REFRESH_TOKEN_EXPIRE_DAYS` | 7 |
| `FRONTEND_ORIGIN` | Allowed CORS origin |
| `COOKIE_SECURE` | `true` in production |
| `MAX_RENTAL_DAYS` | Default 14 |
| `LATE_FEE_PER_DAY` | Default fee per late day |
| `SHOP_TIMEZONE` | Default `Asia/Dhaka` |
| `SEED_ADMIN_PASSWORD`, `SEED_USER_PASSWORD` | Used only by the seed script |

`.env` is git-ignored. If a secret was ever committed it must be rotated.

### 12.4 Seed data and README
The seed script is idempotent and creates:
- Admins: `admin1@gearloop-demo.com`, `admin2@gearloop-demo.com`
- Users: `user1@gearloop-demo.com`, `user2@gearloop-demo.com`, `user3@gearloop-demo.com`
- Group "Himalaya Trek Crew": owner `user1`; member `user2` with `create` + `update`; member `user3` with `assign` only
- Categories, about a dozen gear items, and sample rentals in several statuses (including one overdue issued rental) with dates relative to the run date

The README lists these accounts by user ID (login email) and role, plus the shared group (name, owner, what each member may do). Passwords come from the seed environment variables and are given to the instructor only in the submission form and the PDF report, never in the README or the repository.

### 12.5 Live verification checklist
Register/login/logout; reload keeps the session; ≤15-minute token expiry then refresh (for the demo video, set `ACCESS_TOKEN_EXPIRE_MINUTES` to 1 on Vercel so expiry and refresh are visible in devtools within a minute, and restore it afterwards); session list and revoke; password change; user blocked from admin endpoints (403); other user's rental returns 404; group flags enforced; admin ban makes the user's next request fail; bulk actions; moderation delete; audit log and security view show events with IP and browser; CSV exports; deep links work; no console errors.

## 13. Security Risks and Mitigations

| Threat | Mitigation |
|---|---|
| Stolen access token | Short life (≤ 15 min), session check on every request, revoke on logout/ban/password change |
| Stolen refresh token | httpOnly cookie, hashed at rest, rotation, reuse detection revokes the session |
| XSS reading credentials | Access token only in memory; refresh token unreadable by JS; React escapes output |
| CSRF on refresh/logout | SameSite=Lax cookie, POST-only, first-party same-origin |
| Brute force / credential stuffing | Failures logged with IP and browser and visible in the security view; argon2 slows guessing; automatic lockout is an accepted, documented gap |
| User enumeration | Same 401 message, dummy hash verify for unknown emails |
| Database leak | argon2id with pepper held outside the database |
| Privilege escalation / IDOR | Server-side permissions from DB role, ownership checks (404), group flags, route-policy test |
| Admin abuse / lockout | Self-role-change and admin-ban rules; all actions audited |
| CSV formula injection | Cell neutralization on export |
| Public DB access via Supabase API | RLS enabled with no policies; no Supabase key in the frontend |
| Secret leakage | Environment variables only; `.env.example` placeholders |

## 14. Development Plan

| Phase | Work | Status |
|---|---|---|
| 0 | Categories CRUD, Supabase config (NullPool), Vercel rewrite, basic React page | Done |
| 1 | `config`, `security`, `users`, `auth` (register, login, refresh, logout, sessions, change password), `audit`, `rbac`, `deps`; guard categories | Done |
| 2 | Gear, rentals (create, approve, issue, return, cancel, delete), overlap check | Done |
| 3 | Groups and group rentals with member permissions | Done |
| 4 | Admin APIs: stats, users, ban/unban, role, sessions, bulk, moderation, audit, security, exports | Done |
| 5 | Frontend: router, AuthContext, guards, catalog, rentals, groups, profile, admin pages | Done |
| 6 | Seed, README, live verification, automated pytest suite | Done |

Viva on 26 Nov: be ready to explain the token flow (Sections 5.2–5.5), the RBAC module (Section 6) and any file at random.

## 15. Future Improvements
Email verification and password reset, payments, gear images, notifications, group ownership transfer and leaving groups, Alembic migrations, a shared rate-limit store, reports (utilization and popularity).
