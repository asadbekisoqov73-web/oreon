"""Vercel Flask endpoint for the optional static Mini App and Telegram webhook demo."""
import os
from flask import Flask, request, jsonify
app = Flask(__name__)
BOT_TOKEN = os.getenv("BOT_TOKEN", "")

@app.get("/")
def home():
    return jsonify({"status":"ok","app":"Independent cookie & creme demo"})
@app.get("/api/health")
def health():
    return jsonify({"status":"ok"})
@app.post("/api/webhook")
def webhook():
    update=request.get_json(silent=True) or {}; message=update.get("message") or {}; chat_id=(message.get("chat") or {}).get("id"); text=message.get("text") or ""
    if chat_id and text and BOT_TOKEN:
        import requests
        reply="🍪 Welcome to OREO World!\nIndependent demo project; not an official store."
        requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",json={"chat_id":chat_id,"text":reply},timeout=10)
    return "ok",200
