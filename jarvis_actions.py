r"""
JARVIS ACTIONS SERVER v5 - Level 2 powers.
Runs on your Windows laptop. n8n calls http://127.0.0.1:5000/run
with {"action": "...", "query": "..."}

Actions:
  open_youtube + query   -> YouTube search
  open_flipkart + query  -> Flipkart search
  open_google + query    -> Google search
  open_website + query   -> Amazon / Instagram / GitHub / Gmail / etc.
  open_app + query       -> VS Code / Calculator / Explorer / Spotify / Chrome...
  write_note + query     -> Save note to C:\Jarvis\notes.txt and open it
  open_notes             -> Open notes.txt
  open_notepad           -> Notepad
  get_weather + query    -> Weather for a city (default Hyderabad), spoken back
  chat                   -> No laptop action (handled in n8n)

Safety: allow-list only. No delete, format, shutdown, or pay.
"""

import os
import subprocess
import datetime
from urllib.parse import quote_plus
from flask import Flask, request, jsonify

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
NOTES_FILE = os.path.join(BASE_DIR, "notes.txt")

SITES = {
    "amazon": "https://www.amazon.in",
    "instagram": "https://www.instagram.com",
    "github": "https://github.com",
    "gmail": "https://mail.google.com",
    "whatsapp": "https://web.whatsapp.com",
    "linkedin": "https://www.linkedin.com",
    "facebook": "https://www.facebook.com",
    "twitter": "https://x.com",
    "x": "https://x.com",
    "chatgpt": "https://chatgpt.com",
    "youtube": "https://www.youtube.com",
    "flipkart": "https://www.flipkart.com",
    "google": "https://www.google.com",
    "spotify": "https://open.spotify.com",
    "netflix": "https://www.netflix.com",
}

APPS = {
    "chrome": ["cmd", "/c", "start", "chrome"],
    "notepad": ["cmd", "/c", "start", "notepad.exe"],
    "calculator": ["cmd", "/c", "start", "calc.exe"],
    "calc": ["cmd", "/c", "start", "calc.exe"],
    "explorer": ["cmd", "/c", "start", "explorer.exe"],
    "file explorer": ["cmd", "/c", "start", "explorer.exe"],
    "vs code": ["cmd", "/c", "start", "code"],
    "vscode": ["cmd", "/c", "start", "code"],
    "code": ["cmd", "/c", "start", "code"],
    "spotify": ["cmd", "/c", "start", "spotify:"],
    "paint": ["cmd", "/c", "start", "mspaint.exe"],
    "word": ["cmd", "/c", "start", "winword.exe"],
    "excel": ["cmd", "/c", "start", "excel.exe"],
    "powerpoint": ["cmd", "/c", "start", "powerpnt.exe"],
}

def open_chrome(url):
    subprocess.Popen(["cmd", "/c", "start", "chrome", url], shell=False)

@app.route("/run", methods=["POST"])
def run():
    data = request.get_json(silent=True) or {}
    action = str(data.get("action", "")).strip().lower()
    query = str(data.get("query") or "").strip()
    qlow = query.lower()
    try:
        if action == "open_youtube":
            url = f"https://www.youtube.com/results?search_query={quote_plus(query)}" if query else "https://www.youtube.com"
            open_chrome(url); msg = f"Opening YouTube and searching for {query}." if query else "Opening YouTube."
        elif action == "open_flipkart":
            url = f"https://www.flipkart.com/search?q={quote_plus(query)}" if query else "https://www.flipkart.com"
            open_chrome(url); msg = f"Opening Flipkart and searching for {query}." if query else "Opening Flipkart."
        elif action == "open_google":
            url = f"https://www.google.com/search?q={quote_plus(query)}" if query else "https://www.google.com"
            open_chrome(url); msg = f"Opening Google and searching for {query}." if query else "Opening Google."
        elif action == "open_website":
            if qlow in SITES:
                url = SITES[qlow]
            elif "." in qlow and " " not in qlow:
                url = query if query.startswith("http") else f"https://{query}"
            elif qlow:
                url = f"https://www.google.com/search?q={quote_plus(query)}"
            else:
                url = "https://www.google.com"
            open_chrome(url); msg = f"Opening {query}."
        elif action == "open_app":
            cmd = None
            for name, c in APPS.items():
                if name in qlow:
                    cmd = c; break
            if not cmd:
                return jsonify({"ok": False, "message": f"I don't know how to open {query} yet."}), 200
            subprocess.Popen(cmd, shell=False); msg = f"Opening {query}."
        elif action == "write_note":
            if not query:
                return jsonify({"ok": False, "message": "Tell me what note to write."}), 200
            stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
            with open(NOTES_FILE, "a", encoding="utf-8") as f:
                f.write(f"[{stamp}] {query}\n")
            subprocess.Popen(["cmd", "/c", "start", "notepad.exe", NOTES_FILE], shell=False)
            msg = f"Note saved: {query}"
        elif action in ("open_notes", "open_notepad"):
            if action == "open_notes" and os.path.exists(NOTES_FILE):
                subprocess.Popen(["cmd", "/c", "start", "notepad.exe", NOTES_FILE], shell=False)
                msg = "Opening your notes."
            else:
                subprocess.Popen(["cmd", "/c", "start", "notepad.exe"], shell=False)
                msg = "Opening Notepad."
        elif action == "get_weather":
            city = query or "Hyderabad"
            msg = None
            try:
                import requests as req
                r = req.get(f"https://wttr.in/{quote_plus(city)}?format=%C+%t+feels+like+%f+humidity+%h+wind+%w", timeout=10)
                if r.ok and r.text.strip():
                    msg = f"Weather in {city}: {r.text.strip()}."
            except Exception:
                pass
            if not msg:
                open_chrome(f"https://www.google.com/search?q={quote_plus('weather in ' + city)}")
                msg = f"Opening Google for weather in {city}."
        else:
            return jsonify({"ok": False, "error": f"action not allowed: {action}"}), 400
        print(f"Jarvis action: {action} query={query!r} -> {msg}", flush=True)
        return jsonify({"ok": True, "action": action, "query": query, "message": msg})
    except Exception as e:
        print(f"Jarvis action failed: {action}: {e}", flush=True)
        return jsonify({"ok": False, "message": f"Sorry, that failed: {e}"}), 200

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"ok": True, "service": "jarvis-actions-v5"})

if __name__ == "__main__":
    print("=" * 55)
    print("JARVIS ACTIONS SERVER v5 - ready (Level 2)")
    print("Listening on http://127.0.0.1:5000/run")
    print("Keep this window open. n8n will call it.")
    print("=" * 55)
    app.run(host="127.0.0.1", port=5000, debug=False)
