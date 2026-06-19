"""
Voice Translator — live subtitle overlay for foreign-language video/audio.

Captures system audio (WASAPI loopback) → Whisper (local, CPU) → English subtitles.

Usage:
    python main.py [--model tiny|base|small|medium|large] [--chunk 5]

Controls:
    Drag window   : move the subtitle bar
    Right-click   : close
    ESC           : quit
"""

import argparse
import queue
import threading

from audio_capture import AudioCapture
from transcriber import Transcriber
from subtitle_ui import SubtitleOverlay


def parse_args():
    p = argparse.ArgumentParser(description="Live voice translator with subtitle overlay")
    p.add_argument("--model", default="small",
                   choices=["tiny", "base", "small", "medium", "large"],
                   help="Whisper model size (default: small)")
    p.add_argument("--chunk", type=float, default=5.0,
                   help="Audio chunk duration in seconds (default: 5)")
    return p.parse_args()


def main():
    args = parse_args()

    # Shared queues
    audio_queue = queue.Queue(maxsize=4)
    subtitle_queue = queue.Queue()
    stop_event = threading.Event()

    # Build components
    capturer = AudioCapture(chunk_duration=args.chunk)
    transcriber = Transcriber(model_size=args.model)

    # Load Whisper (may download on first run)
    try:
        transcriber.load()
    except Exception as e:
        print(f"[Error] Could not load Whisper model: {e}")
        print("Make sure you ran setup.bat and the install completed successfully.")
        return

    # Build subtitle UI (must live on main thread)
    ui = SubtitleOverlay(subtitle_queue)

    def status_cb(key: str):
        ui.set_status(key)

    # Audio capture thread
    capture_thread = threading.Thread(
        target=capturer.capture_loop,
        args=(audio_queue, stop_event, status_cb),
        daemon=True,
        name="AudioCapture",
    )

    # Transcription thread
    transcribe_thread = threading.Thread(
        target=transcriber.worker,
        args=(audio_queue, subtitle_queue, stop_event, status_cb),
        daemon=True,
        name="Transcriber",
    )

    capture_thread.start()
    transcribe_thread.start()

    print("[Main] Subtitle overlay starting. Close the window or press ESC to quit.")
    try:
        ui.run()  # blocks until window is closed
    finally:
        stop_event.set()
        print("[Main] Stopped.")


if __name__ == "__main__":
    main()
