import re


def extract_permissions(state):

    print("✅ Permission Discovery Node")

    permissions = set()
    roles = set()

    rbac_files = state.get(
        "rbac_files",
        []
    )

    can_pattern = (
        r"permissionService\.can\(['\"]([^'\"]+)['\"]\)"
    )

    role_pattern = (
        r"UserRole\.([A-Za-z0-9_]+)"
    )

    permission_key_pattern = (
        r"([A-Za-z0-9_]+)\s*:\s*(true|false)"
    )

    for file in rbac_files:

        content = file.get(
            "content",
            ""
        )

        permissions.update(
            re.findall(
                can_pattern,
                content
            )
        )

        roles.update(
            re.findall(
                role_pattern,
                content
            )
        )

        for match in re.findall(
            permission_key_pattern,
            content
        ):
            permissions.add(
                match[0]
            )

    permissions_to_ignore = {
        "Admin",
        "ReadOnly",
        "FullUpdate",
        "PartialUpdate",
        "standalone",
        "success",
        "providedIn"
    }

    permissions = {
        p
        for p in permissions
        if p not in permissions_to_ignore
    }

    discovered_permissions = sorted(
        list(permissions)
    )

    discovered_roles = sorted(
        list(roles)
    )

    print(
        f"Found {len(discovered_permissions)} permissions"
    )

    print(
        "Permissions Found:",
        discovered_permissions
    )

    print(
        "Roles Found:",
        discovered_roles
    )

    return {
        "discovered_permissions": discovered_permissions,
        "discovered_roles": discovered_roles,
    }