import numpy as np
import scipy.signal
import queue
import threading
from math import gcd

try:
    import pyaudiowpatch as pyaudio
    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False
    pyaudio = None

TARGET_RATE  = 16000   # Whisper expects 16 kHz mono
VAD_FRAME    = 512     # samples per VAD window (32 ms at 16 kHz)
MAX_SPEECH_S = 5.0     # force-flush after this many seconds without a pause
MIN_SPEECH_S = 0.5     # drop clips shorter than this (noise bursts)


class AudioCapture:
    def __init__(self, chunk_duration: float = 5.0):
        self.chunk_duration = chunk_duration  # used only if VAD unavailable

    # ---------------------------------------------------------------- private

    def _find_loopback_device(self, p):
        try:
            wasapi_info = p.get_host_api_info_by_type(pyaudio.paWASAPI)
        except OSError:
            raise RuntimeError("WASAPI is not available on this system.")

        default_idx = wasapi_info["defaultOutputDevice"]
        default_speakers = p.get_device_info_by_index(default_idx)

        if default_speakers.get("isLoopbackDevice", False):
            return default_speakers

        for loopback in p.get_loopback_device_info_generator():
            if default_speakers["name"] in loopback["name"]:
                return loopback

        raise RuntimeError(
            "No loopback device found.\n"
            "Fix: right-click the speaker icon → Sounds → Recording tab → "
            "right-click empty area → Show Disabled Devices → enable 'Stereo Mix'."
        )

    @staticmethod
    def _load_vad():
        try:
            import torch
            from silero_vad import load_silero_vad, VADIterator
            model = load_silero_vad()
            vad_iter = VADIterator(
                model,
                threshold=0.5,
                sampling_rate=TARGET_RATE,
                min_silence_duration_ms=400,  # 400 ms pause = phrase end
                speech_pad_ms=200,
            )
            print("[Audio] VAD: Silero loaded — will flush on speech pauses")
            return vad_iter
        except Exception as e:
            print(f"[Audio] VAD unavailable ({e}) — falling back to fixed chunks")
            return None

    # ----------------------------------------------------------------- public

    def capture_loop(self, audio_queue: queue.Queue, stop_event: threading.Event,
                     status_callback=None):
        if not PYAUDIO_AVAILABLE:
            print("[Audio] PyAudioWPatch is not installed. Run setup.bat first.")
            return

        p = pyaudio.PyAudio()
        try:
            device = self._find_loopback_device(p)
        except RuntimeError as e:
            print(f"[Audio] {e}")
            p.terminate()
            return

        native_rate = int(device["defaultSampleRate"])
        channels    = device["maxInputChannels"]
        print(f"[Audio] Device : {device['name']}  Rate: {native_rate} Hz  Ch: {channels}")

        vad_iter = self._load_vad()

        # Number of native samples that map to VAD_FRAME samples after resampling
        native_read = max(1, int(native_rate * VAD_FRAME / TARGET_RATE))

        stream = p.open(
            format=pyaudio.paFloat32,
            channels=channels,
            rate=native_rate,
            input=True,
            input_device_index=device["index"],
            frames_per_buffer=native_read * 4,
        )

        if status_callback:
            status_callback("listening")

        max_samples = int(TARGET_RATE * MAX_SPEECH_S)
        min_samples = int(TARGET_RATE * MIN_SPEECH_S)

        speech_buf  = []   # accumulated resampled audio for current segment
        vad_pending = []   # leftover samples not yet fed to VAD

        def push_chunk():
            if len(speech_buf) >= min_samples:
                chunk = np.array(speech_buf, dtype=np.float32)
                if audio_queue.full():
                    try:
                        audio_queue.get_nowait()
                    except queue.Empty:
                        pass
                audio_queue.put(chunk)

        def reset():
            speech_buf.clear()
            vad_pending.clear()
            if vad_iter:
                vad_iter.reset_states()

        try:
            while not stop_event.is_set():
                raw   = stream.read(native_read, exception_on_overflow=False)
                frame = np.frombuffer(raw, dtype=np.float32)

                # Mix to mono
                if channels > 1:
                    frame = frame.reshape(-1, channels).mean(axis=1)

                # Resample to 16 kHz
                if native_rate != TARGET_RATE:
                    g     = gcd(TARGET_RATE, native_rate)
                    frame = scipy.signal.resample_poly(
                        frame, TARGET_RATE // g, native_rate // g
                    ).astype(np.float32)

                speech_buf.extend(frame.tolist())

                if vad_iter is not None:
                    import torch
                    vad_pending.extend(frame.tolist())

                    # Feed complete 512-sample windows to VAD
                    while len(vad_pending) >= VAD_FRAME:
                        window         = np.array(vad_pending[:VAD_FRAME], dtype=np.float32)
                        vad_pending[:VAD_FRAME] = []
                        result         = vad_iter(torch.from_numpy(window), return_seconds=False)
                        if result and "end" in result:
                            push_chunk()
                            reset()
                            break

                # Force-flush on continuous commentary with no pause
                if len(speech_buf) >= max_samples:
                    push_chunk()
                    reset()

        finally:
            push_chunk()   # flush any remaining audio on exit
            stream.stop_stream()
            stream.close()
            p.terminate()
