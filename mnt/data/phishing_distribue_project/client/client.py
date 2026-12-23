import os
import requests
from dotenv import load_dotenv

# Charge les mots de passe depuis le .env (aucun mot de passe en dur ici).
load_dotenv()

AUTH_LOGIN = "http://localhost:5001/login"
GATEWAY_SUBMIT = "http://localhost:5000/scan"
GATEWAY_REPORTS = "http://localhost:5000/reports"


def login(username, password):
    r = requests.post(AUTH_LOGIN, json={"username": username, "password": password}, timeout=3)
    r.raise_for_status()
    return r.json()["token"]


def submit_email(token):
    suspicious_email = {
        "sender": "security@fake-bank.xyz",
        "subject": "URGENT: verify your bank account",
        "content": "Click http://fake-bank.xyz/login now to confirm your password. Your account will be suspended.",
        "has_attachment": True
    }
    r = requests.post(
        GATEWAY_SUBMIT,
        headers={"Authorization": f"Bearer {token}"},
        json=suspicious_email,
        timeout=5
    )
    print("SUBMIT STATUS:", r.status_code)
    print(r.json())


def list_reports(token):
    r = requests.get(
        GATEWAY_REPORTS,
        headers={"Authorization": f"Bearer {token}"},
        timeout=5
    )
    print("REPORTS STATUS:", r.status_code)
    print(r.json())


if __name__ == "__main__":
    token = login("admin", os.getenv("ADMIN_PASSWORD"))
    submit_email(token)
    list_reports(token)

    # Demonstration acces refuse : un utilisateur simple ne peut pas lister les rapports
    user_token = login("user", os.getenv("USER_PASSWORD"))
    list_reports(user_token)
