"""Optional manual check of the admin dashboard APIs. Run from backend/:  python scripts/smoke_admin.py
Uses a temporary SQLite database; does not touch your real database."""
import csv, io, os, sys, tempfile
from datetime import timedelta

os.environ.update(
    DATABASE_URL=os.environ.get("SMOKE_DATABASE_URL") or "sqlite:///" + tempfile.mkdtemp().replace("\\", "/") + "/smoke.db",
    JWT_SECRET_KEY="x" * 40, PASSWORD_PEPPER="pepper-123", COOKIE_SECURE="false",
    SEED_ADMIN_PASSWORD="AdminPass1", SEED_USER_PASSWORD="UserPass1")
sys.path.insert(0, ".")
from fastapi.testclient import TestClient
from main import app
from app import seed
from app.common import today_shop

seed.run()
passed = 0
def check(name, cond, extra=""):
    global passed
    print(("PASS " if cond else "FAIL ") + name, "" if cond else extra)
    if not cond:
        sys.exit(1)
    passed += 1

class U:
    def __init__(self, email, pw):
        self.c = TestClient(app)
        r = self.c.post("/api/v1/auth/login", data={"username": email, "password": pw})
        assert r.status_code == 200, (email, r.text)
        self.h = {"Authorization": "Bearer " + r.json()["access_token"]}
        self.id = r.json()["user"]["id"]
    def get(self, p, **kw): return self.c.get(p, headers=self.h, **kw)
    def post(self, p, js=None): return self.c.post(p, json=js, headers=self.h)
    def patch(self, p, js=None): return self.c.patch(p, json=js, headers=self.h)
    def delete(self, p): return self.c.delete(p, headers=self.h)

A = "/api/v1/admin"; P = "/api/v1"
T = today_shop(); iso = lambda n: (T + timedelta(days=n)).isoformat()

