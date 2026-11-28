# GearLoop

Sports & outdoor gear rental management system (CSE309 Final Project).

React + TypeScript frontend, FastAPI backend, Supabase PostgreSQL, deployed on Vercel.

- **Live app:** https://gearloop-rouge.vercel.app
- **API docs:** https://gearloop-rouge.vercel.app/api/docs
- **Documentation:** [`docs/01-prd.md`](docs/01-prd.md), [`docs/02-srs.md`](docs/02-srs.md), [`docs/03-tdd.md`](docs/03-tdd.md)

## Test accounts

Passwords are given to the instructor only in the submission form and the PDF report (never in this repository).

| User ID (login email) | Role |
|---|---|
| admin1@gearloop-demo.com | ADMIN |
| admin2@gearloop-demo.com | ADMIN |
| user1@gearloop-demo.com | USER |
| user2@gearloop-demo.com | USER |
| user3@gearloop-demo.com | USER |

### Shared group with mixed permissions

Group **Himalaya Trek Crew**, owner **user1@gearloop-demo.com**.

| Member | What they may do in the group |
|---|---|
| user1 (owner) | Everything: create and edit group rentals, assign items, plus rename or delete the group and manage members |
| user2 | View, create group rentals, edit/cancel pending group rentals (no assigning) |
| user3 | View and assign items to members (cannot create or edit rentals) |

Sample data (gear, rentals in every status including an overdue one, and a group rental) is created by the seed script.

## Run locally

```bash
# 1. configure
cp .env.example .env        # fill in JWT_SECRET_KEY, PASSWORD_PEPPER, DATABASE_URL, seed passwords

# 2. backend (from the backend/ folder)
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m app.seed                                     # creates tables, demo accounts, categories
uvicorn main:app --reload                              # http://localhost:8000/api/docs

# 3. frontend (from the frontend/ folder)
npm install && npm run dev                             # http://localhost:5173
```

`.env` is git-ignored. Only `.env.example` (placeholders) is committed.

## Security overview

- Passwords: argon2id with a server-side pepper (`PASSWORD_PEPPER`).
- Access token: JWT, 15 minutes, holds user id and role; verified on every request.
- Refresh token: random, httpOnly cookie, stored hashed, rotated on every use, reuse is detected.
- Roles `USER` / `ADMIN`; permissions are resolved on the server from the role in the database (`backend/app/rbac.py`).
- Banned users and revoked sessions are rejected on the very next request.
- Failed logins, logins, logouts, password changes and admin actions are written to an audit log with IP and browser.
