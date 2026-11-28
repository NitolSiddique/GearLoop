"""Pytest suite for JWT auth, token rejection, and RBAC rules using an isolated temp DB."""
import os
import sys
import tempfile
from pathlib import Path

import jwt
import pytest

_TEST_DB = Path(tempfile.mkdtemp()) / "test_gearloop.db"
os.environ.update(
    DATABASE_URL=f"sqlite:///{_TEST_DB.as_posix()}",
    JWT_SECRET_KEY="test-jwt-secret-key-at-least-32-chars-long",
    PASSWORD_PEPPER="test-pepper-secret",
    COOKIE_SECURE="false",
    SEED_ADMIN_PASSWORD="AdminPass1",
    SEED_USER_PASSWORD="UserPass1",
)

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient  # noqa: E402
from app import seed  # noqa: E402
from app.config import settings  # noqa: E402
from main import app  # noqa: E402


@pytest.fixture(scope="module")
def client():
    seed.run()
    with TestClient(app) as test_client:
        yield test_client


def _login(client: TestClient, email: str, password: str):
    return client.post("/api/v1/auth/login", data={"username": email, "password": password})


def _auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_login_success_and_failure(client: TestClient):
    ok = _login(client, "user1@gearloop-demo.com", "UserPass1")
    assert ok.status_code == 200
    body = ok.json()
    assert "access_token" in body
    assert body["user"]["email"] == "user1@gearloop-demo.com"
    assert "httponly" in ok.headers["set-cookie"].lower()

    bad_pw = _login(client, "user1@gearloop-demo.com", "WrongPass1")
    assert bad_pw.status_code == 401
    assert bad_pw.json()["detail"] == "Invalid email or password"

    unknown = _login(client, "nobody@example.com", "WrongPass1")
    assert unknown.status_code == 401
    assert unknown.json()["detail"] == "Invalid email or password"


def test_token_rejection_missing_tampered_expired(client: TestClient):
    assert client.get("/api/v1/auth/me").status_code == 401
    assert client.get("/api/v1/auth/me", headers=_auth_header("not.a.jwt")).status_code == 401

    tok = _login(client, "user1@gearloop-demo.com", "UserPass1").json()["access_token"]
    tampered = tok[:-3] + ("AAA" if tok[-3:] != "AAA" else "BBB")
    assert client.get("/api/v1/auth/me", headers=_auth_header(tampered)).status_code == 401

    claims = jwt.decode(tok, settings.jwt_secret_key, algorithms=["HS256"])
    expired = jwt.encode(
        {**claims, "exp": claims["iat"] - 10},
        settings.jwt_secret_key,
        algorithm="HS256",
    )
    assert client.get("/api/v1/auth/me", headers=_auth_header(expired)).status_code == 401


def test_rbac_rental_ownership_idor(client: TestClient):
    u1_tok = _login(client, "user1@gearloop-demo.com", "UserPass1").json()["access_token"]
    u2_tok = _login(client, "user2@gearloop-demo.com", "UserPass1").json()["access_token"]

    # Find a personal (non-group) rental owned by user1
    u1_rentals = client.get("/api/v1/rentals/me", headers=_auth_header(u1_tok)).json()["items"]
    personal = next(r for r in u1_rentals if r["group_id"] is None)

    assert client.get(f"/api/v1/rentals/{personal['id']}", headers=_auth_header(u2_tok)).status_code == 404
    assert (
        client.delete(f"/api/v1/rentals/{personal['id']}", headers=_auth_header(u2_tok)).status_code
        in (403, 404)
    )


def test_rbac_group_owner_only_actions(client: TestClient):
    u2_tok = _login(client, "user2@gearloop-demo.com", "UserPass1").json()["access_token"]
    groups = client.get("/api/v1/groups", headers=_auth_header(u2_tok)).json()
    crew = next(g for g in groups if g["name"] == "Himalaya Trek Crew")

    # user2 has create/update permissions in the seeded group, but is NOT the owner
    assert (
        client.put(
            f"/api/v1/groups/{crew['id']}",
            headers=_auth_header(u2_tok),
            json={"name": "Hijacked Crew", "description": "no"},
        ).status_code
        == 403
    )
    assert (
        client.delete(f"/api/v1/groups/{crew['id']}", headers=_auth_header(u2_tok)).status_code
        == 403
    )


def test_rbac_admin_safety_self_role_and_ban_admin(client: TestClient):
    admin1_login = _login(client, "admin1@gearloop-demo.com", "AdminPass1").json()
    a1_tok = admin1_login["access_token"]
    a1_id = admin1_login["user"]["id"]

    users = client.get("/api/v1/admin/users", headers=_auth_header(a1_tok)).json()["items"]
    admin2 = next(u for u in users if u["email"] == "admin2@gearloop-demo.com")

    # Admin cannot change their own role
    assert (
        client.patch(
            f"/api/v1/admin/users/{a1_id}/role",
            headers=_auth_header(a1_tok),
            json={"role": "USER"},
        ).status_code
        == 403
    )

    # Admin cannot ban another admin
    assert (
        client.post(
            f"/api/v1/admin/users/{admin2['id']}/ban",
            headers=_auth_header(a1_tok),
            json={"reason": "Safety rule test"},
        ).status_code
        == 403
    )


def test_rbac_banned_user_rejected_on_next_request(client: TestClient):
    a1_tok = _login(client, "admin1@gearloop-demo.com", "AdminPass1").json()["access_token"]
    u3_login = _login(client, "user3@gearloop-demo.com", "UserPass1").json()
    u3_tok = u3_login["access_token"]
    u3_id = u3_login["user"]["id"]

    assert client.get("/api/v1/auth/me", headers=_auth_header(u3_tok)).status_code == 200

    ban_res = client.post(
        f"/api/v1/admin/users/{u3_id}/ban",
        headers=_auth_header(a1_tok),
        json={"reason": "Test ban enforcement"},
    )
    assert ban_res.status_code == 200

    # Existing valid access JWT is rejected immediately on the next request
    assert client.get("/api/v1/auth/me", headers=_auth_header(u3_tok)).status_code == 403
    assert _login(client, "user3@gearloop-demo.com", "UserPass1").status_code == 403

    # Clean up ban state inside test DB
    assert (
        client.post(f"/api/v1/admin/users/{u3_id}/unban", headers=_auth_header(a1_tok)).status_code
        == 200
    )
