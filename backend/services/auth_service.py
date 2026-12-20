
import sqlite3
from pathlib import Path

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATABASE_PATH = BASE_DIR / "database" / "database.db"


def get_connection():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_auth_database():
    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS datasets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                dataset_id TEXT NOT NULL UNIQUE,
                original_filename TEXT NOT NULL,
                total_rows INTEGER NOT NULL,
                total_columns INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)


def create_user(name, email, password):
    name = name.strip()
    email = email.strip().lower()

    if not name or not email or not password:
        return False, "All fields are required."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    password_hash = generate_password_hash(password)

    try:
        with get_connection() as connection:
            connection.execute("""
                INSERT INTO users (name, email, password)
                VALUES (?, ?, ?)
            """, (name, email, password_hash))

        return True, "Account created successfully."

    except sqlite3.IntegrityError:
        return False, "An account with this email already exists."


def verify_user(email, password):
    email = email.strip().lower()

    with get_connection() as connection:
        user = connection.execute("""
            SELECT id, name, email, password
            FROM users
            WHERE email = ?
        """, (email,)).fetchone()

    if user and check_password_hash(user["password"], password):
        return {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"]
        }

    return None


def save_dataset_record(
    user_id,
    dataset_id,
    original_filename,
    total_rows,
    total_columns
):
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO datasets (
                user_id,
                dataset_id,
                original_filename,
                total_rows,
                total_columns
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            user_id,
            dataset_id,
            original_filename,
            total_rows,
            total_columns
        ))


def get_user_datasets(user_id):
    with get_connection() as connection:
        records = connection.execute("""
            SELECT
                id,
                dataset_id,
                original_filename,
                total_rows,
                total_columns,
                created_at
            FROM datasets
            WHERE user_id = ?
            ORDER BY created_at DESC, id DESC
        """, (user_id,)).fetchall()

    return [dict(record) for record in records]


def get_user_dataset(user_id, dataset_id):
    with get_connection() as connection:
        record = connection.execute("""
            SELECT *
            FROM datasets
            WHERE user_id = ? AND dataset_id = ?
        """, (user_id, dataset_id)).fetchone()

    return dict(record) if record else None
