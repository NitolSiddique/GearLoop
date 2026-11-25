"""The one authorization module. Everything about "who may do what" lives here:

* permissions.py : Role, Perm constants, ROLE_PERMISSIONS, require_permission, route-policy check
* ownership.py   : a user can only see and change their own records
* groups.py      : group membership flags (create / update / assign) and owner-only actions
"""
from app.rbac.groups import (  # noqa: F401
    GroupAccess,
    find_access,
    get_group_access,
    group_member_ids,
    require_flag,
    require_owner,
)
from app.rbac.ownership import can_change, get_visible_rental, require_change  # noqa: F401
from app.rbac.permissions import (  # noqa: F401
    ADMIN_PERMISSIONS,
    PUBLIC_ROUTES,
    ROLE_PERMISSIONS,
    USER_PERMISSIONS,
    Perm,
    Role,
    assert_route_policies,
    permissions_for,
    require_permission,
)
