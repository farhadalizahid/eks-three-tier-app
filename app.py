import os
from flask import Flask, jsonify, send_from_directory
import psycopg2

app = Flask(__name__, static_folder=".")

def get_db_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME", "appdb"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", ""),
        connect_timeout=5,
    )

@app.route("/")
def index():
    return send_from_directory(".", "index.html")

@app.route("/health")
def health():
    return jsonify({"status": "ok"}), 200

@app.route("/db-check")
def db_check():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT 1;")
        cur.fetchone()
        cur.close()
        conn.close()
        return jsonify({"db": "connected"}), 200
    except Exception as exc:
        return jsonify({"db": "error", "detail": str(exc)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
