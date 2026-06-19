# Translator Over Voice

Real-time English subtitle translator for foreign-language football broadcasts.

Watches audio from any football stream, auto-detects the language, and displays
rolling English subtitles — with no manual setup required per match.

---

## How It Works

```
Audio source  →  Whisper AI  →  LLaMA AI  →  Subtitle overlay
(PC / iPad)      (transcribe)   (translate)   (floating window)
```

- **Voice Activity Detection** flushes segments at natural speech pauses
- **Auto language detection** — Spanish, Italian, German, French, Portuguese, and more
- **~3–4 second delay** from speech to subtitle

---

## Two Versions

### Python app — PC (recommended, works with earphones)
Captures system audio silently via Windows WASAPI loopback.

```bash
# First time setup
setup.bat

# Run (requires free Groq API key)
run_groq.bat
```

### HTML app — PC browser + iPad
No installation. Open in any browser, enter API key once, start translating.

- **PC**: captures tab audio via screen share (one click to select tab)
- **iPad/iPhone**: captures microphone audio (mic picks up speaker)
- Includes a **pop-out subtitle window** that floats over the football tab

---

## Setup

### 1. Get a free Groq API key
Sign up at [console.groq.com](https://console.groq.com) — free tier includes 2 hours/day of audio.

### 2. Python app (PC)
```bash
# Run setup (creates virtual environment, installs dependencies)
setup.bat

# Add your Groq API key to run_groq.bat
# Then launch:
run_groq.bat
```

### 3. HTML app (PC or iPad)
- Open `translator.html` in Chrome, Edge, or Safari
- Enter your Groq API key (saved automatically in the browser)
- Choose **Tab Audio** (PC) or **Mic Audio** (iPad) and click **Start**

---

## Tech Stack

| Component | Technology |
|---|---|
| Speech-to-text | OpenAI Whisper (`whisper-large-v3-turbo`) via Groq |
| Translation | Meta LLaMA 3.1 8B Instant via Groq |
| Voice Activity Detection | Silero VAD (Python) / Web Audio API (browser) |
| Audio capture — PC | Windows WASAPI loopback (PyAudioWPatch) |
| Audio capture — browser | `getDisplayMedia` / `getUserMedia` |
| Desktop UI | Python + tkinter floating overlay |
| Mobile UI | Single HTML file, no install required |

---

## Cost

| Usage | Cost |
|---|---|
| 1 match/day (~2 hours) | **Free** (Groq free tier) |
| Heavy use (10 hrs/day) | ~$0.05/day |

---

## Requirements

- **Python app**: Windows PC, Python 3.8+
- **HTML app**: Any device with Chrome, Edge, or Safari
- **API**: Free Groq account — [console.groq.com](https://console.groq.com)

---

## License

MIT — free to use, modify, and distribute.
