import json
from datetime import datetime
from flask import Flask, request, jsonify

app = Flask(__name__)
LOG_FILE = "audit.log"

def mask_token(value):
    if not value:
        return ""
    return value[:6] + "...MASKED"

@app.route("/log", methods=["POST"])
def log_event():
    data = request.get_json(silent=True) or {}

    event = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "event": str(data.get("event", "unknown"))[:80],
        "username": str(data.get("username", "anonymous"))[:80],
        "role": str(data.get("role", "unknown"))[:50],
        "status": str(data.get("status", "unknown"))[:50],
        "details": str(data.get("details", ""))[:200]
    }

    if "token" in data:
        event["token"] = mask_token(data.get("token"))

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")

    return jsonify({"message": "logged"})

if __name__ == "__main__":
    app.run(host="localhost", port=5002)