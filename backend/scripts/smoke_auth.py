"""Optional manual check of the auth/RBAC flow. Run from backend/:  python scripts/smoke_auth.py
Uses a temporary SQLite database; does not touch your real database."""
import os, sys, time
os.environ.update(DATABASE_URL=os.environ.get("SMOKE_DATABASE_URL") or "sqlite:///" + __import__("tempfile").mkdtemp().replace(chr(92), "/") + "/smoke.db", JWT_SECRET_KEY="x"*40, PASSWORD_PEPPER="pepper-123",
    COOKIE_SECURE="false", SEED_ADMIN_PASSWORD="AdminPass1", SEED_USER_PASSWORD="UserPass1")
sys.path.insert(0, ".")
from fastapi.testclient import TestClient
import jwt
from main import app
from app import seed
from app.config import settings

seed.run()
ok = 0
def check(name, cond, extra=""):
    global ok
    print(("PASS " if cond else "FAIL ") + name, extra if not cond else "")
    ok += bool(cond)
    if not cond: sys.exit(1)

with TestClient(app) as c:
    def login(email, pw, client=c):
        return client.post("/api/v1/auth/login", data={"username": email, "password": pw})
    H = lambda t: {"Authorization": f"Bearer {t}"}

    r = c.post("/api/v1/auth/register", json={"full_name":"Test Person","email":"New@Mail.com","password":"abc12345"})
    check("register 201 lowercases email", r.status_code==201 and r.json()["email"]=="new@mail.com" and r.json()["role"]=="USER", r.text)
    check("duplicate email 409", c.post("/api/v1/auth/register", json={"full_name":"T P","email":"new@mail.com","password":"abc12345"}).status_code==409)
    r = c.post("/api/v1/auth/register", json={"full_name":"T","email":"bad","password":"short"})
    check("validation 422 with errors list", r.status_code==422 and len(r.json()["errors"])==3, r.text)

    check("wrong password 401", login("user1@gearloop-demo.com","nope12345").status_code==401)
    check("unknown email 401 same message", login("zz@x.com","nope12345").json()["detail"]=="Invalid email or password")

    r = login("user1@gearloop-demo.com","UserPass1")
    check("login 200", r.status_code==200, r.text)
    body = r.json(); tok = body["access_token"]
    claims = jwt.decode(tok, settings.jwt_secret_key, algorithms=["HS256"])
    check("token has sub/role/sid, <=15min", claims["role"]=="USER" and "sid" in claims and claims["exp"]-claims["iat"]<=900)
    ck = r.headers["set-cookie"].lower()
    check("refresh cookie httponly+lax+path", "httponly" in ck and "samesite=lax" in ck and "path=/api/v1/auth" in ck)

    check("no token 401", c.get("/api/v1/auth/me").status_code==401)
    check("garbage token 401", c.get("/api/v1/auth/me", headers=H("abc.def.ghi")).status_code==401)
    bad = tok[:-3] + ("AAA" if tok[-3:]!="AAA" else "BBB")
    check("tampered token 401", c.get("/api/v1/auth/me", headers=H(bad)).status_code==401)
    expired = jwt.encode({**claims, "exp": claims["iat"]-10}, settings.jwt_secret_key, algorithm="HS256")
    check("expired token 401", c.get("/api/v1/auth/me", headers=H(expired)).status_code==401)
    none_alg = jwt.encode(claims, None, algorithm="none")
    check("alg=none token 401", c.get("/api/v1/auth/me", headers=H(none_alg)).status_code==401)
    me = c.get("/api/v1/auth/me", headers=H(tok))
    check("me ok with permissions", me.status_code==200 and "rental:create" in me.json()["permissions"] and "user:read" not in me.json()["permissions"])

    # RBAC
    check("user POST category -> 403", c.post("/api/v1/categories", json={"name":"X"}, headers=H(tok)).status_code==403)
    check("anon POST category -> 401", c.post("/api/v1/categories", json={"name":"X"}).status_code==401)
    check("anon GET categories public", c.get("/api/v1/categories").status_code==200)
    a = login("admin1@gearloop-demo.com","AdminPass1", TestClient(app)).json()["access_token"]
    r = c.post("/api/v1/categories", json={"name":"Climbing"}, headers=H(a))
    check("admin POST category 201", r.status_code==201, r.text)
    # role claim forged to ADMIN must NOT grant access (server uses DB role)
    forged = jwt.encode({**claims, "role":"ADMIN"}, settings.jwt_secret_key, algorithm="HS256")
    check("forged role claim still 403", c.post("/api/v1/categories", json={"name":"Y"}, headers=H(forged)).status_code==403)

    # refresh rotation
    old_cookie = c.cookies.get("refresh_token")
    r = c.post("/api/v1/auth/refresh")
    check("refresh 200 + new cookie", r.status_code==200 and c.cookies.get("refresh_token")!=old_cookie, r.text)
    c2 = TestClient(app); c2.cookies.set("refresh_token", old_cookie, path="/api/v1/auth")
    r = c2.post("/api/v1/auth/refresh")
    check("old token within grace -> 401, no revoke", r.status_code==401)
    time.sleep(0) ; settings.refresh_grace_seconds = 0
    r = c2.post("/api/v1/auth/refresh")
    check("reuse after grace -> 401 + session revoked", r.status_code==401)
    settings.refresh_grace_seconds = 10
    rr=c.get("/api/v1/auth/me", headers=H(tok)); check("revoked session kills access token", rr.status_code==401, (rr.status_code, rr.text, claims["sid"]))
    check("refresh with revoked session 401", c.post("/api/v1/auth/refresh").status_code==401)

    # logout + sessions
    u = TestClient(app)
    t1 = login("user2@gearloop-demo.com","UserPass1", u).json()["access_token"]
    u_b = TestClient(app)
    t2 = login("user2@gearloop-demo.com","UserPass1", u_b).json()["access_token"]
    sess = u.get("/api/v1/auth/sessions", headers=H(t1)).json()
    check("two sessions, one current", len(sess)==2 and sum(s["is_current"] for s in sess)==1)
    other = [s for s in sess if not s["is_current"]][0]["id"]
    check("revoke other session 204", u.delete(f"/api/v1/auth/sessions/{other}", headers=H(t1)).status_code==204)
    check("revoked device token now 401", u.get("/api/v1/auth/me", headers=H(t2)).status_code==401)
    other_user = login("user3@gearloop-demo.com","UserPass1", TestClient(app)).json()["access_token"]
    s3 = TestClient(app).get("/api/v1/auth/sessions", headers=H(other_user)).json()[0]["id"]
    check("revoke someone else's session -> 404", u.delete(f"/api/v1/auth/sessions/{s3}", headers=H(t1)).status_code==404)
    check("logout 204", u.post("/api/v1/auth/logout", headers=H(t1)).status_code==204)
    check("after logout token 401", u.get("/api/v1/auth/me", headers=H(t1)).status_code==401)
    check("after logout refresh 401", u.post("/api/v1/auth/refresh").status_code==401)

    # password change
    p = TestClient(app); pt = login("user3@gearloop-demo.com","UserPass1", p).json()["access_token"]
    q = TestClient(app); qt = login("user3@gearloop-demo.com","UserPass1", q).json()["access_token"]
    r = p.post("/api/v1/auth/change-password", json={"current_password":"wrong1234","new_password":"NewPass123"}, headers=H(pt))
    check("wrong current password 400", r.status_code==400 and r.json()["detail"]=="Current password is incorrect")
    check("weak new password 422", p.post("/api/v1/auth/change-password", json={"current_password":"UserPass1","new_password":"allletters"}, headers=H(pt)).status_code==422)
    check("same password 400", p.post("/api/v1/auth/change-password", json={"current_password":"UserPass1","new_password":"UserPass1"}, headers=H(pt)).status_code==400)
    check("change password 204", p.post("/api/v1/auth/change-password", json={"current_password":"UserPass1","new_password":"NewPass123"}, headers=H(pt)).status_code==204)
    check("other session revoked after change", q.get("/api/v1/auth/me", headers=H(qt)).status_code==401)
    check("current session survives", p.get("/api/v1/auth/me", headers=H(pt)).status_code==200)
    check("login with new password", login("user3@gearloop-demo.com","NewPass123").status_code==200)

    # ban -> next request rejected (simulate admin action directly in DB)
    from sqlmodel import Session, select
    from app.database import engine
    from app.users.models import User
    b = TestClient(app); bt = login("user1@gearloop-demo.com","UserPass1", b).json()["access_token"]
    with Session(engine) as s:
        u1 = s.exec(select(User).where(User.email=="user1@gearloop-demo.com")).one(); u1.is_banned=True; s.add(u1); s.commit()
    r = b.get("/api/v1/auth/me", headers=H(bt))
    check("banned user rejected on next request (403)", r.status_code==403 and "banned" in r.json()["detail"].lower())
    r = login("user1@gearloop-demo.com","UserPass1")
    check("banned login 403", r.status_code==403)
    check("banned refresh 403", b.post("/api/v1/auth/refresh").status_code==403)

    # audit contents
    from app.audit.models import AuditLog
    with Session(engine) as s:
        rows = s.exec(select(AuditLog)).all()
        acts = {r.action for r in rows}
    need = {"register","login","login_failed","logout","password_change","password_change_failed","session_revoke","refresh_reuse_detected","category_change"}
    check("audit has events", need <= acts, str(need-acts))
    with Session(engine) as s:
        lf = s.exec(select(AuditLog).where(AuditLog.action=="login_failed")).first()
        check("audit has ip + user agent + email, no secrets", lf.ip and lf.user_agent and "email" in lf.details and not any("password" in k or "token" in k for k in lf.details))

    # error format
    r = c.get("/api/v1/nope")
    check("404 body has detail", "detail" in r.json())
    r = c.get("/api/health"); check("health", r.status_code==200)
print(f"\nALL {ok} CHECKS PASSED")
