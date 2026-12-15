# Jarvis — Voice-Controlled AI Agent

A voice-controlled assistant that runs on a Windows laptop. Speak a command, and Jarvis listens, understands it with an LLM workflow in n8n, acts on the laptop, and replies in voice.

## How it works

```
Microphone -> jarvis_voice.py (Python, speech recognition)
           -> local n8n workflow (Gemini LLM agent)
           -> jarvis_actions.py (local Flask action server)
           -> opens websites/apps, searches, saves notes
           -> spoken reply (text-to-speech)
```

## Features

- Wake-word listening — say "Jarvis" followed by a command, no keyboard needed
- Follow-up commands — keep talking for the next instruction
- Open websites and apps by voice (YouTube, Flipkart, Google, Notepad, and more)
- Search by voice — "Jarvis, search best movies in Telugu on YouTube"
- Notes — "Jarvis, note this down" saves to `notes.txt`
- Spoken replies using text-to-speech
- Safety by design — Jarvis never deletes files, formats drives, shuts down the PC, or makes payments

## Tech stack

- **Python** — voice capture, speech recognition, text-to-speech, local action server (Flask)
- **n8n** — LLM agent workflow (`jarvis-voice-v6.json`)
- **Google Gemini** — language model used by the n8n agent (`models/gemini-3.5-flash-lite`)

## Setup

1. Install Python packages:
   ```
   pip install flask requests SpeechRecognition sounddevice pyttsx3
   ```
2. Run n8n locally and import `jarvis-voice-v6.json`.
3. In the **Google Gemini Chat Model v6** node, select your own Google Gemini API credential, then Publish the workflow.
4. Start the action server:
   ```
   python jarvis_actions.py
   ```
5. Start Jarvis:
   ```
   python jarvis_voice.py
   ```
6. Say: **"Jarvis, open Flipkart"** or **"Jarvis, open YouTube and search best movies in Telugu"**.

Keep the n8n window open (minimised is fine) while using Jarvis. Say "Jarvis, exit" to stop.

## Files

| File | Purpose |
|---|---|
| `jarvis_voice.py` | Listens to the microphone, sends commands to n8n, speaks replies |
| `jarvis_actions.py` | Local Flask server that performs actions on the laptop |
| `jarvis-voice-v6.json` | n8n workflow — import this into your local n8n |

## Author

**Jagadish Chukka** — B.Tech CSE (AI & ML), Hyderabad
GitHub: [@jagadish24926](https://github.com/jagadish24926) · LinkedIn: [jagadishchukka](https://www.linkedin.com/in/jagadishchukka/)
