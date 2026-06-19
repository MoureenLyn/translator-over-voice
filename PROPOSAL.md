# Translator Over Voice

## The Problem

Football fans who watch classic or international matches on platforms like
[footballia.eu](https://footballia.eu) often encounter commentary in languages
they do not speak — Spanish, Italian, German, Portuguese, and others. No subtitles
are provided, leaving viewers unable to follow the commentary that brings matches
to life.

---

## The Solution

A lightweight real-time translator that listens to the broadcast audio, automatically
detects the language, and displays rolling English subtitles — with no manual setup
required per match.

---

## How It Works

```
Audio source  →  Speech-to-text  →  Translation  →  Subtitle display
(PC / iPad)      (Whisper AI)        (LLaMA AI)       (overlay / browser)
```

1. **Audio capture** — Silently captures whatever is playing in the browser (PC),
   or listens via microphone (iPad/iPhone).
2. **Smart chunking** — Voice Activity Detection flushes a segment the moment the
   commentator pauses, rather than waiting for a fixed timer. This keeps subtitles
   aligned with natural speech rhythm.
3. **Transcription** — OpenAI Whisper (via Groq cloud) converts speech to text,
   auto-detecting the source language.
4. **Translation** — LLaMA 3 translates the transcript to English in under a second.
5. **Display** — Subtitles appear in a floating overlay on PC, or in a browser
   window on iPad/iPhone.

---

## Features

| Feature | Detail |
|---|---|
| Language support | Any language Whisper recognises (Spanish, Italian, German, French, Portuguese, and more) |
| Latency | ~3–4 seconds from speech to subtitle |
| Platforms | Windows PC (Python app), any browser (HTML app), iPad/iPhone |
| Audio source | System audio loopback (PC) or microphone (mobile) |
| VAD | Phrase-level detection — subtitles appear at natural sentence boundaries |
| Cost | Free up to 2 hours/day (Groq free tier); ~$0.006/min beyond that |
| Privacy | API key stored locally; no audio is stored by the service |

---

## Technical Stack

| Component | Technology |
|---|---|
| Speech-to-text | OpenAI Whisper (`whisper-large-v3-turbo`) via Groq API |
| Translation | Meta LLaMA 3.1 8B Instant via Groq API |
| Voice Activity Detection | Silero VAD (PC) / Web Audio API energy (browser) |
| Audio capture (PC) | Windows WASAPI loopback via PyAudioWPatch |
| Audio capture (browser) | `getDisplayMedia` (tab audio) / `getUserMedia` (mic) |
| Desktop UI | Python + tkinter floating overlay |
| Browser/mobile UI | Single HTML file, no installation required |

---

## Usage

### PC (best quality — works with earphones)
1. Run `run_groq.bat`
2. Play a match in the browser
3. A subtitle bar appears at the bottom of the screen

### Browser / iPad
1. Open `translator.html` in any browser
2. Enter your Groq API key once (saved automatically)
3. Click **Tab Audio** (PC) or **Mic Audio** (iPad) → **Start**
4. On PC: click **Pop out subtitle window** to float subtitles over the match tab

---

## Cost Estimate

| Usage | Cost |
|---|---|
| 1 match/day (~2 hrs) | **Free** (Groq free tier) |
| Heavy use (10 hrs/day) | ~$0.05/day |
| 1 month heavy use | ~$1.50 |

---

## Potential Extensions

- **Chinese / multilingual subtitles** — swap the LLaMA translation target language
- **iOS native app** — package the HTML app as a PWA for home screen install
- **Other streaming platforms** — works on any website that plays video with audio
- **Live TV / streaming** — extend to capture from any audio source on the PC
- **Subtitle history export** — save translated subtitles as a text file after the match

---

## Requirements

- Windows PC (for the Python app) or any device with a modern browser (for HTML app)
- Groq API account (free) — [console.groq.com](https://console.groq.com)
- Internet connection for API calls
- Python 3.8+ (PC app only)
