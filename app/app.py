from flask import Flask, jsonify, request
import mysql.connector
import os
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

def get_db():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "mysql"),
        user=os.environ.get("DB_USER", "appuser"),
        password=os.environ.get("DB_PASSWORD", ""),
        database=os.environ.get("DB_NAME", "appdb")
    )

@app.route("/health")
def health():
    return jsonify({"status": "healthy"}), 200

@app.route("/ready")
def ready():
    try:
        conn = get_db()
        conn.close()
        return jsonify({"status": "ready"}), 200
    except Exception as e:
        return jsonify({"status": "not ready", "error": str(e)}), 503

@app.route("/items", methods=["GET"])
def get_items():
    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM items")
        items = cursor.fetchall()
        conn.close()
        return jsonify(items), 200
    except Exception as e:
        logging.error(f"Error fetching items: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/items", methods=["POST"])
def create_item():
    data = request.get_json()
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO items (name, description) VALUES (%s, %s)",
            (data["name"], data.get("description", ""))
        )
        conn.commit()
        item_id = cursor.lastrowid
        conn.close()
        return jsonify({"id": item_id, "message": "Created"}), 201
    except Exception as e:
        logging.error(f"Error creating item: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
