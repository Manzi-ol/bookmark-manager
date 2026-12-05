#!/usr/bin/env python3
"""Bookmark manager with tags and search.

Project #33 - Manzi's 100 GitHub Projects Roadmap
"""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path

from flask import Flask, g, jsonify, render_template, request

DB_PATH = Path(os.environ.get("BOOKMARKS_DB", "bookmarks.db"))
app = Flask(__name__)


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exception=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS bookmarks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                url TEXT NOT NULL,
                tags TEXT NOT NULL DEFAULT '',
                favorite INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def clean_tags(raw) -> str:
    if isinstance(raw, list):
        parts = raw
    else:
        parts = str(raw or "").split(",")
    tags = [part.strip().lower().replace(" ", "-") for part in parts]
    return ",".join(dict.fromkeys(tag for tag in tags if tag))


def clean_url(url: str) -> str:
    url = url.strip()
    if not url:
        raise ValueError("URL is required")
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    return url


def serialize(row: sqlite3.Row) -> dict:
    item = dict(row)
    item["favorite"] = bool(item["favorite"])
    item["tags"] = [tag for tag in item["tags"].split(",") if tag]
    return item


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/bookmarks")
def list_bookmarks():
    query = (request.args.get("q") or "").strip()
    tag = (request.args.get("tag") or "").strip().lower()

    sql = "SELECT * FROM bookmarks"
    clauses = []
    params: list[str] = []

    if query:
        clauses.append("(title LIKE ? OR url LIKE ? OR tags LIKE ?)")
        like = f"%{query}%"
        params.extend([like, like, like])
    if tag:
        clauses.append("(',' || tags || ',') LIKE ?")
        params.append(f"%,{tag},%")
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += " ORDER BY favorite DESC, created_at DESC"

    rows = get_db().execute(sql, params).fetchall()
    return jsonify([serialize(row) for row in rows])


@app.post("/api/bookmarks")
def create_bookmark():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    try:
        url = clean_url(data.get("url") or "")
    except ValueError as error:
        return jsonify(error=str(error)), 400

    if not title:
        return jsonify(error="title is required"), 400

    connection = get_db()
    cursor = connection.execute(
        "INSERT INTO bookmarks (title, url, tags) VALUES (?, ?, ?)",
        (title, url, clean_tags(data.get("tags"))),
    )
    connection.commit()
    row = connection.execute("SELECT * FROM bookmarks WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return jsonify(serialize(row)), 201


@app.patch("/api/bookmarks/<int:bookmark_id>")
def update_bookmark(bookmark_id: int):
    data = request.get_json(silent=True) or {}
    connection = get_db()
    row = connection.execute("SELECT * FROM bookmarks WHERE id = ?", (bookmark_id,)).fetchone()
    if row is None:
        return jsonify(error="Not found"), 404

    if "favorite" in data:
        favorite = 1 if data["favorite"] else 0
        connection.execute("UPDATE bookmarks SET favorite = ? WHERE id = ?", (favorite, bookmark_id))
        connection.commit()

    row = connection.execute("SELECT * FROM bookmarks WHERE id = ?", (bookmark_id,)).fetchone()
    return jsonify(serialize(row))


@app.delete("/api/bookmarks/<int:bookmark_id>")
def delete_bookmark(bookmark_id: int):
    connection = get_db()
    cursor = connection.execute("DELETE FROM bookmarks WHERE id = ?", (bookmark_id,))
    connection.commit()
    if cursor.rowcount == 0:
        return jsonify(error="Not found"), 404
    return "", 204


init_db()

if __name__ == "__main__":
    app.run(debug=True)