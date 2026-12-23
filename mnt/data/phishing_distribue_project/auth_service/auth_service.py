import os
from datetime import datetime, timedelta
import secrets
from flask import Flask, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

# Charge les variables du fichier .env (mots de passe, etc.)
load_dotenv()


def require_env(name):
    """Lit une variable obligatoire depuis le .env, avec un message clair si elle manque."""
    value = os.getenv(name)
    if not value:
        raise RuntimeError(
            f"Variable {name} manquante. Copie .env.example en .env "
            f"et renseigne les mots de passe avant de lancer le service."
        )
    return value


app = Flask(__name__)

# Aucun mot de passe n'est ecrit dans le code : tout vient du fichier .env.
USERS = {
    "admin": {
        "password_hash": generate_password_hash(require_env("ADMIN_PASSWORD")),
        "role": "admin"
    },
    "analyst": {
        "password_hash": generate_password_hash(require_env("ANALYST_PASSWORD")),
        "role": "analyst"
    },
    "user": {
        "password_hash": generate_password_hash(require_env("USER_PASSWORD")),
        "role": "user"
    }
}

TOKENS = {}
TOKEN_TTL_MINUTES = 60
MAX_FIELD_SIZE = 100


def clean(value):
    if not isinstance(value, str):
        return ""
    return value.strip()[:MAX_FIELD_SIZE]


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = clean(data.get("username"))
    password = data.get("password") or ""

    user = USERS.get(username)
    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid credentials"}), 401

    token = secrets.token_urlsafe(32)
    TOKENS[token] = {
        "username": username,
        "role": user["role"],
        "expires_at": datetime.utcnow() + timedelta(minutes=TOKEN_TTL_MINUTES)
    }

    return jsonify({
        "token": token,
        "username": username,
        "role": user["role"]
    })


@app.route("/verify", methods=["POST"])
def verify():
    data = request.get_json(silent=True) or {}
    token = data.get("token") or ""

    session = TOKENS.get(token)
    if not session:
        return jsonify({"valid": False}), 401

    if session["expires_at"] < datetime.utcnow():
        TOKENS.pop(token, None)
        return jsonify({"valid": False}), 401

    return jsonify({
        "valid": True,
        "username": session["username"],
        "role": session["role"]
    })


if __name__ == "__main__":
    app.run(host="localhost", port=5001)
