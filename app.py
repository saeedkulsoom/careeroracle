"""
app.py  —  Career Oracle: the thin Flask web layer.

STEP 2 of the build. This file contains NO business logic. Every route does
exactly one thing: parse the request, call a function from dsa_engine.py, and
return its result as JSON. All the data structures and algorithms live in
dsa_engine.py.

Run:
    pip install flask flask-cors
    python app.py
Then the API is available at http://localhost:5000
"""

from flask import Flask, request, jsonify
from flask_cors import CORS

# Import the entire DSA core. app.py never re-implements any of it.
from dsa_engine import (
    create_user,
    get_user,
    login_user,
    change_password,
    delete_user,
    set_custom_id,
    start_assessment,
    submit_answer,
    confirm_direction,
    get_dashboard,
)

app = Flask(__name__)
CORS(app)  # let the frontend (opened from a file or another port) call the API


@app.route("/")
def health():
    """Health check — confirms the server and DSA engine are wired up."""
    return jsonify({"status": "ok", "service": "Career Oracle API"})


@app.route("/signup", methods=["POST"])
def signup():
    """Create a user (name, age, email, education, password) -> generated ID."""
    data = request.get_json(force=True)
    uid = create_user(
        data.get("name"),
        data.get("age"),
        data.get("email"),
        data.get("education"),
        data.get("password"),
    )
    return jsonify({"id": uid})


@app.route("/login", methods=["POST"])
def login():
    """Returning user login: verify ID + password, then return the profile."""
    data = request.get_json(force=True)
    result = login_user(data.get("id"), data.get("password"))
    if not result["ok"]:
        return jsonify({"error": result["reason"]}), 401
    user = result["user"]
    return jsonify({
        "id": user["id"],
        "name": user["name"],
        "age": user["age"],
        "email": user["email"],
        "education": user["education"],
        "has_results": user.get("results") is not None,
        "results": user.get("results"),
        "history": user.get("results_history", []),
    })


@app.route("/change-password", methods=["POST"])
def change_pwd():
    """Settings password manager: update password after confirming the current one."""
    data = request.get_json(force=True)
    ok, message = change_password(data.get("id"), data.get("current"), data.get("new"))
    return jsonify({"ok": ok, "message": message}), (200 if ok else 400)


@app.route("/delete-account", methods=["POST"])
def delete_acct():
    """Settings: permanently delete an account after confirming the password."""
    data = request.get_json(force=True)
    ok, message = delete_user(data.get("id"), data.get("password"))
    return jsonify({"ok": ok, "message": message}), (200 if ok else 400)


@app.route("/start", methods=["POST"])
def start():
    """Begin a fresh assessment session for the given user ID."""
    data = request.get_json(force=True)
    return jsonify(start_assessment(data.get("id")))


@app.route("/answer", methods=["POST"])
def answer():
    """Submit one answer; get the next question or an end-of-level preview."""
    data = request.get_json(force=True)
    return jsonify(submit_answer(data.get("id"), data.get("option")))


@app.route("/confirm", methods=["POST"])
def confirm():
    """Handle the 'Are you satisfied?' gate: finish, or go deeper a level."""
    data = request.get_json(force=True)
    return jsonify(confirm_direction(data.get("id"), bool(data.get("satisfied"))))


@app.route("/dashboard/<uid>", methods=["GET"])
def dashboard(uid):
    """Return a user's saved results for the dashboard."""
    return jsonify(get_dashboard(uid))


@app.route("/change-id", methods=["POST"])
def change_id():
    """Settings: re-key a user to a new custom ID (validates uniqueness)."""
    data = request.get_json(force=True)
    ok, message = set_custom_id(data.get("current_id"), data.get("new_id"))
    status = 200 if ok else 400
    return jsonify({"ok": ok, "message": message}), status


if __name__ == "__main__":
    app.run(debug=True, port=5000)
