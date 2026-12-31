import os
import re
import hmac
import secrets
import sqlite3
from functools import wraps
from urllib.parse import urlparse

from flask import (
    Flask, abort, flash, redirect, render_template, request,
    session, url_for
)
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
os.makedirs(INSTANCE_DIR, exist_ok=True)
DATABASE = os.path.join(INSTANCE_DIR, "workbench.db")


def connect_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db


def init_db():
    db = connect_db()
    db.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS challenges (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        category TEXT NOT NULL,
        difficulty TEXT NOT NULL,
        description TEXT NOT NULL,
        skills TEXT NOT NULL,
        resources TEXT NOT NULL,
        deliverable TEXT NOT NULL,
        rubric TEXT NOT NULL,
        estimated_time TEXT NOT NULL,
        created_by INTEGER NOT NULL,
        FOREIGN KEY(created_by) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS submissions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        challenge_id INTEGER NOT NULL,
        student_id INTEGER NOT NULL,
        explanation TEXT NOT NULL,
        work_link TEXT NOT NULL,
        status TEXT DEFAULT 'Submitted',
        score INTEGER,
        feedback TEXT DEFAULT '',
        reviewed_by INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(challenge_id) REFERENCES challenges(id),
        FOREIGN KEY(student_id) REFERENCES users(id)
    );
    """)

    demo_accounts = [
        ("Demo Student", "student@workbench.demo", "student"),
        ("Demo Professional", "professional@workbench.demo", "professional"),
        ("Demo Admin", "admin@workbench.demo", "admin"),
    ]
    for name, email, role in demo_accounts:
        if not db.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone():
            db.execute(
                "INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)",
                (name, email, generate_password_hash("workbench123"), role),
            )

    professional = db.execute(
        "SELECT id FROM users WHERE email=?", ("professional@workbench.demo",)
    ).fetchone()["id"]
    if db.execute("SELECT COUNT(*) FROM challenges").fetchone()[0] == 0:
        samples = [
            (
                "Build a Responsive Landing Page", "Software Engineering", "Beginner",
                "Create a responsive landing page for a fictional environmental organisation. It should work on desktop and mobile screens.",
                "HTML\nCSS\nResponsive design",
                "MDN HTML Guide — https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Structuring_content\nMDN CSS Guide — https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Styling_basics\nResponsive design — https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/CSS_layout/Responsive_Design",
                "Submit a public project link and a short explanation of your design.",
                "HTML structure\nResponsive layout\nCSS organisation", "2–3 hours",
            ),
            (
                "Analyse a Sample Dataset", "Data Science", "Beginner",
                "Use a fictional dataset to identify patterns and present three useful observations with charts.",
                "Python basics\nPandas\nData visualisation",
                "Python tutorial — https://docs.python.org/3/tutorial/\nPandas getting started — https://pandas.pydata.org/docs/getting_started/index.html\nMatplotlib tutorials — https://matplotlib.org/stable/tutorials/index.html",
                "Submit your notebook or project link and a short report containing three observations.",
                "Data handling\nCorrect analysis\nClear visualisation", "3–4 hours",
            ),
            (
                "Inspect a Deliberately Vulnerable Demo Website", "Cybersecurity", "Beginner",
                "Use an intentionally vulnerable training website or a local demo supplied by your instructor. Identify example security weaknesses and explain how to fix them. Never test a real website without explicit permission.",
                "HTTP basics\nWeb security basics\nBrowser developer tools",
                "HTTP overview — https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview\nOWASP Top 10 — https://owasp.org/www-project-top-ten/\nBrowser developer tools — https://developer.chrome.com/docs/devtools/",
                "Submit a short report describing issues in the authorised training environment and recommended fixes. Do not include real user data.",
                "Understanding of the issue\nQuality of explanation\nPractical remediation suggestions", "2–3 hours",
            ),
            (
                "Design a Food Delivery App Prototype", "UI/UX Design", "Beginner",
                "Create a simple mobile prototype for a fictional food delivery service. Focus on a clear user flow from restaurant discovery to order confirmation.",
                "Figma\nAuto layout\nPrototyping",
                "Figma Learn — https://help.figma.com/hc/en-us/categories/360002051613-Learn-design\nUI design basics — https://www.nngroup.com/articles/definition-user-experience/",
                "Submit a shareable prototype link and a short note explaining the user flow.",
                "Visual consistency\nUsability\nPrototype flow", "3–4 hours",
            ),
        ]
        db.executemany("""
            INSERT INTO challenges
            (title,category,difficulty,description,skills,resources,deliverable,rubric,estimated_time,created_by)
            VALUES(?,?,?,?,?,?,?,?,?,?)
        """, [row + (professional,) for row in samples])
    db.commit()
    db.close()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please sign in to continue.", "info")
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


def role_required(*roles):
    def decorate(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if session.get("role") not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorate


@app.before_request
def protect_posts():
    if request.method == "POST":
        submitted = request.form.get("csrf_token", "")
        expected = session.get("csrf_token", "")
        if not expected or not hmac.compare_digest(submitted, expected):
            abort(400, "Invalid form token. Refresh the page and try again.")


@app.context_processor
def template_values():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(24)
    return {
        "current_user": session.get("name"),
        "current_role": session.get("role"),
        "csrf_token": session["csrf_token"],
    }


@app.route("/")
def home():
    query = request.args.get("q", "").strip()
    domain = request.args.get("domain", "").strip()
    sql = """SELECT challenges.*, users.name AS professional_name
             FROM challenges JOIN users ON users.id=challenges.created_by WHERE 1=1"""
    params = []
    if query:
        sql += " AND (challenges.title LIKE ? OR challenges.category LIKE ? OR challenges.skills LIKE ? OR challenges.description LIKE ?)"
        term = f"%{query}%"
        params.extend([term, term, term, term])
    if domain:
        sql += " AND challenges.category LIKE ?"
        params.append(f"%{domain}%")
    sql += " ORDER BY challenges.id DESC"
    db = connect_db()
    challenges = db.execute(sql, params).fetchall()
    db.close()
    return render_template("home.html", challenges=challenges, search_query=query, selected_domain=domain)


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        db = connect_db()
        user = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        db.close()
        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            session["csrf_token"] = secrets.token_hex(24)
            next_url = request.args.get("next", "")
            if next_url.startswith("/") and not next_url.startswith("//"):
                return redirect(next_url)
            return redirect(url_for("dashboard"))
        flash("Email or password is incorrect.", "error")
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        if len(name) < 2 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            flash("Enter your name and a valid email address.", "error")
        elif len(password) < 8:
            flash("Use a password with at least 8 characters.", "error")
        elif password != confirm:
            flash("The passwords do not match.", "error")
        else:
            db = connect_db()
            try:
                db.execute(
                    "INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)",
                    (name, email, generate_password_hash(password), "student"),
                )
                db.commit()
                user = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
            except sqlite3.IntegrityError:
                user = None
                flash("An account with that email already exists.", "error")
            db.close()
            if user:
                session.clear()
                session["user_id"] = user["id"]
                session["name"] = user["name"]
                session["role"] = "student"
                session["csrf_token"] = secrets.token_hex(24)
                flash("Your student account is ready.", "success")
                return redirect(url_for("dashboard"))
    return render_template("register.html")


@app.post("/logout")
@login_required
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/dashboard")
@login_required
def dashboard():
    db = connect_db()
    role = session["role"]
    user_id = session["user_id"]
    if role == "student":
        submissions = db.execute("""
            SELECT s.*, c.title, c.category, c.skills
            FROM submissions s JOIN challenges c ON c.id=s.challenge_id
            WHERE s.student_id=? ORDER BY s.id DESC
        """, (user_id,)).fetchall()
        ongoing = sum(1 for s in submissions if s["status"] in ("Submitted", "Needs Improvement"))
        completed = sum(1 for s in submissions if s["status"] == "Approved")
        practiced = set()
        for submission in submissions:
            for skill in submission["skills"].splitlines():
                if skill.strip():
                    practiced.add(skill.strip())
        db.close()
        return render_template("dashboard.html", role="student", submissions=submissions,
                               ongoing=ongoing, completed=completed, skill_count=len(practiced),
                               skills=sorted(practiced))

    if role == "professional":
        challenges = db.execute("SELECT * FROM challenges WHERE created_by=? ORDER BY id DESC", (user_id,)).fetchall()
        submissions = db.execute("""
            SELECT s.*, c.title, c.category, u.name AS student_name
            FROM submissions s JOIN challenges c ON c.id=s.challenge_id
            JOIN users u ON u.id=s.student_id
            WHERE c.created_by=? ORDER BY s.id DESC
        """, (user_id,)).fetchall()
        pending = sum(1 for s in submissions if s["status"] == "Submitted")
        db.close()
        return render_template("dashboard.html", role="professional", challenges=challenges,
                               submissions=submissions, pending=pending)

    challenges = db.execute("SELECT COUNT(*) FROM challenges").fetchone()[0]
    users = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    submissions = db.execute("""
        SELECT s.*, c.title, c.category, u.name AS student_name
        FROM submissions s JOIN challenges c ON c.id=s.challenge_id
        JOIN users u ON u.id=s.student_id ORDER BY s.id DESC
    """).fetchall()
    db.close()
    return render_template("dashboard.html", role="admin", total_challenges=challenges,
                           total_users=users, submissions=submissions)


@app.route("/challenge/<int:challenge_id>")
def challenge(challenge_id):
    db = connect_db()
    item = db.execute("""
        SELECT c.*, u.name AS professional_name FROM challenges c
        JOIN users u ON u.id=c.created_by WHERE c.id=?
    """, (challenge_id,)).fetchone()
    if not item:
        db.close()
        abort(404)
    previous = None
    if session.get("role") == "student":
        previous = db.execute("""
            SELECT * FROM submissions WHERE challenge_id=? AND student_id=?
            ORDER BY id DESC LIMIT 1
        """, (challenge_id, session["user_id"])).fetchone()
    db.close()
    return render_template("challenge.html", item=item, previous=previous, create_mode=False)


@app.post("/challenge/<int:challenge_id>/submit")
@role_required("student")
def submit(challenge_id):
    explanation = request.form.get("explanation", "").strip()
    work_link = request.form.get("work_link", "").strip()
    parsed = urlparse(work_link)
    if not explanation or not work_link or parsed.scheme not in ("http", "https") or not parsed.netloc:
        flash("Add an explanation and a valid http or https project link.", "error")
        return redirect(url_for("challenge", challenge_id=challenge_id))
    db = connect_db()
    if not db.execute("SELECT id FROM challenges WHERE id=?", (challenge_id,)).fetchone():
        db.close()
        abort(404)
    db.execute("INSERT INTO submissions(challenge_id,student_id,explanation,work_link) VALUES(?,?,?,?)",
                (challenge_id, session["user_id"], explanation, work_link))
    db.commit()
    db.close()
    flash("Your work has been submitted for review.", "success")
    return redirect(url_for("dashboard"))


@app.route("/professional/new", methods=["GET", "POST"])
@role_required("professional", "admin")
def new_challenge():
    if request.method == "POST":
        keys = ("title", "category", "difficulty", "description", "skills", "resources", "deliverable", "rubric", "estimated_time")
        fields = [request.form.get(key, "").strip() for key in keys]
        if not all(fields):
            flash("Please complete every field.", "error")
        elif fields[2] not in ("Beginner", "Intermediate", "Advanced"):
            flash("Choose a valid difficulty level.", "error")
        else:
            db = connect_db()
            db.execute("""INSERT INTO challenges
                (title,category,difficulty,description,skills,resources,deliverable,rubric,estimated_time,created_by)
                VALUES(?,?,?,?,?,?,?,?,?,?)""", (*fields, session["user_id"]))
            db.commit()
            db.close()
            flash("Challenge published.", "success")
            return redirect(url_for("dashboard"))
    return render_template("challenge.html", create_mode=True)


@app.route("/review/<int:submission_id>", methods=["GET", "POST"])
@role_required("professional", "admin")
def review(submission_id):
    db = connect_db()
    item = db.execute("""
        SELECT s.*, c.title, c.category, c.created_by, u.name AS student_name
        FROM submissions s JOIN challenges c ON c.id=s.challenge_id
        JOIN users u ON u.id=s.student_id WHERE s.id=?
    """, (submission_id,)).fetchone()
    if not item:
        db.close()
        abort(404)
    if session["role"] != "admin" and item["created_by"] != session["user_id"]:
        db.close()
        abort(403)
    if request.method == "POST":
        feedback = request.form.get("feedback", "").strip()
        status = request.form.get("status", "")
        try:
            score = int(request.form.get("score", ""))
            if not 0 <= score <= 100:
                raise ValueError
        except ValueError:
            flash("Score must be between 0 and 100.", "error")
            db.close()
            return redirect(url_for("review", submission_id=submission_id))
        if not feedback or status not in ("Approved", "Needs Improvement", "Rejected"):
            flash("Add feedback and choose a valid decision.", "error")
        else:
            db.execute("UPDATE submissions SET feedback=?,score=?,status=?,reviewed_by=? WHERE id=?",
                       (feedback, score, status, session["user_id"], submission_id))
            db.commit()
            db.close()
            flash("Review saved.", "success")
            return redirect(url_for("dashboard"))
    db.close()
    return render_template("review.html", item=item)


@app.route("/portfolio")
@role_required("student")
def portfolio():
    db = connect_db()
    items = db.execute("""
        SELECT s.*, c.title, c.category, c.skills, u.name AS professional_name
        FROM submissions s JOIN challenges c ON c.id=s.challenge_id
        JOIN users u ON u.id=c.created_by
        WHERE s.student_id=? AND s.status='Approved' ORDER BY s.id DESC
    """, (session["user_id"],)).fetchall()
    db.close()
    return render_template("portfolio.html", items=items)


@app.route("/docs")
def docs():
    return render_template("docs.html")


@app.errorhandler(403)
def forbidden(error):
    return render_template("error.html", error_title="Access denied",
                           error_message="This workspace is not available to your account."), 403


@app.errorhandler(404)
def not_found(error):
    return render_template("error.html", error_title="Page not found",
                           error_message="The page you requested does not exist."), 404


@app.errorhandler(400)
def bad_request(error):
    return render_template("error.html", error_title="Request could not be completed",
                           error_message="Refresh the page and try again."), 400


init_db()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "0") == "1")
