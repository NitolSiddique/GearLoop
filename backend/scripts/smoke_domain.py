"""Optional manual check of gear, rentals and groups. Run from backend/:  python scripts/smoke_domain.py
Uses a temporary SQLite database; does not touch your real database."""
import os, sys, tempfile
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
    """A logged-in test user with its own client."""
    def __init__(self, email, pw):
        self.c = TestClient(app)
        r = self.c.post("/api/v1/auth/login", data={"username": email, "password": pw})
        assert r.status_code == 200, r.text
        self.h = {"Authorization": "Bearer " + r.json()["access_token"]}
    def get(self, p, **kw): return self.c.get(p, headers=self.h, **kw)
    def post(self, p, js=None): return self.c.post(p, json=js, headers=self.h)
    def put(self, p, js=None): return self.c.put(p, json=js, headers=self.h)
    def patch(self, p, js=None): return self.c.patch(p, json=js, headers=self.h)
    def delete(self, p): return self.c.delete(p, headers=self.h)

T = today_shop()
iso = lambda n: (T + timedelta(days=n)).isoformat()
P = "/api/v1"

with TestClient(app) as anon:
    # ---------------- gear ----------------
    r = anon.get(f"{P}/gear?size=100").json()
    check("public gear list", r["total"] == 12 and r["page"] == 1)
    gear = {g["name"]: g for g in r["items"]}
    check("pagination size", len(anon.get(f"{P}/gear?size=5").json()["items"]) == 5)
    check("size > 100 rejected", anon.get(f"{P}/gear?size=500").status_code == 422)
    top = anon.get(f"{P}/gear?sort=daily_rate&order=desc").json()["items"][0]
    check("sort by rate desc", top["name"] == "Single Kayak" and top["category_name"] == "Water Sports")
    check("keyword filter", [g["name"] for g in anon.get(f"{P}/gear?q=kayak").json()["items"]] == ["Single Kayak"])
    check("price filter", all(g["daily_rate"] <= 5 for g in anon.get(f"{P}/gear?max_price=5").json()["items"]))
    check("only one date -> 422", anon.get(f"{P}/gear?available_from={iso(3)}").status_code == 422)
    avail = anon.get(f"{P}/gear?available_from={iso(3)}&available_to={iso(4)}&size=100").json()["items"]
    names = {g["name"] for g in avail}
    check("approved kayak excluded for its dates", "Single Kayak" not in names and "Mountain Bike" in names)
    check("maintenance item excluded from availability", "Camp Stove" not in names)
    kid = gear["Single Kayak"]["id"]
    check("availability endpoint shows booking", anon.get(f"{P}/gear/{kid}/availability").json()[0]["status"] == "APPROVED")

    admin1, admin2 = U("admin1@gearloop-demo.com", "AdminPass1"), U("admin2@gearloop-demo.com", "AdminPass1")
    u1, u2, u3 = (U(f"user{i}@gearloop-demo.com", "UserPass1") for i in (1, 2, 3))
    cat = anon.get(f"{P}/categories").json()[0]["id"]
    body = {"category_id": cat, "name": "Headlamp", "daily_rate": 2.5, "deposit_amount": 8, "condition": "NEW"}
    check("anon create gear 401", anon.post(f"{P}/gear", json=body).status_code == 401)
    check("user create gear 403", u1.post(f"{P}/gear", body).status_code == 403)
    r = admin1.post(f"{P}/gear", body)
    check("admin create gear 201", r.status_code == 201 and r.json()["daily_rate"] == 2.5, r.text)
    gid = r.json()["id"]
    check("bad rate 422", admin1.post(f"{P}/gear", {**body, "daily_rate": 0}).status_code == 422)
    check("bad category 422", admin1.post(f"{P}/gear", {**body, "category_id": 9999}).status_code == 422)
    check("admin update gear", admin1.put(f"{P}/gear/{gid}", {**body, "name": "Headlamp Pro"}).json()["name"] == "Headlamp Pro")
    check("user cannot change status", u1.patch(f"{P}/gear/{gid}/status", {"status": "MAINTENANCE"}).status_code == 403)
    check("admin status -> maintenance", admin1.patch(f"{P}/gear/{gid}/status", {"status": "MAINTENANCE"}).json()["status"] == "MAINTENANCE")
    r = u1.post(f"{P}/rentals", {"start_date": iso(1), "end_date": iso(2), "gear_item_ids": [gid]})
    check("maintenance gear cannot be rented 409", r.status_code == 409, r.text)
    check("admin deactivate gear", admin1.delete(f"{P}/gear/{gid}").status_code == 204)
    check("deactivated gear hidden 404", anon.get(f"{P}/gear/{gid}").status_code == 404)

    # ---------------- rentals: validation & pricing ----------------
    tent, poles, bike, kayak = (gear[n]["id"] for n in ("2-Person Backpacking Tent", "Trekking Poles (pair)", "Mountain Bike", "Single Kayak"))
    mk = lambda s, e, ids: {"start_date": iso(s), "end_date": iso(e), "gear_item_ids": ids}
    check("past start 422", u1.post(f"{P}/rentals", mk(-1, 1, [tent])).status_code == 422)
    check("end before start 422", u1.post(f"{P}/rentals", mk(5, 3, [tent])).status_code == 422)
    check("longer than 14 days 422", u1.post(f"{P}/rentals", mk(20, 40, [tent])).status_code == 422)
    check("unknown gear 422", u1.post(f"{P}/rentals", mk(20, 21, [99999])).status_code == 422)
    check("no items 422", u1.post(f"{P}/rentals", mk(20, 21, [])).status_code == 422)
    check("duplicate items 422", u1.post(f"{P}/rentals", mk(20, 21, [tent, tent])).status_code == 422)
    check("anon rental 401", anon.post(f"{P}/rentals", json=mk(20, 21, [tent])).status_code == 401)
    r = u1.post(f"{P}/rentals", mk(20, 22, [tent, poles]))
    check("create rental 201 PENDING with pricing", r.status_code == 201 and r.json()["status"] == "PENDING"
          and r.json()["total_cost"] == 39.0 and r.json()["total_deposit"] == 45.0 and r.json()["days"] == 3, r.text)
    rid = r.json()["id"]

    # ---------------- double booking ----------------
    r = u1.post(f"{P}/rentals", mk(4, 5, [kayak]))
    check("overlap with approved rental 409", r.status_code == 409 and "Single Kayak" in r.json()["detail"], r.text)
    check("adjacent dates allowed", u1.post(f"{P}/rentals", mk(5, 6, [kayak])).status_code == 201)
    a = u1.post(f"{P}/rentals", mk(30, 31, [bike])).json()["id"]
    b = u2.post(f"{P}/rentals", mk(31, 32, [bike])).json()["id"]
    check("two pending overlaps are allowed", True)
    check("user cannot approve 403", u1.post(f"{P}/rentals/{a}/approve").status_code == 403)
    check("admin approves first", admin1.post(f"{P}/rentals/{a}/approve").json()["status"] == "APPROVED")
    r = admin1.post(f"{P}/rentals/{b}/approve")
    check("approving the conflicting one -> 409", r.status_code == 409, r.text)
    check("approve non-pending 409", admin1.post(f"{P}/rentals/{a}/approve").status_code == 409)

    # ---------------- ownership ----------------
    check("owner reads own rental", u1.get(f"{P}/rentals/{rid}").status_code == 200)
    check("other user -> 404", u2.get(f"{P}/rentals/{rid}").status_code == 404)
    check("admin can read any", admin1.get(f"{P}/rentals/{rid}").status_code == 200)
    mine = u1.get(f"{P}/rentals/me").json()
    check("/me lists only mine", mine["total"] >= 1 and all(x["owner_id"] == mine["items"][0]["owner_id"] for x in mine["items"]))
    check("user cannot list all 403", u1.get(f"{P}/rentals").status_code == 403)
    check("admin lists all", admin1.get(f"{P}/rentals").json()["total"] > mine["total"])
    check("other user cannot cancel 404", u2.post(f"{P}/rentals/{rid}/cancel").status_code == 404)
    check("other user cannot edit 404", u2.put(f"{P}/rentals/{rid}", mk(21, 22, [tent])).status_code == 404)
    check("other user cannot delete 404", u2.delete(f"{P}/rentals/{rid}").status_code == 404)

    # ---------------- edit / cancel / delete ----------------
    r = u1.put(f"{P}/rentals/{rid}", mk(21, 22, [tent]))
    check("edit pending", r.status_code == 200 and r.json()["total_cost"] == 18.0 and len(r.json()["items"]) == 1, r.text)
    check("edit approved 409", u1.put(f"{P}/rentals/{a}", mk(40, 41, [bike])).status_code == 409)
    check("owner cancels pending", u1.post(f"{P}/rentals/{rid}/cancel").json()["status"] == "CANCELLED")
    check("cancel twice 409", u1.post(f"{P}/rentals/{rid}/cancel").status_code == 409)
    check("owner deletes cancelled", u1.delete(f"{P}/rentals/{rid}").status_code == 204)
    check("deleted rental gone 404", u1.get(f"{P}/rentals/{rid}").status_code == 404)
    check("cannot delete approved 409", u1.delete(f"{P}/rentals/{a}").status_code == 409)

    # ---------------- admin lifecycle ----------------
    own = admin1.post(f"{P}/rentals", mk(40, 41, [poles])).json()["id"]
    check("admin cannot approve own 403", admin1.post(f"{P}/rentals/{own}/approve").status_code == 403)
    check("admin cannot reject own 403", admin1.post(f"{P}/rentals/{own}/reject", {"reason": "nope"}).status_code == 403)
    check("other admin approves", admin2.post(f"{P}/rentals/{own}/approve").status_code == 200)
    check("reject needs a reason", admin1.post(f"{P}/rentals/{b}/reject", {"reason": "x"}).status_code == 422)
    r = admin1.post(f"{P}/rentals/{b}/reject", {"reason": "Item is booked by someone else"})
    check("reject with reason", r.json()["status"] == "REJECTED" and r.json()["rejection_reason"], r.text)
    check("issue a pending rental 409", u1.post(f"{P}/rentals", mk(50, 51, [tent])).status_code == 201 and
          admin1.post(f"{P}/rentals/{u1.get(f'{P}/rentals/me').json()['items'][0]['id']}/issue", {}).status_code == 409)
    check("user cannot issue 403", u1.post(f"{P}/rentals/{a}/issue", {}).status_code == 403)
    r = admin1.post(f"{P}/rentals/{a}/issue", {"notes": "Good condition", "deposit_received": True})
    check("issue approved", r.json()["status"] == "ISSUED" and r.json()["deposit_received"] is True, r.text)
    check("cannot cancel issued 409", u1.post(f"{P}/rentals/{a}/cancel").status_code == 409)

    overdue = admin1.get(f"{P}/rentals/overdue").json()
    check("overdue list has the seeded one", overdue["total"] == 1 and overdue["items"][0]["is_overdue"] is True)
    check("user cannot see overdue 403", u1.get(f"{P}/rentals/overdue").status_code == 403)
    oid = overdue["items"][0]["id"]
    check("return date in future 422", admin1.post(f"{P}/rentals/{oid}/return", {"return_date": iso(2)}).status_code == 422)
    r = admin1.post(f"{P}/rentals/{oid}/return", {"notes": "Slightly dirty"})
    check("late fee = 3 days x 5", r.json()["status"] == "RETURNED" and r.json()["late_fee"] == 15.0, r.text)
    check("return twice 409", admin1.post(f"{P}/rentals/{oid}/return", {}).status_code == 409)
    r = admin1.post(f"{P}/rentals/{a}/return", {})
    check("on-time return has no late fee", r.status_code == 200 and r.json()["late_fee"] == 0, r.text)

    # ---------------- groups ----------------
    outsider = TestClient(app)
    outsider.post(f"{P}/auth/register", json={"full_name": "Out Sider", "email": "outsider@mail.com", "password": "Outside123"})
    out = U("outsider@mail.com", "Outside123")
    g1 = u1.get(f"{P}/groups").json()
    check("owner sees group as owner", len(g1) == 1 and g1[0]["my_role"] == "owner" and g1[0]["member_count"] == 2)
    gid = g1[0]["id"]
    check("user2 member flags", u2.get(f"{P}/groups").json()[0]["my_permissions"] == {"create": True, "update": True, "assign": False})
    check("user3 member flags", u3.get(f"{P}/groups").json()[0]["my_permissions"] == {"create": False, "update": False, "assign": True})
    check("outsider sees no groups", out.get(f"{P}/groups").json() == [])
    check("outsider group detail 404", out.get(f"{P}/groups/{gid}").status_code == 404)
    check("admin read-only view", admin1.get(f"{P}/groups/{gid}").json()["my_role"] == "admin")
    check("detail lists members", len(u1.get(f"{P}/groups/{gid}").json()["members"]) == 2)

    gr = mk(60, 62, [tent])
    check("member with create can add rental", u2.post(f"{P}/groups/{gid}/rentals", gr).status_code == 201)
    check("member without create 403", u3.post(f"{P}/groups/{gid}/rentals", gr).status_code == 403)
    check("outsider 404", out.post(f"{P}/groups/{gid}/rentals", gr).status_code == 404)
    r = u1.post(f"{P}/groups/{gid}/rentals", mk(63, 64, [poles]))
    check("owner implicitly can create", r.status_code == 201, r.text)
    grid = r.json()["id"]
    gl = u3.get(f"{P}/groups/{gid}/rentals").json()
    check("every member sees group rentals", gl["total"] >= 3 and all(x["group_id"] == gid for x in gl["items"]))
    check("member views group rental by id", u3.get(f"{P}/rentals/{grid}").status_code == 200)
    check("outsider cannot view it", out.get(f"{P}/rentals/{grid}").status_code == 404)
    check("member with update edits", u2.put(f"{P}/rentals/{grid}", mk(63, 65, [poles])).status_code == 200)
    check("member without update 403", u3.put(f"{P}/rentals/{grid}", mk(63, 66, [poles])).status_code == 403)
    check("assign without flag 403", u2.put(f"{P}/rentals/{grid}/assignments", {"assignments": [{"gear_item_id": poles, "user_id": u2.get(f'{P}/auth/me').json()['id']}]}).status_code == 403)
    u2id, u3id = u2.get(f"{P}/auth/me").json()["id"], u3.get(f"{P}/auth/me").json()["id"]
    r = u3.put(f"{P}/rentals/{grid}/assignments", {"assignments": [{"gear_item_id": poles, "user_id": u2id}]})
    check("member with assign assigns", r.status_code == 200 and r.json()["items"][0]["assigned_to"] == u2id, r.text)
    oid_user = out.get(f"{P}/auth/me").json()["id"]
    check("assign to non-member 422", u3.put(f"{P}/rentals/{grid}/assignments", {"assignments": [{"gear_item_id": poles, "user_id": oid_user}]}).status_code == 422)
    check("assign on personal rental 409", u1.put(f"{P}/rentals/{a}/assignments", {"assignments": [{"gear_item_id": bike, "user_id": None}]}).status_code == 409)
    check("member without cancel perm (user3) 403", u3.post(f"{P}/rentals/{grid}/cancel").status_code == 403)

    # owner-only actions
    check("member rename 403", u2.put(f"{P}/groups/{gid}", {"name": "Hacked Name"}).status_code == 403)
    check("assign-only member rename 403", u3.put(f"{P}/groups/{gid}", {"name": "Hacked Name"}).status_code == 403)
    check("outsider rename 404", out.put(f"{P}/groups/{gid}", {"name": "Hacked Name"}).status_code == 404)
    check("member delete 403", u2.delete(f"{P}/groups/{gid}").status_code == 403)
    check("member add member 403", u2.post(f"{P}/groups/{gid}/members", {"email": "outsider@mail.com"}).status_code == 403)
    check("member change perms 403", u2.patch(f"{P}/groups/{gid}/members/{u3id}", {"can_create": True, "can_update": True, "can_assign": True}).status_code == 403)
    check("member remove member 403", u2.delete(f"{P}/groups/{gid}/members/{u3id}").status_code == 403)
    check("owner renames", u1.put(f"{P}/groups/{gid}", {"name": "Himalaya Crew 2"}).json()["name"] == "Himalaya Crew 2")
    r = u1.post(f"{P}/groups/{gid}/members", {"email": "Outsider@Mail.com", "can_assign": True})
    check("owner adds member by email", r.status_code == 201 and r.json()["can_assign"] is True, r.text)
    check("duplicate member 409", u1.post(f"{P}/groups/{gid}/members", {"email": "outsider@mail.com"}).status_code == 409)
    check("unknown email 404", u1.post(f"{P}/groups/{gid}/members", {"email": "nobody@mail.com"}).status_code == 404)
    check("add owner 409", u1.post(f"{P}/groups/{gid}/members", {"email": "user1@gearloop-demo.com"}).status_code == 409)
    check("new member now sees group", out.get(f"{P}/groups/{gid}").status_code == 200)
    r = u1.patch(f"{P}/groups/{gid}/members/{oid_user}", {"can_create": True, "can_update": False, "can_assign": False})
    check("owner changes flags", r.json()["can_create"] is True and r.json()["can_assign"] is False)
    out.put(f"{P}/rentals/{grid}/assignments", {"assignments": []})
    u3.put(f"{P}/rentals/{grid}/assignments", {"assignments": [{"gear_item_id": poles, "user_id": oid_user}]})
    check("owner removes member", u1.delete(f"{P}/groups/{gid}/members/{oid_user}").status_code == 204)
    check("removed member loses access 404", out.get(f"{P}/groups/{gid}").status_code == 404)
    check("their assignments cleared", u1.get(f"{P}/rentals/{grid}").json()["items"][0]["assigned_to"] is None)
    check("duplicate group name 409", u1.post(f"{P}/groups", {"name": "himalaya crew 2"}).status_code == 409)
    check("short group name 422", u1.post(f"{P}/groups", {"name": "ab"}).status_code == 422)

    # group delete rules
    gnew = u1.post(f"{P}/groups", {"name": "Weekend Riders"}).json()["id"]
    u1.post(f"{P}/groups/{gnew}/members", {"email": "user2@gearloop-demo.com", "can_create": True})
    pend = u2.post(f"{P}/groups/{gnew}/rentals", mk(70, 71, [bike])).json()["id"]
    check("delete group with pending rental -> cancels it", u1.delete(f"{P}/groups/{gnew}").status_code == 204)
    check("deleted group 404", u1.get(f"{P}/groups/{gnew}").status_code == 404)
    check("its pending rental was cancelled", u2.get(f"{P}/rentals/{pend}").json()["status"] == "CANCELLED")
    gb = u1.post(f"{P}/groups", {"name": "Busy Group"}).json()["id"]
    u1.post(f"{P}/groups/{gb}/members", {"email": "user2@gearloop-demo.com", "can_create": True})
    ap = u2.post(f"{P}/groups/{gb}/rentals", mk(80, 81, [kayak])).json()["id"]
    admin1.post(f"{P}/rentals/{ap}/approve")
    check("group with approved rental cannot be deleted 409", u1.delete(f"{P}/groups/{gb}").status_code == 409)

    # audit trail written
    from sqlmodel import Session, select
    from app.database import engine
    from app.audit.models import AuditLog
    with Session(engine) as s:
        acts = {r.action for r in s.exec(select(AuditLog)).all()}
    need = {"rental_create", "rental_approve", "rental_reject", "rental_issue", "rental_return", "rental_cancel",
            "gear_change", "group_create", "group_rename", "group_delete", "member_change", "delete", "rental_assign"}
    check("audit events recorded", need <= acts, str(need - acts))

print(f"\nALL {passed} CHECKS PASSED")
