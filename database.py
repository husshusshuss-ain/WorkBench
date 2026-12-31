import sqlite3
from pathlib import Path


def get_db(database_path):
    Path(database_path).parent.mkdir(
        parents=True, exist_ok=True
    )

    db = sqlite3.connect(database_path)
    db.row_factory = sqlite3.Row

    return db


def init_db(database_path):
    db = get_db(database_path)

    db.executescript("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            organisation TEXT NOT NULL,
            description TEXT NOT NULL,
            skills TEXT
        );

        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id INTEGER NOT NULL,
            student_name TEXT NOT NULL,
            status TEXT DEFAULT 'Applied',
            submission_description TEXT,
            work_link TEXT,
            FOREIGN KEY(task_id) REFERENCES tasks(id)
        );
    """)

    count = db.execute(
        "SELECT COUNT(*) FROM tasks"
    ).fetchone()[0]

    if count == 0:
        db.executemany("""
            INSERT INTO tasks
            (title, organisation, description, skills)
            VALUES (?, ?, ?, ?)
        """, [
            (
                "Create a Social Media Calendar",
                "Demo Organisation",
                "Prepare a one-week social media content calendar.",
                "Writing, Planning"
            ),
            (
                "Design a Landing Page",
                "Demo Organisation",
                "Create a simple landing page using HTML and CSS.",
                "HTML, CSS"
            ),
            (
                "Research Customer Feedback",
                "Demo Organisation",
                "Organise sample feedback into useful insights.",
                "Research, Communication"
            )
        ])

    db.commit()
    db.close()