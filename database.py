import hashlib
import sqlite3
from pathlib import Path

DB_PATH = Path("app.db")


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_db():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT DEFAULT ''
        )
        """
    )

    connection.commit()
    connection.close()


def register_user(name, username, password):
    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO users (name, username, password)
            VALUES (?, ?, ?)
            """,
            (name.strip(), username.strip(), hash_password(password)),
        )
        connection.commit()
        return True, "Registration successful."
    except sqlite3.IntegrityError:
        return False, "Username already exists."
    finally:
        connection.close()


def authenticate_user(username, password):
    connection = get_connection()

    row = connection.execute(
        """
        SELECT id, name, username, email
        FROM users
        WHERE username = ? AND password = ?
        """,
        (username.strip(), hash_password(password)),
    ).fetchone()

    connection.close()

    return dict(row) if row else None


def get_user(user_id):
    connection = get_connection()

    row = connection.execute(
        """
        SELECT id, name, username, email
        FROM users
        WHERE id = ?
        """,
        (user_id,),
    ).fetchone()

    connection.close()

    return dict(row)


def update_profile(user_id, name, email):
    connection = get_connection()

    connection.execute(
        """
        UPDATE users
        SET name = ?, email = ?
        WHERE id = ?
        """,
        (name.strip(), email.strip(), user_id),
    )

    connection.commit()
    connection.close()
