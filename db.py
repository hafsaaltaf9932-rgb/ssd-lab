import sqlite3

def init_db(path, hasher):
    con = sqlite3.connect(path)
    con.executescript("""
    DROP TABLE IF EXISTS users; DROP TABLE IF EXISTS results;
    CREATE TABLE users(id INTEGER PRIMARY KEY, username TEXT, password TEXT, role TEXT);
    CREATE TABLE results(id INTEGER PRIMARY KEY, owner_id INTEGER, subject TEXT, marks INTEGER);
    """)
    for uid, name, pw, role in [(1, "ali", "ali123", "student"),
                                (2, "sara", "sara123", "student"),
                                (3, "admin", "admin123", "admin")]:
        con.execute("INSERT INTO users VALUES(?,?,?,?)", (uid, name, hasher(pw), role))
    con.execute("INSERT INTO results VALUES(1,1,'Secure Software Design',71)")
    con.execute("INSERT INTO results VALUES(2,2,'Secure Software Design',88)")
    con.commit()
    con.close()
