
import os
import sqlite3
import secrets
import hmac
from functools import wraps
from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, abort
)
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-demo-secret")
os.makedirs("instance", exist_ok=True)
DATABASE = os.path.join("instance", "workbench.db")


# ---------------- DATABASE ----------------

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

    accounts = [
        ("Demo Student", "student@workbench.demo", "student"),
        ("Demo Professional", "professional@workbench.demo", "professional"),
        ("Demo Admin", "admin@workbench.demo", "admin")
    ]

    for name, email, role in accounts:
        exists = db.execute(
            "SELECT id FROM users WHERE email=?", (email,)
        ).fetchone()

        if not exists:
            db.execute(
                "INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)",
                (name, email, generate_password_hash("workbench123"), role)
            )

    professional = db.execute(
        "SELECT id FROM users WHERE email=?",
        ("professional@workbench.demo",)
    ).fetchone()["id"]

    count = db.execute("SELECT COUNT(*) FROM challenges").fetchone()[0]

    if count == 0:
        samples = [
            (
                "Build a Responsive Landing Page",
                "Web Development",
                "Beginner",
                "Create a responsive landing page for a fictional environmental organisation. It should work on both desktop and mobile screens.",
                "HTML\nCSS\nResponsive design",
                "MDN HTML Guide — https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Structuring_content\nMDN CSS Guide — https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Styling_basics\nResponsive design — https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/CSS_layout/Responsive_Design",
                "Submit a public project link and a short explanation of your design.",
                "HTML structure\nResponsive layout\nCSS organisation",
                "2–3 hours"
            ),
            (
                "Analyse a Sample Dataset",
                "Data Analysis",
                "Beginner",
                "Use a sample dataset to identify patterns and present three useful observations with charts. Use fictional data only.",
                "Python basics\nPandas\nData visualisation",
                "Python tutorial — https://docs.python.org/3/tutorial/\nPandas getting started — https://pandas.pydata.org/docs/getting_started/index.html\nMatplotlib tutorials — https://matplotlib.org/stable/tutorials/index.html",
                "Submit your notebook or project link and a short report containing three observations.",
                "Data handling\nCorrect analysis\nClear visualisation",
                "3–4 hours"
            ),
            (
                "Inspect a Deliberately Vulnerable Demo Website",
                "Cybersecurity",
                "Beginner",
                "Use an intentionally vulnerable training website or a local demo supplied by your instructor. Identify example security weaknesses and explain how to fix them. Never test a real website without explicit permission.",
                "HTTP basics\nWeb security basics\nBrowser developer tools",
                "HTTP overview — https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview\nOWASP Top 10 — https://owasp.org/www-project-top-ten/\nBrowser developer tools — https://developer.chrome.com/docs/devtools/",
                "Submit a short report describing the weaknesses in the authorised training environment and recommended fixes. Do not include real user data.",
                "Understanding of the issue\nQuality of explanation\nPractical remediation suggestions",
                "2–3 hours"
            )
        ]

        db.executemany("""
            INSERT INTO challenges
            (title,category,difficulty,description,skills,resources,
             deliverable,rubric,estimated_time,created_by)
            VALUES(?,?,?,?,?,?,?,?,?,?)
        """, [item + (professional,) for item in samples])

    db.commit()
    db.close()


# ---------------- SECURITY / LOGIN ----------------

def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in first.")
            return redirect(url_for("login"))
        return function(*args, **kwargs)
    return wrapper


def role_required(*roles):
    def decorator(function):
        @wraps(function)
        @login_required
        def wrapper(*args, **kwargs):
            if session.get("role") not in roles:
                abort(403)
            return function(*args, **kwargs)
        return wrapper
    return decorator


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
        "csrf_token": session["csrf_token"]
    }


# ---------------- HOME ----------------

@app.route("/")
def home():
    db = connect_db()
    challenges = db.execute("""
        SELECT challenges.*, users.name AS professional_name
        FROM challenges
        JOIN users ON users.id=challenges.created_by
        ORDER BY challenges.id DESC
    """).fetchall()
    db.close()
    return render_template("home.html", challenges=challenges)


# ---------------- LOGIN ----------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        db = connect_db()
        user = db.execute(
            "SELECT * FROM users WHERE email=?", (email,)
        ).fetchone()
        db.close()

        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            session["csrf_token"] = secrets.token_hex(24)
            return redirect(url_for("dashboard"))

        flash("Incorrect email or password.")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


# ---------------- DASHBOARD ----------------


# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
@login_required
def dashboard():
    db = connect_db()
    role = session["role"]

    if role == "student":
        submissions = db.execute("""
            SELECT submissions.*, challenges.title
            FROM submissions
            JOIN challenges ON challenges.id=submissions.challenge_id
            WHERE submissions.student_id=?
            ORDER BY submissions.id DESC
        """, (session["user_id"],)).fetchall()

    elif role == "admin":
        submissions = db.execute("""
            SELECT submissions.*, challenges.title,
                   users.name AS student_name
            FROM submissions
            JOIN challenges ON challenges.id=submissions.challenge_id
            JOIN users ON users.id=submissions.student_id
            ORDER BY submissions.id DESC
        """).fetchall()

    else:
        submissions = db.execute("""
            SELECT submissions.*, challenges.title,
                   users.name AS student_name
            FROM submissions
            JOIN challenges ON challenges.id=submissions.challenge_id
            JOIN users ON users.id=submissions.student_id
            WHERE challenges.created_by=?
            ORDER BY submissions.id DESC
        """, (session["user_id"],)).fetchall()

    db.close()
    return render_template("dashboard.html", submissions=submissions)


# ---------------- CHALLENGE DETAILS ----------------

