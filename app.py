#!/usr/bin/env python3
"""Vuln Lab Triad: intentionally vulnerable Flask lab for security training."""

from __future__ import annotations

import os
import secrets
import sqlite3
from pathlib import Path
from typing import Any, Dict, List

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "vuln_lab.db"

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("APP_SECRET_KEY") or secrets.token_urlsafe(32)


def db_connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def logged_in() -> bool:
    return bool(session.get("user_id"))


@app.route("/")
def index():
    return render_template("home.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        # INTENTIONAL SQLi VULNERABILITY for training:
        query = (
            "SELECT id, username, role FROM users "
            f"WHERE username = '{username}' AND password = '{password}'"
        )
        conn = db_connect()
        user = conn.execute(query).fetchone()
        conn.close()

        if user:
            session["user_id"] = int(user["id"])
            session["username"] = str(user["username"])
            session["role"] = str(user["role"])
            return redirect(url_for("dashboard"))
        error = "Invalid credentials"

    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/dashboard")
def dashboard():
    if not logged_in():
        return redirect(url_for("login"))

    conn = db_connect()
    orders = conn.execute(
        "SELECT id, item, amount, notes FROM orders WHERE user_id = ? ORDER BY id",
        (session["user_id"],),
    ).fetchall()
    conn.close()

    return render_template("dashboard.html", username=session["username"], orders=orders)


@app.route("/search-users")
def search_users():
    if not logged_in():
        return redirect(url_for("login"))

    q = request.args.get("q", "")
    results: List[sqlite3.Row] = []
    raw_query = ""
    if q:
        # INTENTIONAL SQLi VULNERABILITY for training:
        raw_query = (
            "SELECT id, username, role FROM users "
            f"WHERE username LIKE '%{q}%' ORDER BY id"
        )
        conn = db_connect()
        results = conn.execute(raw_query).fetchall()
        conn.close()
    return render_template("search_users.html", q=q, results=results, raw_query=raw_query)


@app.route("/comments", methods=["GET", "POST"])
def comments():
    if request.method == "POST":
        author = session.get("username", "guest")
        content = request.form.get("content", "")
        conn = db_connect()
        conn.execute(
            "INSERT INTO comments (author, content) VALUES (?, ?)",
            (author, content),
        )
        conn.commit()
        conn.close()
        return redirect(url_for("comments"))

    conn = db_connect()
    entries = conn.execute(
        "SELECT id, author, content, created_at FROM comments ORDER BY id DESC"
    ).fetchall()
    conn.close()

    return render_template("comments.html", entries=entries)


@app.route("/api/orders/<int:order_id>")
def api_order(order_id: int):
    if not logged_in():
        return jsonify({"error": "Unauthorized"}), 401

    # INTENTIONAL IDOR VULNERABILITY for training:
    # API trusts user-controlled `user_id` query parameter instead of enforcing
    # ownership from session.
    requested_user_id = request.args.get("user_id", str(session["user_id"]))

    conn = db_connect()
    order = conn.execute(
        """
        SELECT o.id, o.user_id, o.item, o.amount, o.notes, u.username AS owner_username
        FROM orders o
        JOIN users u ON u.id = o.user_id
        WHERE o.id = ? AND o.user_id = ?
        """,
        (order_id, requested_user_id),
    ).fetchone()
    conn.close()

    if not order:
        return jsonify({"error": "Order not found"}), 404

    response: Dict[str, Any] = {
        "id": order["id"],
        "user_id": order["user_id"],
        "owner_username": order["owner_username"],
        "item": order["item"],
        "amount": order["amount"],
        "notes": order["notes"],
    }
    return jsonify(response)


@app.errorhandler(500)
def handle_500(_error):
    return render_template("error.html"), 500


if __name__ == "__main__":
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", "5000")), debug=False)

