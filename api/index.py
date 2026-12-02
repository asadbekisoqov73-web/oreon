from flask import Flask, request, jsonify
from werkzeug.middleware.proxy_fix import ProxyFix
import os

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1)
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
@app.route("/", methods=["GET"])
def home():
    return jsonify({"status":"ok","app":"OREON Mini App"})
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status":"ok"})
@app.route("/api/webhook", methods=["POST"])
def webhook():
    update = request.get_json(silent=True) or {}
    message = update.get("message") or {}
    text = message.get("text") or ""
    chat_id = (message.get("chat") or {}).get("id")
    if chat_id and text:
        import requests
        reply = "Welcome to OREON®\nDiscover extraordinary cookie experiences.\n\nTimeless Taste. Modern Twist."
        if text.startswith("/"):
            reply = "OREON demo tayyor. Mini App tugmasini yoki menyuni oching."
        requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",json={"chat_id":chat_id,"text":reply},timeout=10)
    return "ok",200

if __name__ == "__main__":
    app.run(host="0.0.0.0",port=int(os.getenv("PORT",8080)))
