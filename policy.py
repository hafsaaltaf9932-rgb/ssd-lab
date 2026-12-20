
"""Central access-control rules (deny by default)."""

def can_view_result(user_id, role, owner_id):
    if user_id is None:
        return False
    if role == "admin":
        return True
    if role == "teacher":
        return True
    return role == "student" and user_id == owner_id

def can_open_admin(role):
    return role == "admin"
