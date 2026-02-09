from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

def get_db():
    return sqlite3.connect("database.db")

@app.route("/")
def index():
    return redirect("/login")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        try:
            conn.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, password)
            )
            conn.commit()
            return redirect("/login")
        except:
            return "Пользователь уже существует"
        finally:
            conn.close()

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        ).fetchone()
        conn.close()

        if user:
            return redirect("/table")
        else:
            return "Неверный логин или пароль"

    return render_template("login.html")

@app.route("/table", methods=["GET", "POST"])
def table():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS contest_list (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        applicant_id INTEGER,
        consent INTEGER,
        priority INTEGER,
        physics INTEGER,
        russian INTEGER,
        math INTEGER,
        individual INTEGER,
        total INTEGER
    )
    """)

    if request.method == "POST":
        physics = int(request.form["physics"])
        russian = int(request.form["russian"])
        math = int(request.form["math"])
        individual = int(request.form["individual"])

        total = physics + russian + math + individual

        cursor.execute("""
        INSERT INTO contest_list (
            applicant_id, consent, priority,
            physics, russian, math, individual, total
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            request.form["applicant_id"],
            request.form["consent"],
            request.form["priority"],
            physics,
            russian,
            math,
            individual,
            total
        ))

        conn.commit()

    cursor.execute("SELECT * FROM contest_list")
    rows = cursor.fetchall()
    conn.close()

    return render_template("table.html", rows=rows)

if __name__ == "__main__":
    app.run(debug=True)