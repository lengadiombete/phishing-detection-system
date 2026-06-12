import re
from urllib.parse import urlparse
import Pyro5.api

MAX_TEXT_SIZE = 5000

SUSPICIOUS_WORDS = {
    "urgent": 15,
    "verify": 15,
    "password": 20,
    "bank": 10,
    "account": 10,
    "click": 15,
    "limited": 10,
    "suspended": 20,
    "login": 15,
    "security": 10,
    "confirm": 10,
}

SUSPICIOUS_TLDS = {".xyz", ".top", ".ru", ".tk", ".zip"}
SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd"}


def extract_urls(text: str):
    return re.findall(r"https?://[^\s]+", text or "")


@Pyro5.api.expose
class AnalysisService:
    def analyze(self, sender, subject, content, has_attachment=False):
        sender = sender or ""
        subject = subject or ""
        content = content or ""
        combined = f"{subject} {content}".lower()

        if len(combined) > MAX_TEXT_SIZE:
            return {
                "score": 0,
                "risk": "LOW",
                "urls": [],
                "reasons": ["Input too large, analysis refused"],
                "error": "INVALID_INPUT"
            }

        score = 0
        reasons = []
        urls = extract_urls(content)

        for word, points in SUSPICIOUS_WORDS.items():
            if word in combined:
                score += points
                reasons.append(f"Mot suspect détecté : {word} (+{points})")

        for url in urls:
            parsed = urlparse(url)
            domain = parsed.netloc.lower().replace("www.", "")
            score += 10
            reasons.append(f"URL détectée : {domain} (+10)")

            if any(domain.endswith(tld) for tld in SUSPICIOUS_TLDS):
                score += 20
                reasons.append(f"Domaine/TLD inhabituel : {domain} (+20)")

            if domain in SHORTENERS:
                score += 20
                reasons.append(f"URL raccourcie détectée : {domain} (+20)")

        sender_domain = sender.split("@")[-1].lower() if "@" in sender else ""
        for url in urls:
            domain = urlparse(url).netloc.lower().replace("www.", "")
            if sender_domain and sender_domain not in domain:
                score += 15
                reasons.append("Écart entre le domaine expéditeur et le domaine du lien (+15)")
                break

        if has_attachment:
            score += 15
            reasons.append("Pièce jointe annoncée dans les métadonnées (+15)")

        score = min(score, 100)
        if score >= 70:
            risk = "HIGH"
        elif score >= 40:
            risk = "MEDIUM"
        else:
            risk = "LOW"

        if not reasons:
            reasons.append("Aucun indicateur fort détecté")

        return {
            "score": score,
            "risk": risk,
            "urls": urls,
            "reasons": reasons
        }


if __name__ == "__main__":
    daemon = Pyro5.api.Daemon(host="localhost", port=9090)
    uri = daemon.register(AnalysisService, objectId="analysis.service")
    print("AnalysisService running")
    print(uri)
    daemon.requestLoop()
