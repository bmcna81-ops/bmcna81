import os, io, requests
from flask import Flask, request, jsonify

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY env var missing")

app = Flask(__name__)

API_URL = "https://api.openai.com/v1/audio/transcriptions"
MODEL_PRIMARY = os.environ.get("TRANSCRIBE_MODEL", "gpt-4o-mini-transcribe")
TIMEOUT = int(os.environ.get("HTTP_TIMEOUT_SEC", 120))

@app.route("/health", methods=["GET"])
def health():
    return {"ok": True}

@app.route("/transcribe", methods=["POST"])
def transcribe():
    f = request.files.get("file")
    if not f:
        return jsonify({"error": "file is required"}), 400

    files = {"file": (f.filename, f.stream, f.mimetype or "audio/mpeg")}
    data_basic = {
        "model": MODEL_PRIMARY,
        "temperature": 0,
    }
    headers = {"Authorization": f"Bearer {OPENAI_API_KEY}"}
    r = requests.post(API_URL, headers=headers, data=data_basic, files=files, timeout=TIMEOUT)
    if not r.ok:
        return jsonify({"error": "transcription_failed", "detail": r.text}), 500
    jr = r.json()
    text = jr.get("text", "").strip()
    return jsonify({
        "text": text,
        "language": "unknown",
        "duration_sec": None,
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
