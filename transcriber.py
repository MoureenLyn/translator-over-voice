import os
import io
import re
import wave
import queue
import threading
import numpy as np

GROQ_TRANSCRIBE_MODEL = "whisper-large-v3-turbo"
GROQ_TRANSLATE_MODEL = "llama-3.1-8b-instant"

# Known Whisper hallucinations to suppress
HALLUCINATIONS = {
    "thank you", "thank you!", "thanks", "thanks!", "thanks for watching",
    "thanks for watching!", "bye", "bye!", "see you next time", "you",
    "please subscribe", "subtitles by", "[music]", "[applause]", "...",
}
LOCAL_MODEL_DEFAULT = "small"


def _numpy_to_wav_bytes(audio: np.ndarray, sample_rate: int = 16000) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        audio_int16 = np.clip(audio * 32767, -32768, 32767).astype(np.int16)
        wf.writeframes(audio_int16.tobytes())
    return buf.getvalue()


def _is_hallucination(text: str) -> bool:
    cleaned = re.sub(r'[^a-zA-ZÀ-ÿ\s]', '', text).strip().lower()
    cleaned = ' '.join(cleaned.split())
    return cleaned in HALLUCINATIONS


class Transcriber:
    def __init__(self, model_size: str = LOCAL_MODEL_DEFAULT):
        self.model_size = model_size
        self._model = None
        self._groq_client = None
        self.use_groq = bool(os.environ.get("GROQ_API_KEY"))

    def load(self):
        if self.use_groq:
            from groq import Groq
            self._groq_client = Groq(api_key=os.environ["GROQ_API_KEY"])
            print(f"[Transcriber] Using Groq API  transcribe: {GROQ_TRANSCRIBE_MODEL}  translate: {GROQ_TRANSLATE_MODEL}")
        else:
            import whisper
            print(f"[Transcriber] Loading local Whisper model '{self.model_size}' ...")
            self._model = whisper.load_model(self.model_size)
            print("[Transcriber] Model ready.")

    def transcribe_translate(self, audio: np.ndarray) -> str:
        if self.use_groq:
            return self._transcribe_groq(audio)
        return self._transcribe_local(audio)

    def _transcribe_groq(self, audio: np.ndarray) -> str:
        wav_bytes = _numpy_to_wav_bytes(audio)

        # Step 1: transcribe with fast Whisper turbo
        result = self._groq_client.audio.transcriptions.create(
            file=("audio.wav", wav_bytes),
            model=GROQ_TRANSCRIBE_MODEL,
            response_format="text",
        )
        transcript = result if isinstance(result, str) else result.text
        transcript = transcript.strip()

        if not transcript or not re.search(r'[a-zA-ZÀ-ÿ]{3,}', transcript):
            return ""
        if _is_hallucination(transcript):
            return ""

        # Step 2: translate to English via LLaMA
        chat = self._groq_client.chat.completions.create(
            model=GROQ_TRANSLATE_MODEL,
            messages=[
                {"role": "system", "content": "You are a translator. Always output English only. If the input is already English, output it unchanged. If it is any other language, translate it to English. Output only the translated text, no explanations, no extra words."},
                {"role": "user", "content": transcript},
            ],
            temperature=0.1,
        )
        translated = chat.choices[0].message.content.strip()
        if _is_hallucination(translated):
            return ""
        return translated

    def _transcribe_local(self, audio: np.ndarray) -> str:
        result = self._model.transcribe(audio, task="translate", fp16=False)
        return result["text"].strip()

    def worker(self, audio_queue: queue.Queue, subtitle_queue: queue.Queue,
               stop_event: threading.Event, status_callback=None):
        while not stop_event.is_set():
            try:
                audio = audio_queue.get(timeout=1.0)
            except queue.Empty:
                continue

            if status_callback:
                status_callback("processing")

            try:
                text = self.transcribe_translate(audio)
                if text:
                    subtitle_queue.put(text)
                    print(f"[Transcript] {text}")
            except Exception as e:
                print(f"[Transcriber] Error: {e}")

            if status_callback:
                status_callback("listening")
