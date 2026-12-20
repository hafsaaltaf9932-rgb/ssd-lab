from policy import can_view_result, can_open_admin

def test_owner_can_view():
    assert can_view_result(1, "student", 1)

def test_other_student_denied():
    assert not can_view_result(1, "student", 2)

def test_only_admin_opens_panel():
    assert can_open_admin("admin") and not can_open_admin("student")
def test_unauthenticated_user_denied():
    assert not can_view_result(None, "student", 1)