@app.route("/challenge/<int:challenge_id>")
def challenge(challenge_id):
    db = connect_db()
    item = db.execute("""
        SELECT challenges.*, users.name AS professional_name
        FROM challenges
        JOIN users ON users.id=challenges.created_by
        WHERE challenges.id=?
    """, (challenge_id,)).fetchone()

    if not item:
        db.close()
        abort(404)

    previous = None
    if session.get("role") == "student":
        previous = db.execute("""
            SELECT * FROM submissions
            WHERE challenge_id=? AND student_id=?
            ORDER BY id DESC LIMIT 1
        """, (challenge_id, session["user_id"])).fetchone()

    db.close()
    return render_template(
        "challenge.html", item=item, previous=previous
    )


# ---------------- SUBMISSION ----------------

@app.route("/challenge/<int:challenge_id>/submit", methods=["POST"])
@role_required("student")
def submit(challenge_id):
    explanation = request.form.get("explanation", "").strip()
    work_link = request.form.get("work_link", "").strip()

    if not explanation or not work_link:
        flash("Please provide both your explanation and project link.")
        return redirect(url_for("challenge", challenge_id=challenge_id))

    if not work_link.startswith(("https://", "http://")):
        flash("Please provide a valid HTTP or HTTPS project link.")
        return redirect(url_for("challenge", challenge_id=challenge_id))

    db = connect_db()
    exists = db.execute(
        "SELECT id FROM challenges WHERE id=?", (challenge_id,)
    ).fetchone()

    if not exists:
        db.close()
        abort(404)

    db.execute("""
        INSERT INTO submissions
        (challenge_id,student_id,explanation,work_link)
        VALUES(?,?,?,?)
    """, (challenge_id, session["user_id"], explanation, work_link))

    db.commit()
    db.close()

    flash("Your work has been submitted!")
    return redirect(url_for("dashboard"))


# ---------------- CREATE CHALLENGE ----------------

@app.route("/professional/new", methods=["GET", "POST"])
@role_required("professional", "admin")
def new_challenge():
    if request.method == "POST":
        fields = [
            request.form.get(key, "").strip()
            for key in (
                "title", "category", "difficulty", "description",
                "skills", "resources", "deliverable", "rubric",
                "estimated_time"
            )
        ]

        if not all(fields):
            flash("Please complete every field.")
        else:
            db = connect_db()
            db.execute("""
                INSERT INTO challenges
                (title,category,difficulty,description,skills,resources,
                 deliverable,rubric,estimated_time,created_by)
                VALUES(?,?,?,?,?,?,?,?,?,?)
            """, (*fields, session["user_id"]))
            db.commit()
            db.close()

            flash("Your challenge has been published!")
            return redirect(url_for("home"))

    return render_template("challenge.html", create_mode=True)


# ---------------- PROFESSIONAL REVIEW ----------------

@app.route("/review/<int:submission_id>", methods=["GET", "POST"])
@role_required("professional", "admin")
def review(submission_id):
    db = connect_db()

    submission = db.execute("""
        SELECT submissions.*, challenges.title,
               users.name AS student_name,
               challenges.created_by
        FROM submissions
        JOIN challenges ON challenges.id=submissions.challenge_id
        JOIN users ON users.id=submissions.student_id
        WHERE submissions.id=?
    """, (submission_id,)).fetchone()

    if not submission:
        db.close()
        abort(404)

    if (
        session["role"] != "admin"
        and submission["created_by"] != session["user_id"]
    ):
        db.close()
        abort(403)

    if request.method == "POST":
        feedback = request.form.get("feedback", "").strip()
        score_text = request.form.get("score", "").strip()
        status = request.form.get("status", "")

        if status not in ("Approved", "Needs Improvement", "Rejected"):
            flash("Choose a valid review decision.")
        elif not feedback:
            flash("Please write feedback.")
        else:
            try:
                score = int(score_text)
                if score < 0 or score > 100:
                    raise ValueError()
            except ValueError:
                flash("Score must be between 0 and 100.")
                db.close()
                return redirect(url_for("review", submission_id=submission_id))

            db.execute("""
                UPDATE submissions
                SET feedback=?, score=?, status=?, reviewed_by=?
                WHERE id=?
            """, (
                feedback, score, status,
                session["user_id"], submission_id
            ))
            db.commit()
            db.close()

            flash("Review saved.")
            return redirect(url_for("dashboard"))

    db.close()
    return render_template("dashboard.html", review_item=submission)


# ---------------- PORTFOLIO ----------------

@app.route("/portfolio")
@role_required("student")
def portfolio():
    db = connect_db()
    items = db.execute("""
        SELECT submissions.*, challenges.title,
               challenges.category, challenges.skills,
               users.name AS professional_name
        FROM submissions
        JOIN challenges ON challenges.id=submissions.challenge_id
        JOIN users ON users.id=challenges.created_by
        WHERE submissions.student_id=? AND submissions.status='Approved'
        ORDER BY submissions.id DESC
    """, (session["user_id"],)).fetchall()
    db.close()
    return render_template("portfolio.html", items=items)


# ---------------- DOCUMENTATION ----------------

@app.route("/docs")
def docs():
    return render_template("docs.html")


# ---------------- ERROR PAGES ----------------

@app.errorhandler(403)
def forbidden(error):
    return render_template(
        "base.html",
        error_title="Access denied",
        error_message="You do not have permission to access this page."
    ), 403


@app.errorhandler(404)
def not_found(error):
    return render_template(
        "base.html",
        error_title="Page not found",
        error_message="The page you requested does not exist."
    ), 404


init_db()

if __name__ == "__main__":
    app.run(debug=True)