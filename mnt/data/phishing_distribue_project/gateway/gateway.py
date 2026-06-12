import os
import sqlite3
from datetime import datetime
from flask import Flask, request, jsonify
import requests
import Pyro5.api

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "phishing.db")

AUTH_URL = "http://localhost:5001/verify"
AUDIT_URL = "http://localhost:5002/log"
ANALYSIS_URI = "PYRO:analysis.service@localhost:9090"

MAX_CONTENT_SIZE = 5000
MAX_SUBJECT_SIZE = 200
MAX_SENDER_SIZE = 150

app = Flask(__name__)


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT,
            subject TEXT,
            content TEXT,
            risk TEXT,
            score INTEGER,
            submitted_by TEXT,
            submitted_at TEXT
        )
    """)

    conn.commit()
    conn.close()


init_db()


def audit_log(event, username, role, status, details, token=""):
    try:
        requests.post(
            AUDIT_URL,
            json={
                "event": event,
                "username": username,
                "role": role,
                "status": status,
                "details": details,
                "token": token
            },
            timeout=2
        )
    except Exception:
        pass


@app.route("/scan", methods=["POST"])
def scan():

    auth_header = request.headers.get("Authorization", "").strip()

    if not auth_header.startswith("Bearer "):
        return jsonify({"error": "Missing token"}), 401

    token = auth_header.split(" ", 1)[1].strip()

    try:
        auth_response = requests.post(
            AUTH_URL,
            json={"token": token},
            timeout=3
        )

        if auth_response.status_code != 200:
            return jsonify({"error": "Unauthorized"}), 403

        auth_data = auth_response.json()

    except Exception:
        return jsonify({"error": "Auth service unavailable"}), 503

    username = auth_data.get("username", "unknown")
    role = auth_data.get("role", "unknown")

    data = request.get_json(silent=True) or {}

    sender = str(data.get("sender", ""))[:MAX_SENDER_SIZE]
    subject = str(data.get("subject", ""))[:MAX_SUBJECT_SIZE]
    content = str(data.get("content", ""))[:MAX_CONTENT_SIZE]

    if not sender or not content:
        return jsonify({"error": "Missing sender or content"}), 400

    try:
        analyzer = Pyro5.api.Proxy(ANALYSIS_URI)

        result = analyzer.analyze_email(
            sender,
            subject,
            content,
            data.get("has_attachment", False)
        )

    except Exception:
        return jsonify({"error": "Analysis service unavailable"}), 503

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO reports (
            sender,
            subject,
            content,
            risk,
            score,
            submitted_by,
            submitted_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        sender,
        subject,
        content,
        result.get("risk"),
        result.get("score"),
        username,
        datetime.utcnow().isoformat()
    ))

    conn.commit()

    report_id = cursor.lastrowid

    conn.close()

    audit_log(
        event="scan_email",
        username=username,
        role=role,
        status="success",
        details=f"Email analyzed with risk={result.get('risk')}",
        token=token
    )

    return jsonify({
        "report_id": report_id,
        "analysis": result
    })

@app.route("/reports", methods=["GET"])
def reports():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, sender, subject, content, risk, score
        FROM reports
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    return jsonify(rows)

@app.route("/")
def home():
    return jsonify({
        "message": "Gateway service running"
    })


if __name__ == "__main__":
    app.run(port=5000)