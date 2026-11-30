
import os
import re

import psycopg
from psycopg.rows import dict_row
from flask import Flask, jsonify, request


app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16384


def get_db_connection():
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        port=os.environ.get("DB_PORT", "5432"),
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        connect_timeout=5,
        row_factory=dict_row
    )


@app.get("/api/health")
def health():
    try:
        with get_db_connection() as conn:
            conn.execute("SELECT 1 FROM submissions LIMIT 1")

        return jsonify({
            "status": "healthy",
            "database": "connected"
        }), 200

    except (psycopg.Error, KeyError) as error:
        app.logger.error(
            "Health check failed: %s",
            type(error).__name__
        )

        return jsonify({
            "status": "unhealthy",
            "database": "unavailable"
        }), 503


@app.get("/api/version")
def version():
    return jsonify({
        "application": "FormFlow",
        "version": os.environ.get("APP_VERSION", "development"),
        "commit": os.environ.get("GIT_COMMIT", "unknown")
    })


@app.post("/api/submissions")
def create_submission():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON data."}), 400

    fields = ("name", "email", "message")

    if not all(isinstance(data.get(field), str) for field in fields):
        return jsonify({"error": "All fields are required."}), 400

    name = data["name"].strip()
    email = data["email"].strip()
    message = data["message"].strip()

    if not name or not email or not message:
        return jsonify({"error": "All fields are required."}), 400

    if len(name) > 100 or len(email) > 254 or len(message) > 2000:
        return jsonify({"error": "Input exceeds permitted length."}), 400

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return jsonify({"error": "Invalid email address."}), 400

    try:
        with get_db_connection() as conn:
            submission = conn.execute(
                """
                INSERT INTO submissions (name, email, message)
                VALUES (%s, %s, %s)
                RETURNING id
                """,
                (name, email, message)
            ).fetchone()

        return jsonify({
            "message": "Submission created successfully.",
            "id": submission["id"]
        }), 201

    except (psycopg.Error, KeyError) as error:
        app.logger.error(
            "Submission failed: %s",
            type(error).__name__
        )

        return jsonify({"error": "Unable to save submission."}), 500


@app.get("/api/submissions")
def get_submissions():
    try:
        with get_db_connection() as conn:
            submissions = conn.execute(
                """
                SELECT id, name, message, created_at
                FROM submissions
                ORDER BY created_at DESC, id DESC
                LIMIT 50
                """
            ).fetchall()

        for submission in submissions:
            submission["created_at"] = (
                submission["created_at"].isoformat()
            )

        return jsonify(submissions), 200

    except (psycopg.Error, KeyError) as error:
        app.logger.error(
            "Retrieval failed: %s",
            type(error).__name__
        )

        return jsonify({"error": "Unable to retrieve submissions."}), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000)
