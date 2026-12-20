
import os, secrets, sqlite3
from flask import Flask, request, session, redirect, abort
from markupsafe import escape
from werkzeug.security import generate_password_hash, check_password_hash
from db import init_db
from policy import can_view_result, can_open_admin
from flask_wtf.csrf import CSRFProtect, generate_csrf

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
csrf = CSRFProtect(app)

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax"
)

DB = "secure.db"
init_db(DB, generate_password_hash)


def query(sql, params=()):
    with sqlite3.connect(DB) as con:
        return con.execute(sql, params).fetchall()


PAGE = "<body style='font-family:sans-serif;margin:30px'><h2>SSD Student Portal (secured)</h2>"


@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        rows = query(
            "SELECT id, username, role, password FROM users WHERE username=?",
            (request.form.get("username", ""),)
        )

        if rows and check_password_hash(
            rows[0][3], request.form.get("password", "")
        ):
            session.clear()
            session["uid"], session["name"], session["role"] = rows[0][:3]
            return redirect(f"/result/{session['uid']}")

        return PAGE + "Invalid login", 401

    return PAGE + f"""
    <form method="post">
        <input type="hidden" name="csrf_token" value="{escape(generate_csrf())}">
        User <input name="username">
        Password <input name="password" type="password">
        <button>Login</button>
    </form>
    """


@app.route("/result/<int:rid>")
def result(rid):
    if "uid" not in session:
        return redirect("/")

    row = query(
        "SELECT u.username, r.subject, r.marks, r.owner_id FROM results r "
        "JOIN users u ON u.id=r.owner_id WHERE r.id=?",
        (rid,)
    )

    if not row:
        abort(404)

    name, subject, marks, owner = row[0]

    if not can_view_result(session["uid"], session["role"], owner):
        abort(403)

    return PAGE + f"<p>Result of <b>{escape(name)}</b>: {escape(subject)} = {int(marks)}</p>"


@app.route("/admin")
def admin():
    if not can_open_admin(session.get("role")):
        abort(403)

    users = query("SELECT username, role FROM users")

    return PAGE + "<h3>Admin panel</h3>" + "<br>".join(
        f"{escape(u)} | {escape(r)}" for u, r in users
    )


@app.route("/search")
def search():
    return PAGE + f"<p>You searched for: {escape(request.args.get('q', ''))}</p>"


@app.after_request
def headers(resp):
    resp.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'unsafe-inline'"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    return resp


if __name__ == "__main__":
    app.run(port=5001, debug=False)
