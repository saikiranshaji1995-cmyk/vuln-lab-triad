#!/usr/bin/env python3
"""Initialize SQLite database for Vuln Lab Triad."""

from __future__ import annotations

import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "database"
DB_PATH = DB_DIR / "vuln_lab.db"


def init_db() -> None:
    DB_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.executescript(
        """
        DROP TABLE IF EXISTS users;
        DROP TABLE IF EXISTS orders;
        DROP TABLE IF EXISTS comments;

        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        );

        CREATE TABLE orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            item TEXT NOT NULL,
            amount REAL NOT NULL,
            notes TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );

        CREATE TABLE comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            author TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        """
    )

    users = [
        ("alice", "alice123", "user"),
        ("bob", "bob123", "user"),
        ("admin", "admin123", "admin"),
    ]
    cur.executemany("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", users)

    orders = [
        (1, "Wireless Mouse", 29.99, "Deliver to Building A"),
        (1, "USB-C Hub", 49.90, "Include VAT invoice"),
        (2, "Mechanical Keyboard", 120.00, "Urgent shipment"),
        (2, "4K Monitor", 399.00, "Fragile"),
        (3, "Server License", 1999.00, "Internal finance approved"),
    ]
    cur.executemany(
        "INSERT INTO orders (user_id, item, amount, notes) VALUES (?, ?, ?, ?)", orders
    )

    comments = [
        ("alice", "Great lab setup."),
        ("bob", "Need to review auth logs."),
        ("admin", "Reminder: sanitize output and enforce ACLs."),
    ]
    cur.executemany("INSERT INTO comments (author, content) VALUES (?, ?)", comments)

    conn.commit()
    conn.close()
    print(f"Database initialized at: {DB_PATH}")


if __name__ == "__main__":
    init_db()

