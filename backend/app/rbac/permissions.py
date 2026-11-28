"""The one reusable RBAC module (FR-RBAC-2).

* Role and permission constants
* ROLE_PERMISSIONS: which role holds which permission (decided on the server)
* require_permission(...): the dependency routes use
* assert_route_policies(app): refuses to start if a route has no declared policy
"""
from enum import StrEnum

from fastapi import Depends, HTTPException, status
from fastapi.routing import APIRoute

from app.deps import CurrentAuth, get_current_auth


class Role(StrEnum):
    USER = "USER"
    ADMIN = "ADMIN"


class Perm:
    # own records (users and admins)
    RENTAL_CREATE = "rental:create"
    RENTAL_READ_OWN = "rental:read:own"
    RENTAL_UPDATE_OWN = "rental:update:own"
    RENTAL_CANCEL_OWN = "rental:cancel:own"
    RENTAL_DELETE_OWN = "rental:delete:own"
    GROUP_CREATE = "group:create"
    # admin only
    RENTAL_READ_ALL = "rental:read:all"
    RENTAL_APPROVE = "rental:approve"
    RENTAL_ISSUE = "rental:issue"
    RENTAL_RETURN = "rental:return"
    RENTAL_CANCEL_ANY = "rental:cancel:any"
    RENTAL_DELETE_ANY = "rental:delete:any"
    GEAR_WRITE = "gear:write"
    CATEGORY_WRITE = "category:write"
    GROUP_READ_ALL = "group:read:all"
    GROUP_DELETE_ANY = "group:delete:any"
    USER_READ = "user:read"
    USER_BAN = "user:ban"
    USER_ROLE = "user:role"
    SESSION_REVOKE_ANY = "session:revoke:any"
    STATS_READ = "stats:read"
    AUDIT_READ = "audit:read"
    SECURITY_READ = "security:read"
    EXPORT_READ = "export:read"


USER_PERMISSIONS = frozenset(
    {
        Perm.RENTAL_CREATE,
        Perm.RENTAL_READ_OWN,
        Perm.RENTAL_UPDATE_OWN,
        Perm.RENTAL_CANCEL_OWN,
        Perm.RENTAL_DELETE_OWN,
        Perm.GROUP_CREATE,
    }
)

ADMIN_PERMISSIONS = USER_PERMISSIONS | frozenset(
    {
        Perm.RENTAL_READ_ALL,
        Perm.RENTAL_APPROVE,
        Perm.RENTAL_ISSUE,
        Perm.RENTAL_RETURN,
        Perm.RENTAL_CANCEL_ANY,
        Perm.RENTAL_DELETE_ANY,
        Perm.GEAR_WRITE,
        Perm.CATEGORY_WRITE,
        Perm.GROUP_READ_ALL,
        Perm.GROUP_DELETE_ANY,
        Perm.USER_READ,
        Perm.USER_BAN,
        Perm.USER_ROLE,
        Perm.SESSION_REVOKE_ANY,
        Perm.STATS_READ,
        Perm.AUDIT_READ,
        Perm.SECURITY_READ,
        Perm.EXPORT_READ,
    }
)

ROLE_PERMISSIONS: dict[str, frozenset[str]] = {
    Role.USER: USER_PERMISSIONS,
    Role.ADMIN: ADMIN_PERMISSIONS,
}


def permissions_for(role: str) -> frozenset[str]:
    return ROLE_PERMISSIONS.get(role, frozenset())


def require_permission(*required: str):
    """Dependency: 401 if not logged in (from get_current_auth), 403 if a permission is missing.

    The role comes from the database user, not from the token claim.
    """

    def checker(auth: CurrentAuth = Depends(get_current_auth)) -> CurrentAuth:
        if not set(required) <= permissions_for(auth.user.role):
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Not enough permissions")
        return auth

    checker.is_policy = True  # lets assert_route_policies recognise it
    return checker


# ---------- route policy check (FR-RBAC-3) ----------
# Routes that are intentionally open to everyone. Anything else must be protected.
PUBLIC_ROUTES: set[tuple[str, str]] = {
    ("GET", "/api"),
    ("GET", "/api/health"),
    ("POST", "/api/v1/auth/register"),
    ("POST", "/api/v1/auth/login"),
    ("POST", "/api/v1/auth/refresh"),
    ("GET", "/api/v1/categories"),
    ("GET", "/api/v1/categories/{category_id}"),
    ("GET", "/api/v1/gear"),
    ("GET", "/api/v1/gear/{gear_id}"),
    ("GET", "/api/v1/gear/{gear_id}/availability"),
}


def _has_policy(dependant) -> bool:
    for dep in dependant.dependencies:
        if dep.call is get_current_auth or getattr(dep.call, "is_policy", False):
            return True
        if _has_policy(dep):
            return True
    return False


def _iter_api_routes(routes, prefix: str = ""):
    """Yield (full_path, route) for every API route, including those of included routers.

    Newer FastAPI versions keep included routers wrapped (lazily), so we step into them.
    """
    for route in routes:
        if isinstance(route, APIRoute):
            yield prefix + route.path, route
        elif hasattr(route, "original_router"):
            context = getattr(route, "include_context", None)
            extra = getattr(context, "prefix", "") if context else ""
            yield from _iter_api_routes(route.original_router.routes, prefix + extra)
        elif hasattr(route, "routes"):
            yield from _iter_api_routes(route.routes, prefix)


def assert_route_policies(app) -> int:
    """Raise at startup if a route is neither public (allow-list) nor protected.

    Returns the number of routes checked.
    """
    unprotected, checked = [], 0
    for path, route in _iter_api_routes(app.routes):
        for method in route.methods:
            checked += 1
            if (method, path) in PUBLIC_ROUTES:
                continue
            if not _has_policy(route.dependant):
                unprotected.append(f"{method} {path}")
    if checked == 0:
        raise RuntimeError("Route policy check found no routes; the check itself is broken")
    if unprotected:
        raise RuntimeError("Routes without an access policy: " + ", ".join(sorted(unprotected)))
    return checked
