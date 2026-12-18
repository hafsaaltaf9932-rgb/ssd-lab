# White box: one case for every branch inside policy.py
import pytest
from policy import can_view_result

@pytest.mark.parametrize("uid,role,owner,expected", [
    (None, "admin", 1, False),   # branch 1: not logged in
    (3, "admin", 1, True),       # branch 2: admin
    (1, "student", 1, True),     # branch 3: owner
    (1, "student", 2, False),    # branch 3: not owner
    (1, "guest", 1, False),      # unknown role: deny by default
])
def test_every_path(uid, role, owner, expected):
    assert can_view_result(uid, role, owner) is expected
