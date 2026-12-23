import os

from cs50 import SQL
from flask import Flask,flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required

# Configure application
app = Flask(__name__)

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configuring to use SQLite database
db = SQL("sqlite:///database.db")


@app.after_request
def after_request(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response

# Register
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")
        # Validation
        if not username or not password:
            return apology("Required fields",400)
        if password != confirmation:
            return apology("Passwords do not match",400)
        existing = db.execute("SELECT id FROM users WHERE username = ?", username)
        if existing:
            return apology("User already exists",400)
        db.execute("INSERT INTO users (username, hash) VALUES (?, ?)",
                   username, generate_password_hash(password))
        return redirect("/login")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    session.clear()
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if not username or not password:
            return render_template("login.html", error="Required fields")
        rows = db.execute("SELECT * FROM users WHERE username = ?", username)
        if len(rows) != 1 or not check_password_hash(rows[0]["hash"], password):
            return render_template("login.html", error="Invalid credentials")
        session["user_id"] = rows[0]["id"]
        return redirect("/")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/weeks/<int:week_num>")
def week(week_num):
    week_rows = db.execute("SELECT * FROM weeks WHERE number = ?", week_num)
    if not week_rows:
        return render_template("apology.html"), 404
    week = week_rows[0]

    user_id = session.get("user_id")

    problems = db.execute("""
        SELECT p.*,
               COALESCE(AVG(v.rating), 0) AS avg_rating,
               COUNT(v.id) AS vote_count
        FROM problems p
        LEFT JOIN votes v ON v.problem_id = p.id
        WHERE p.week_id = ?
        GROUP BY p.id
        ORDER BY p.type DESC, p.id
    """, week["id"])


    if user_id:
        for p in problems:
            row = db.execute(
                "SELECT rating FROM votes WHERE user_id = ? AND problem_id = ?",
                user_id, p["id"]
            )
            p["user_vote"] = row[0]["rating"] if row else None
    else:
        for p in problems:
            p["user_vote"] = None

    chart_data = [{"name": p["name"], "avg": round(p["avg_rating"], 2)} for p in problems]

    comments = db.execute("""
        SELECT c.body, c.created_at, u.username
        FROM comments c JOIN users u ON c.user_id = u.id
        WHERE c.week_id = ?
        ORDER BY c.created_at DESC
    """, week["id"])

    week_avg = db.execute("""
        SELECT COALESCE(AVG(v.rating), 0) AS avg_rating
        FROM votes v JOIN problems p ON v.problem_id = p.id
        WHERE p.week_id = ?
    """, week["id"])[0]["avg_rating"]
    template = "week_10.html" if week["number"] == 10 else "week.html"
    return render_template(
        template,
        week=week,
        problems=problems,
        chart_data=chart_data,
        comments=comments,
        week_avg=week_avg,
    )

@app.route("/problems/<int:problem_id>/vote", methods=["POST"])
@login_required
def vote(problem_id):
    rating = request.form.get("rating")
    if not rating or not rating.isdigit() or int(rating) not in range(1, 6):
        return redirect(request.referrer or "/")
    problem = db.execute("SELECT id, week_id FROM problems WHERE id = ?", problem_id)
    if not problem:
        return render_template("apology.html"), 404
    existing = db.execute(
        "SELECT id FROM votes WHERE user_id = ? AND problem_id = ?",
        session["user_id"], problem_id
    )
    if existing:
        db.execute("UPDATE votes SET rating = ? WHERE id = ?", int(rating), existing[0]["id"])
    else:
        db.execute(
            "INSERT INTO votes (user_id, problem_id, rating) VALUES (?, ?, ?)",
            session["user_id"], problem_id, int(rating)
        )
    week_num = db.execute("SELECT number FROM weeks WHERE id = ?", problem[0]["week_id"])[0]["number"]
    return redirect(f"/weeks/{week_num}")

@app.route("/weeks/<int:week_num>/comment", methods=["POST"])
@login_required
def add_comment(week_num):
    body = request.form.get("body", "").strip()
    if not body or len(body) > 1000:
        return redirect(f"/weeks/{week_num}")

    week_rows = db.execute("SELECT id FROM weeks WHERE number = ?", week_num)
    if not week_rows:
        return render_template("apology.html"), 404

    db.execute(
        "INSERT INTO comments (week_id, user_id, body) VALUES (?, ?, ?)",
        week_rows[0]["id"], session["user_id"], body
    )
    return redirect(f"/weeks/{week_num}")
    
@app.route("/search")
def search():
    q = request.args.get("q", "").strip()
    if not q:
        return redirect("/")

    results = db.execute("""
        SELECT p.id, p.name, p.slug, w.number AS week_number
        FROM problems p
        JOIN weeks w ON p.week_id = w.id
        WHERE p.name LIKE ? OR p.slug LIKE ?
        ORDER BY w.number, p.name
    """, f"%{q}%", f"%{q}%")

    if len(results) == 1:
        return redirect(f"/weeks/{results[0]['week_number']}#{results[0]['slug']}")
    elif len(results) > 1:
        return redirect(f"/weeks/{results[0]['week_number']}#{results[0]['slug']}")
    else:
        flash("No results found")
        return redirect("/")
