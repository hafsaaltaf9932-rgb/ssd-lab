
# Black box testing using HTTP requests and responses

import re
import pytest
from app_secure import app


def get_csrf_token(client):
    response = client.get("/")
    match = re.search(
        r'name="csrf_token" value="([^"]+)"',
        response.get_data(as_text=True)
    )
    assert match is not None
    return match.group(1)


def login(user, pw):
    c = app.test_client()
    token = get_csrf_token(c)

    response = c.post("/", data={
        "username": user,
        "password": pw,
        "csrf_token": token
    })

    assert response.status_code == 302
    return c


@pytest.mark.parametrize("url,code", [
    ("/result/1", 200),
    ("/result/2", 403),
    ("/admin", 403),
    ("/result/99", 404)
])
def test_student_access(url, code):
    assert login("ali", "ali123").get(url).status_code == code


def test_sql_injection_rejected():
    c = app.test_client()
    token = get_csrf_token(c)

    r = c.post("/", data={
        "username": "admin'--",
        "password": "x",
        "csrf_token": token
    })

    assert r.status_code == 401


def test_xss_is_escaped():
    r = app.test_client().get(
        "/search?q=<script>alert(1)</script>"
    )
    assert b"<script>" not in r.data
    assert b"&lt;script&gt;" in r.data


def test_unauthenticated_visitor():
    r = app.test_client().get("/result/1")
    assert r.status_code == 302
    assert r.headers["Location"] == "/"


def test_admin_access():
    r = login("admin", "admin123").get("/admin")
    assert r.status_code == 200
    assert b"Admin panel" in r.data


def test_csrf_missing_token():
    r = app.test_client().post("/", data={
        "username": "ali",
        "password": "ali123"
    })
    assert r.status_code == 400
    assert b"The CSRF token is missing" in r.data
