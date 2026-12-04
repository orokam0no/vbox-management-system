import os
import sqlite3

from pathlib import Path
from flask import g
from werkzeug.security import generate_password_hash


BASE_DIR = Path(__file__).resolve().parent

DATABASE_PATH = BASE_DIR / "vbox.db"

SCHEMA_PATH = BASE_DIR / "schema.sql"


def get_db():

    if "db" not in g:

        g.db = sqlite3.connect(DATABASE_PATH)

        g.db.row_factory = sqlite3.Row

        g.db.execute("PRAGMA foreign_keys = ON")

    return g.db


def close_db(error=None):

    db = g.pop("db", None)

    if db is not None:
        db.close()


def init_db():

    db = get_db()

    with open(
        SCHEMA_PATH,
        "r",
        encoding="utf-8"
    ) as schema_file:

        db.executescript(schema_file.read())

    seed_admin()

    db.commit()


def seed_admin():

    db = get_db()

    existing_user = db.execute(
        "SELECT id FROM users WHERE email = ?",
        ("demo@vbox.local",)
    ).fetchone()

    if existing_user is None:

        password = os.environ.get(
            "VBOX_DEMO_PASSWORD",
            "VBox2026"
        )

        password_hash = generate_password_hash(
            password
        )

        db.execute(
            """
            INSERT INTO users (
                name,
                email,
                password_hash,
                role
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                "Administrator",
                "demo@vbox.local",
                password_hash,
                "Administrator"
            )
        )

        db.commit()


def find_user_by_email(email):

    db = get_db()

    return db.execute(
        """
        SELECT *
        FROM users
        WHERE email = ?
        """,
        (email,)
    ).fetchone()


def find_user_by_id(user_id):

    db = get_db()

    return db.execute(
        """
        SELECT id, name, email, role
        FROM users
        WHERE id = ?
        """,
        (user_id,)
    ).fetchone()


def init_app(app):

    app.teardown_appcontext(close_db)

    with app.app_context():

        init_db()