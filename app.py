import os
import psycopg2
from flask import Flask, render_template, jsonify

app = Flask(__name__)

DB_HOST = os.environ.get("DB_HOST")
DB_NAME = os.environ.get("DB_NAME", "studenthub")
DB_USER = os.environ.get("DB_USER", "dbadmin")
DB_PASSWORD = os.environ.get("DB_PASSWORD")
DB_PORT = os.environ.get("DB_PORT", "5432")


def check_db_connection():
    """Try connecting to Postgres/RDS. Returns True/False."""
    if not DB_HOST or not DB_PASSWORD:
        return False
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            port=DB_PORT,
            connect_timeout=5,
        )
        conn.close()
        return True
    except Exception as e:
        print(f"DB connection failed: {e}")
        return False


@app.route("/")
def index():
    db_status = "Connected" if check_db_connection() else "Connection failed"
    return render_template("index.html", db_status=db_status)


@app.route("/health")
def health():
    # Used by the ALB target group health check.
    # Keep this lightweight so it doesn't flap if the DB has a brief hiccup.
    return jsonify(status="ok"), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