with TestClient(app) as anon:
    admin1, admin2 = U("admin1@gearloop-demo.com", "AdminPass1"), U("admin2@gearloop-demo.com", "AdminPass1")
    u1, u2, u3 = (U(f"user{i}@gearloop-demo.com", "UserPass1") for i in (1, 2, 3))

    # ---------- access control on every admin endpoint ----------
    endpoints = [("get", "/stats"), ("get", "/users"), ("get", f"/users/{u1.id}"), ("post", f"/users/{u2.id}/ban"),
                 ("post", f"/users/{u2.id}/unban"), ("patch", f"/users/{u2.id}/role"), ("delete", f"/users/{u2.id}/sessions"),
                 ("post", "/users/bulk-ban"), ("post", "/users/bulk-unban"), ("get", "/rentals"), ("post", "/rentals/bulk-delete"),
                 ("delete", "/rentals/1"), ("get", "/groups"), ("post", "/groups/bulk-delete"), ("delete", "/groups/1"),
                 ("get", "/audit"), ("get", "/security"), ("get", "/export/users.csv"), ("get", "/export/rentals.csv"),
                 ("get", "/export/activity.csv")]
    for m, path in endpoints:
        assert getattr(anon, m)(A + path).status_code == 401, ("anon", m, path)
        r = getattr(u1.c, m)(A + path, headers=u1.h)
        assert r.status_code == 403, ("user", m, path, r.status_code)
    check(f"all {len(endpoints)} admin endpoints: anon 401, normal user 403", True)

    # ---------- stats ----------
    s = admin1.get(f"{A}/stats").json()
    check("stats", s["total_users"] == 5 and s["banned_users"] == 0 and s["total_records"] == 6
          and s["total_groups"] == 1 and s["new_users_7d"] == 5 and s["records_by_status"]["PENDING"] == 2, str(s))

    # ---------- users list / filters ----------
    check("list users", admin1.get(f"{A}/users").json()["total"] == 5)
    check("search by name/email", admin1.get(f"{A}/users?q=user").json()["total"] == 3)
    check("filter role=ADMIN", admin1.get(f"{A}/users?role=ADMIN").json()["total"] == 2)
    check("filter status=banned empty", admin1.get(f"{A}/users?status=banned").json()["total"] == 0)
    page = admin1.get(f"{A}/users?size=2&page=2&sort=email&order=asc").json()
    check("pagination + sort", len(page["items"]) == 2 and page["total"] == 5 and page["items"][0]["email"] == "user1@gearloop-demo.com")
    check("bad role filter 422", admin1.get(f"{A}/users?role=BOSS").status_code == 422)
    check("size limit", admin1.get(f"{A}/users?size=101").status_code == 422)
    d = admin1.get(f"{A}/users/{u1.id}").json()
    check("user detail has records, groups, sessions, activity", d["rental_count"] >= 2 and len(d["groups"]) == 1
          and len(d["sessions"]) >= 1 and any(a["action"] == "login" for a in d["recent_activity"]), str(d.keys()))
    check("detail has no password hash", "password" not in str(d).lower().replace("password_change", ""))
    check("detail 404", admin1.get(f"{A}/users/9999").status_code == 404)

    # ---------- ban / unban and the safety rules ----------
    check("ban needs reason (422)", admin1.post(f"{A}/users/{u1.id}/ban", {"reason": "x"}).status_code == 422)
    check("cannot ban yourself 403", admin1.post(f"{A}/users/{admin1.id}/ban", {"reason": "testing"}).status_code == 403)
    r = admin1.post(f"{A}/users/{admin2.id}/ban", {"reason": "testing"})
    check("cannot ban another admin 403", r.status_code == 403 and "another admin" in r.json()["detail"], r.text)
    check("ban unknown 404", admin1.post(f"{A}/users/9999/ban", {"reason": "testing"}).status_code == 404)
    check("user1 works before ban", u1.get(f"{P}/auth/me").status_code == 200)
    r = admin1.post(f"{A}/users/{u1.id}/ban", {"reason": "Spamming listings"})
    check("admin bans user", r.status_code == 200 and r.json()["is_banned"] and r.json()["ban_reason"] == "Spamming listings", r.text)
    r = u1.get(f"{P}/auth/me")
    check("banned user rejected on the VERY NEXT request (still-valid token)", r.status_code == 403 and "banned" in r.json()["detail"].lower(), r.text)
    check("banned user cannot refresh", u1.c.post(f"{P}/auth/refresh").status_code in (401, 403))
    check("banned user cannot log in", anon.post(f"{P}/auth/login", data={"username": "user1@gearloop-demo.com", "password": "UserPass1"}).status_code == 403)
    check("ban twice 409", admin1.post(f"{A}/users/{u1.id}/ban", {"reason": "again please"}).status_code == 409)
    check("banned list", admin1.get(f"{A}/users?status=banned").json()["total"] == 1)
    check("stats count banned", admin1.get(f"{A}/stats").json()["banned_users"] == 1)
    check("unban", admin1.post(f"{A}/users/{u1.id}/unban").json()["is_banned"] is False)
    check("unban twice 409", admin1.post(f"{A}/users/{u1.id}/unban").status_code == 409)
    check("unbanned user can log in again", anon.post(f"{P}/auth/login", data={"username": "user1@gearloop-demo.com", "password": "UserPass1"}).status_code == 200)

    # ---------- role change ----------
    check("cannot change own role 403", admin1.patch(f"{A}/users/{admin1.id}/role", {"role": "USER"}).status_code == 403)
    check("bad role 422", admin1.patch(f"{A}/users/{u3.id}/role", {"role": "ROOT"}).status_code == 422)
    check("same role 409", admin1.patch(f"{A}/users/{u3.id}/role", {"role": "USER"}).status_code == 409)
    check("user3 not admin yet", u3.get(f"{A}/stats").status_code == 403)
    check("promote user3", admin1.patch(f"{A}/users/{u3.id}/role", {"role": "ADMIN"}).json()["role"] == "ADMIN")
    check("role change effective immediately (old token, role read from DB)", u3.get(f"{A}/stats").status_code == 200)
    check("one admin may demote another", admin1.patch(f"{A}/users/{u3.id}/role", {"role": "USER"}).json()["role"] == "USER")
    check("demotion effective immediately", u3.get(f"{A}/stats").status_code == 403)

    # ---------- revoke sessions ----------
    u2b = U("user2@gearloop-demo.com", "UserPass1")
    check("user2 has 2 sessions", len(admin1.get(f"{A}/users/{u2.id}").json()["sessions"]) == 2)
    check("admin revokes all sessions", admin1.delete(f"{A}/users/{u2.id}/sessions").json()["revoked"] == 2)
    check("revoked tokens now 401", u2.get(f"{P}/auth/me").status_code == 401 and u2b.get(f"{P}/auth/me").status_code == 401)
    u2 = U("user2@gearloop-demo.com", "UserPass1")

    # ---------- bulk ban / unban ----------
    r = admin1.post(f"{A}/users/bulk-ban", {"ids": [u2.id, u3.id, admin2.id, admin1.id, 9999, u2.id], "reason": "Bulk cleanup"}).json()
    skipped = {x["id"]: x["reason"] for x in r["skipped"]}
    check("bulk ban applies to users, skips admins/self/unknown/dupes",
          r["applied"] == [u2.id, u3.id] and skipped[admin2.id] == "Admins cannot ban another admin"
          and skipped[admin1.id] == "You cannot ban yourself" and skipped[9999] == "User not found" and len(skipped) == 3, str(r))
    check("bulk-banned user rejected next request", u2.get(f"{P}/auth/me").status_code == 403)
    r = admin1.post(f"{A}/users/bulk-unban", {"ids": [u2.id, u3.id, u1.id]}).json()
    check("bulk unban", r["applied"] == [u2.id, u3.id] and r["skipped"][0]["reason"] == "Not banned", str(r))
    check("bulk needs ids", admin1.post(f"{A}/users/bulk-unban", {"ids": []}).status_code == 422)

    # ---------- moderation ----------
    lst = admin1.get(f"{A}/rentals?status=ISSUED").json()
    check("admin rentals list + filter", lst["total"] == 1 and lst["items"][0]["status"] == "ISSUED")
    issued = lst["items"][0]["id"]
    owner_of_issued = lst["items"][0]["owner_id"]
    check("admin rentals q filter", admin1.get(f"{A}/rentals?q=User Three").json()["total"] >= 1)
    r = admin1.delete(f"{A}/rentals/{issued}").json()
    check("admin deletes ANY record, even issued", r["applied"] == [issued])
    u3 = U("user3@gearloop-demo.com", "UserPass1")
    check("deleted record gone for owner", u3.get(f"{P}/rentals/{issued}").status_code == 404)
    check("deleted twice -> skipped", admin1.delete(f"{A}/rentals/{issued}").json()["skipped"][0]["id"] == issued)
    allr = admin1.get(f"{A}/rentals?size=100").json()["items"]
    ids = [x["id"] for x in allr][:2]
    r = admin1.post(f"{A}/rentals/bulk-delete", {"ids": ids + [99999]}).json()
    check("bulk delete rentals", r["applied"] == ids and r["skipped"][0]["id"] == 99999)
    check("stats records dropped", admin1.get(f"{A}/stats").json()["total_records"] == 3)

    gl = admin1.get(f"{A}/groups").json()
    check("admin groups list", gl["total"] == 1 and gl["items"][0]["member_count"] == 2 and gl["items"][0]["owner_email"] == "user1@gearloop-demo.com")
    gid = gl["items"][0]["id"]
    tent = [g for g in anon.get(f"{P}/gear?size=100").json()["items"] if g["name"] == "2-Person Backpacking Tent"][0]["id"]
    u2 = U("user2@gearloop-demo.com", "UserPass1")  # bulk ban revoked the old session
    gr = u2.post(f"{P}/groups/{gid}/rentals", {"start_date": iso(40), "end_date": iso(41), "gear_item_ids": [tent]}).json()["id"]
    check("approve group rental", admin1.post(f"{P}/rentals/{gr}/approve").status_code == 200)
    u1 = U("user1@gearloop-demo.com", "UserPass1")  # ban revoked the old session
    check("owner can NOT delete group with approved rental", u1.delete(f"{P}/groups/{gid}").status_code == 409)
    r = admin1.delete(f"{A}/groups/{gid}").json()
    check("admin CAN delete it (moderation)", r["applied"] == [gid])
    check("group gone", admin1.get(f"{A}/groups").json()["total"] == 0 and admin1.get(f"{P}/groups/{gid}").status_code == 404)
    check("its approved rental was cancelled (gear released)", u2.get(f"{P}/rentals/{gr}").json()["status"] == "CANCELLED")

    # ---------- audit log ----------
    for _ in range(3):
        anon.post(f"{P}/auth/login", data={"username": "user2@gearloop-demo.com", "password": "wrongpass1"})
    anon.post(f"{P}/auth/login", data={"username": "ghost@nowhere.com", "password": "wrongpass1"})
    au = admin1.get(f"{A}/audit?size=100").json()
    actions = {a["action"] for a in au["items"]}
    check("audit has the required events", {"login", "login_failed", "ban", "unban", "role_change", "delete", "session_revoke"} <= actions, str(actions))
    row = au["items"][0]
    check("audit rows carry user, ip, browser, time", all(k in row for k in ("actor_name", "ip", "user_agent", "created_at")) and row["ip"] and row["user_agent"])
    check("filter by action", all(a["action"] == "ban" for a in admin1.get(f"{A}/audit?action=ban").json()["items"]) and admin1.get(f"{A}/audit?action=ban").json()["total"] >= 3)
    check("filter by several actions", {a["action"] for a in admin1.get(f"{A}/audit?action=ban,unban&size=100").json()["items"]} == {"ban", "unban"})
    check("filter by user", all(a["actor_id"] == admin1.id for a in admin1.get(f"{A}/audit?user_id={admin1.id}").json()["items"]))
    check("filter success=false", admin1.get(f"{A}/audit?success=false").json()["total"] >= 4)
    check("filter by ip", admin1.get(f"{A}/audit?ip=testclient").json()["total"] > 0 and admin1.get(f"{A}/audit?ip=10.9").json()["total"] == 0)
    check("filter by date range", admin1.get(f"{A}/audit?date_from={iso(0)}&date_to={iso(0)}").json()["total"] > 0 and admin1.get(f"{A}/audit?date_to={iso(-1)}").json()["total"] == 0)
    check("search finds typed email of failed login", admin1.get(f"{A}/audit?q=ghost@nowhere.com").json()["total"] == 1)
    check("search by actor name", admin1.get(f"{A}/audit?q=Admin One").json()["total"] > 0)
    check("audit pagination", len(admin1.get(f"{A}/audit?size=5").json()["items"]) == 5)

    # ---------- security view ----------
    sec = admin1.get(f"{A}/security?hours=24").json()
    byacc = {x["email"]: x for x in sec["by_account"]}
    check("security: failures by account", byacc["user2@gearloop-demo.com"]["failures"] == 3 and byacc["ghost@nowhere.com"]["failures"] == 1, str(sec))
    check("security: failures by ip", sec["by_ip"][0]["failures"] == sec["total_failures"] and sec["by_ip"][0]["accounts"] >= 2)
    check("security hours validated", admin1.get(f"{A}/security?hours=0").status_code == 422)

    # ---------- exports ----------
    anon.post(f"{P}/auth/register", json={"full_name": "=HYPERLINK(\"http://evil\")", "email": "evil@mail.com", "password": "Evil12345"})
    def rows(resp):
        assert resp.status_code == 200 and resp.headers["content-type"].startswith("text/csv"), resp.text[:200]
        assert "attachment" in resp.headers["content-disposition"]
        return list(csv.reader(io.StringIO(resp.text)))
    allu = rows(admin1.get(f"{A}/export/users.csv"))
    check("users.csv has header + all users", allu[0][:3] == ["id", "full_name", "email"] and len(allu) == 1 + 6)
    adm = rows(admin1.get(f"{A}/export/users.csv?role=ADMIN"))
    check("users.csv respects filters", len(adm) == 1 + 2 and all(r[4] == "ADMIN" for r in adm[1:]))
    check("users.csv search filter", len(rows(admin1.get(f"{A}/export/users.csv?q=evil"))) == 2)
    evil = [r for r in allu if r[2] == "evil@mail.com"][0]
    check("CSV formula injection neutralised", evil[1].startswith("'="), evil[1])
    rr = rows(admin1.get(f"{A}/export/rentals.csv?status=PENDING"))
    check("rentals.csv respects filters", len(rr) > 1 and all(r[4] == "PENDING" for r in rr[1:]))
    act = rows(admin1.get(f"{A}/export/activity.csv?action=ban"))
    check("activity.csv respects filters", len(act) > 1 and all(r[3] == "ban" for r in act[1:]))
    ex = [a for a in admin1.get(f"{A}/audit?action=export&size=50").json()["items"]]
    check("rentals export log uses readable filter name", any(e["details"].get("filters") == {"status": "PENDING"} for e in ex))
    check("every export is logged with dataset, filters and row count", len(ex) == 5 and
          any(e["details"].get("dataset") == "users" and e["details"].get("filters") == {"role": "ADMIN"} and e["details"].get("rows") == 2 for e in ex), str(ex[:2]))

print(f"\nALL {passed} CHECKS PASSED")
