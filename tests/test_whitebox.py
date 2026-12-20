
# White Box Testing: Branch coverage of policy.py

import pytest
from policy import can_view_result, can_open_admin


@pytest.mark.parametrize("uid,role,owner,expected", [
    (None, "admin", 1, False),
    (3, "admin", 1, True),
    (1, "student", 1, True),
    (1, "student", 2, False),
    (1, "guest", 1, False),
    (4, "teacher", 1, True),
    (4, "teacher", 2, True),
    (None, "teacher", 1, False),
])
def test_every_path(uid, role, owner, expected):
    assert can_view_result(uid, role, owner) is expected


@pytest.mark.parametrize("role,expected", [
    ("admin", True),
    ("student", False),
    ("teacher", False),
    ("guest", False),
    (None, False),
])
def test_admin_access(role, expected):
    assert can_open_admin(role) is expected
