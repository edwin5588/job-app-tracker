import os

from dotenv import load_dotenv
from flask import Flask, g, jsonify, request, send_from_directory

import db
from auth import auth_bp
from constants import STATUS_COLORS

load_dotenv()

app = Flask(__name__, static_folder=".", static_url_path="")
app.secret_key = os.environ["FLASK_SECRET_KEY"]
app.register_blueprint(auth_bp)


def get_db():
    if "db" not in g:
        g.db = db.connect()
    return g.db

@app.teardown_appcontext
def close_db(exception=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


@app.get("/")
def index():
    return send_from_directory(".", "index.html")


@app.get("/api/state")
def get_state():
    conn = get_db()
    accounts = [db.account_to_dict(r) for r in conn.execute("SELECT * FROM accounts")]
    apps = [db.app_to_dict(r) for r in conn.execute("SELECT * FROM apps")]
    feed = [db.feed_to_dict(r) for r in conn.execute("SELECT * FROM feed")]
    return jsonify({
        "apps": apps,
        "accounts": accounts,
        "feed": feed,
        "statusColors": STATUS_COLORS,
    })


@app.patch("/api/apps/<int:app_id>")
def update_app(app_id):
    data = request.get_json()
    conn = get_db()
    if "status" in data:
        conn.execute("UPDATE apps SET status = ?, updated = ? WHERE id = ?", (data["status"], "Jul 10", app_id))
    if "notes" in data:
        conn.execute("UPDATE apps SET notes = ? WHERE id = ?", (data["notes"], app_id))
    conn.commit()
    row = conn.execute("SELECT * FROM apps WHERE id = ?", (app_id,)).fetchone()
    if row is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(db.app_to_dict(row))


@app.patch("/api/feed/<feed_id>")
def update_feed(feed_id):
    data = request.get_json()
    conn = get_db()
    if "state" in data:
        conn.execute("UPDATE feed SET state = ? WHERE id = ?", (data["state"], feed_id))
        conn.commit()
    row = conn.execute("SELECT * FROM feed WHERE id = ?", (feed_id,)).fetchone()
    if row is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(db.feed_to_dict(row))


@app.delete("/api/accounts/<path:email>")
def remove_account(email):
    conn = get_db()
    conn.execute("DELETE FROM accounts WHERE email = ?", (email,))
    conn.commit()
    return jsonify({"ok": True})


@app.post("/api/accounts/<path:email>/rescan")
def rescan_account(email):
    return jsonify({"ok": True})


if __name__ == "__main__":
    os.environ.setdefault("OAUTHLIB_INSECURE_TRANSPORT", "1")
    app.run(debug=True, port=5050)
