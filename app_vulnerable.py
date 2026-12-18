# DELIBERATELY VULNERABLE - run only on your own machine (127.0.0.1)
import hashlib, sqlite3
from flask import Flask, request, session, redirect
from db import init_db

app = Flask(__name__)
app.secret_key = "secret123"
DB = "vuln.db"
init_db(DB, lambda p: hashlib.md5(p.encode()).hexdigest())

def query(sql):
    with sqlite3.connect(DB) as con:
        return con.execute(sql).fetchall()

PAGE = "<body style='font-family:sans-serif;margin:30px'><h2>SSD Student Portal</h2>"

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form["username"]
        pw = hashlib.md5(request.form["password"].encode()).hexdigest()
        rows = query(f"SELECT id, username, role FROM users WHERE username='{user}' AND password='{pw}'")
        if rows:
            session["uid"], session["name"], session["role"] = rows[0]
            return redirect(f"/result/{session['uid']}")
        return PAGE + "Invalid login"
    return PAGE + "<form method=post>User <input name=username> Password <input name=password type=password> <button>Login</button></form>"

@app.route("/result/<int:rid>")
def result(rid):
    if "uid" not in session:
        return redirect("/")
    row = query(f"SELECT u.username, r.subject, r.marks FROM results r JOIN users u ON u.id=r.owner_id WHERE r.id={rid}")
    if not row:
        return "Not found", 404
    name, subject, marks = row[0]
    return PAGE + f"<p>Logged in as <b>{session['name']}</b></p><p>Result of <b>{name}</b>: {subject} = {marks}</p>"

@app.route("/admin")
def admin():
    if "uid" not in session:
        return redirect("/")
    users = query("SELECT username, role, password FROM users")
    return PAGE + f"<p>Logged in as <b>{session['name']}</b></p><h3>Admin panel</h3>" + "<br>".join(" | ".join(u) for u in users)

@app.route("/search")
def search():
    q = request.args.get("q", "")
    return PAGE + f"<p>You searched for: {q}</p>"

if __name__ == "__main__":
    app.run(port=5000, debug=True)
