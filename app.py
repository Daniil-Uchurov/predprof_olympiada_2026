from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# --- база данных ---

def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        score INTEGER
    )
    """)

    conn.commit()
    conn.close()

init_db()

# --- страницы ---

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

    if request.method == "POST":
        name = request.form["name"]
        score = request.form["score"]
        conn.execute(
            "INSERT INTO data (name, score) VALUES (?, ?)",
            (name, score)
        )
        conn.commit()

    rows = conn.execute("SELECT * FROM data").fetchall()
    conn.close()

    return render_template("table.html", rows=rows)


if __name__ == "__main__":
   app.run(debug=True)
