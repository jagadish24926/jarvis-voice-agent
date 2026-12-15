r"""
JARVIS VOICE v5 - Continuous listening + wake word "Jarvis".
No ENTER key. No PyAudio. Uses sounddevice + Google Speech Recognition.

How to use:
  python jarvis_voice.py
  Say: "Jarvis, open YouTube and search best movies in Telugu"
  Or say just "Jarvis", wait for "Yes Jagadish", then say your command.
  After a command, Jarvis stays in conversation mode for 45 seconds,
  so you can say follow-ups without "Jarvis", like:
    "now open Google and search Python tutorial"
    "next go to Flipkart and search shoes"
  Say "Jarvis, exit" to stop. Or press Ctrl+C / close the window.

Note: While this program runs, your mic is always listening in
6-second chunks and sending speech to Google to convert to text.
Close the window when you want privacy / to stop listening.

Setup (one time):
  pip install requests SpeechRecognition pyttsx3 sounddevice numpy
"""

import re
import time
import requests
import pyttsx3
import speech_recognition as sr

WEBHOOK_URL = "http://localhost:5678/webhook/jarvis-command"
RECORD_SECONDS = 6
SAMPLE_RATE = 16000
CONVERSATION_SECONDS = 45  # follow-ups without wake word

engine = pyttsx3.init()
engine.setProperty("rate", 175)

def speak(text):
    if not text:
        return
    print("Jarvis:", text, flush=True)
    engine.say(text)
    engine.runAndWait()

def record_and_transcribe():
    """Record one chunk, return text or None if silence / not understood."""
    try:
        import sounddevice as sd
    except ImportError:
        print("sounddevice missing. Run: pip install sounddevice numpy")
        time.sleep(3)
        return None
    try:
        recording = sd.rec(int(RECORD_SECONDS * SAMPLE_RATE),
                           samplerate=SAMPLE_RATE, channels=1, dtype="int16")
        sd.wait()
    except Exception as e:
        print(f"Mic error: {e}")
        time.sleep(2)
        return None
    # Silence check: if volume is very low, skip Google call
    try:
        import numpy as np
        if float(np.abs(recording).mean()) < 80:
            return None
    except Exception:
        pass
    r = sr.Recognizer()
    audio = sr.AudioData(recording.tobytes(), SAMPLE_RATE, 2)
    try:
        text = r.recognize_google(audio, language="en-IN")
        return text.strip()
    except Exception:
        return None

def extract_command(text, in_conversation):
    """
    Return command string or None.
    - "Jarvis, open YouTube" -> "open YouTube"
    - "Hey Jarvis open Google" -> "open Google"
    - "Jarvis" alone -> "" (wake only, ask what to do)
    - In conversation mode, any speech is a command.
    - Otherwise, ignore speech without wake word.
    """
    low = text.lower().strip()
    # Find wake word
    m = re.search(r"\b(hey\s+)?jarvis\b[:,]?\s*", low)
    if m:
        rest = text[m.end():].strip(" ,.:")
        return rest  # may be empty
    if in_conversation:
        return text.strip()
    return None

def ask_jarvis(text):
    try:
        resp = requests.post(WEBHOOK_URL, json={"text": text}, timeout=60)
    except requests.exceptions.ConnectionError:
        return "I could not reach n8n. Is n8n running and Published?"
    except requests.exceptions.Timeout:
        return "n8n took too long to reply. Try again."
    if resp.status_code != 200:
        return f"n8n returned error {resp.status_code}. Check Executions in n8n."
    try:
        data = resp.json()
    except ValueError:
        return resp.text.strip() or "Done."
    reply = data.get("reply") or data.get("output") or data.get("text") or ""
    return reply.strip() or "Done."

def main():
    print("=" * 55)
    print("JARVIS VOICE v5 - Continuous listening")
    print('Say "Jarvis, ..." anytime. No ENTER key.')
    print("After a command, follow-ups work for 45 seconds")
    print('without saying Jarvis. Say "Jarvis, exit" to stop.')
    print("Webhook:", WEBHOOK_URL)
    print("=" * 55)
    speak("Hello Jagadish, Jarvis is listening. Say Jarvis and tell me what to do.")

    conversation_until = 0
    while True:
        in_conv = time.time() < conversation_until
        print("\nListening..." + (" (conversation mode, just speak)" if in_conv else ' (say "Jarvis, ...")'), flush=True)
        text = record_and_transcribe()
        if not text:
            continue
        print("Heard:", text, flush=True)
        command = extract_command(text, in_conv)
        if command is None:
            print("(No wake word, ignoring)", flush=True)
            continue
        if command == "":
            speak("Yes Jagadish, tell me.")
            conversation_until = time.time() + CONVERSATION_SECONDS
            continue
        print("Command:", command, flush=True)
        if command.lower() in ("exit", "quit", "stop", "stop listening", "bye", "goodbye"):
            speak("Goodbye, Jagadish. Jarvis stopping.")
            break
        reply = ask_jarvis(command)
        speak(reply)
        # Stay in conversation mode for follow-ups: "now...", "next..."
        conversation_until = time.time() + CONVERSATION_SECONDS

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nBye.")
