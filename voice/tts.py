import asyncio
from html import unescape
import os
import queue
import re
import subprocess
import tempfile
import threading
import time
from core.config_store import CONFIG
from config.constants import VOICE_PRESETS

def clean_speech_text(raw_text: str) -> str:
    txt = unescape(raw_text or "")
    txt = txt.replace("**", "").replace("*", "").replace("`", "").replace("#", "")
    txt = re.sub(
        r"[\U0001F000-\U0001FAFF\u2600-\u27BF]",
        "",
        txt,
    )
    return re.sub(r"\s+", " ", txt).strip()

class FastVoiceEngine:
    def __init__(self):
        self._pygame_ready = False
        self._speech_state_lock = threading.Lock()
        self._speech_generation = 0
        self._speech_active = threading.Event()
        self._voice_queue = queue.Queue()
        self._current_cancellation = None
        try:
            import pygame

            pygame.mixer.init(frequency=24000, size=-16, channels=1, buffer=512)
            self._pygame_ready = True
        except Exception as e:
            print(f"[Pygame Init Error]: {e}")
            self._pygame_ready = False
        self._worker_thread = threading.Thread(target=self._worker_loop, name="TTS-Worker", daemon=True)
        self._worker_thread.start()

    @property
    def is_speaking(self) -> bool:
        return self._speech_active.is_set()

    @property
    def speech_generation(self) -> int:
        with self._speech_state_lock:
            return self._speech_generation

    def stop(self):
        with self._speech_state_lock:
            self._speech_generation += 1
            cancellation = self._current_cancellation
            if cancellation is not None:
                cancellation.set()
        while True:
            try:
                _, dropped_cancellation, _, on_end, _, _, _ = self._voice_queue.get_nowait()
                dropped_cancellation.set()
                if on_end:
                    try:
                        on_end()
                    except Exception:
                        pass
            except queue.Empty:
                break
        if self._pygame_ready:
            try:
                import pygame

                pygame.mixer.music.stop()
            except Exception:
                pass
        self._speech_active.clear()

    def _worker_loop(self):
        while True:
            clean, cancellation, on_start, on_end, voice_id, rate, pitch = self._voice_queue.get()
            with self._speech_state_lock:
                self._current_cancellation = cancellation

            audio_files = set()
            audio_files_lock = threading.Lock()
            try:
                if cancellation.is_set():
                    continue

                import pygame

                if not self._pygame_ready:
                    raise RuntimeError("Pygame audio output is unavailable")

                parts = [
                    part.strip()
                    for part in re.split(r"(?<=[.!?…])\s+", clean)
                    if part.strip()
                ]
                speech_parts = parts
                audio_queue = queue.Queue()

                def queue_audio_file(audio_path):
                    if cancellation.is_set():
                        if os.path.exists(audio_path):
                            os.remove(audio_path)
                        return False
                    with audio_files_lock:
                        if cancellation.is_set():
                            if os.path.exists(audio_path):
                                os.remove(audio_path)
                            return False
                        audio_files.add(audio_path)
                        audio_queue.put((audio_path, None))
                    return True

                def synthesize_edge_part(part):
                    if cancellation.is_set():
                        return False
                    import edge_tts

                    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as audio_file:
                        audio_path = audio_file.name

                    async def synthesize_to_file():
                        communication = edge_tts.Communicate(part, voice_id, rate=rate, pitch=pitch)
                        with open(audio_path, "wb") as output:
                            async for item in communication.stream():
                                if cancellation.is_set():
                                    return False
                                if item["type"] == "audio":
                                    output.write(item["data"])
                        return True

                    try:
                        completed = asyncio.run(synthesize_to_file())
                        if not completed or cancellation.is_set() or os.path.getsize(audio_path) == 0:
                            os.remove(audio_path)
                            return False
                        return queue_audio_file(audio_path)
                    except Exception:
                        if os.path.exists(audio_path):
                            os.remove(audio_path)
                        raise

                def synthesize_local_part(part):
                    if cancellation.is_set():
                        return False
                    wav_path = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
                    script = (
                        "Add-Type -AssemblyName System.Speech; "
                        "$text = [Console]::In.ReadToEnd(); "
                        "$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                        "$synth.SetOutputToWaveFile($env:TTS_WAV_PATH); "
                        "$synth.Speak($text); $synth.Dispose()"
                    )
                    env = os.environ.copy()
                    env["TTS_WAV_PATH"] = wav_path
                    try:
                        result = subprocess.run(
                            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
                            input=part,
                            text=True,
                            capture_output=True,
                            timeout=60,
                            env=env,
                            check=False,
                        )
                        if result.returncode != 0:
                            raise RuntimeError(result.stderr.strip() or "Windows локальний TTS недоступний")
                        if cancellation.is_set():
                            if os.path.exists(wav_path):
                                os.remove(wav_path)
                            return False
                        if not os.path.exists(wav_path) or os.path.getsize(wav_path) == 0:
                            if os.path.exists(wav_path):
                                os.remove(wav_path)
                            return False
                        return queue_audio_file(wav_path)
                    except Exception:
                        if os.path.exists(wav_path):
                            os.remove(wav_path)
                        raise

                def produce_audio():
                    try:
                        for part in speech_parts:
                            try:
                                completed = synthesize_edge_part(part)
                            except Exception as edge_error:
                                print(f"[Edge TTS]: {edge_error}; using Windows local speech.")
                                completed = synthesize_local_part(part)
                            if not completed:
                                break
                    except Exception as exc:
                        audio_queue.put((None, exc))
                    finally:
                        audio_queue.put((None, None))

                producer = threading.Thread(target=produce_audio, name="TTS-Synthesis", daemon=True)
                producer.start()
                pygame.mixer.music.set_volume(max(0.0, min(1.0, float(CONFIG.data.get("volume", 0.9)))))
                started = False
                while not cancellation.is_set():
                    try:
                        audio_path, synthesis_error = audio_queue.get(timeout=0.1)
                    except queue.Empty:
                        continue
                    if audio_path is None:
                        if synthesis_error is None:
                            break
                        print(f"[TTS Error]: {synthesis_error}")
                        continue
                    try:
                        if cancellation.is_set():
                            continue
                        pygame.mixer.music.load(audio_path)
                        if not started:
                            started = True
                            if on_start:
                                on_start()
                        pygame.mixer.music.play()
                        while pygame.mixer.music.get_busy() and not cancellation.is_set():
                            time.sleep(0.02)
                        if cancellation.is_set():
                            pygame.mixer.music.stop()
                    finally:
                        try:
                            pygame.mixer.music.unload()
                        except Exception:
                            pass
                        with audio_files_lock:
                            audio_files.discard(audio_path)
                        if os.path.exists(audio_path):
                            os.remove(audio_path)
                if cancellation.is_set():
                    pygame.mixer.music.stop()
            except Exception as exc:
                print(f"[TTS Error]: {exc}")
            finally:
                with audio_files_lock:
                    remaining_files = list(audio_files)
                    audio_files.clear()
                for audio_path in remaining_files:
                    if os.path.exists(audio_path):
                        try:
                            os.remove(audio_path)
                        except OSError as exc:
                            print(f"[TTS Cleanup Error]: {exc}")
                with self._speech_state_lock:
                    if self._current_cancellation is cancellation:
                        self._current_cancellation = None
                    if self._voice_queue.empty():
                        self._speech_active.clear()
                if on_end:
                    try:
                        on_end()
                    except Exception:
                        pass

    def speak(self, text: str, on_start=None, on_end=None, force_voice: bool = False):
        if not force_voice and not CONFIG.data.get("voice_enabled", True):
            if on_end:
                on_end()
            return

        clean = clean_speech_text(text)
        if not clean:
            if on_end:
                on_end()
            return

        cancellation = threading.Event()
        with self._speech_state_lock:
            self._speech_generation += 1

        try:
            default_voice = "guy_friendly" if CONFIG.data.get("language") == "en" else "ostap_energetic"
            voice = VOICE_PRESETS.get(CONFIG.data.get("voice"), VOICE_PRESETS[default_voice])
            voice_id = voice["voice_id"]
            rate = voice["rate"]
            pitch = voice["pitch"]
            with self._speech_state_lock:
                self._voice_queue.put_nowait((clean, cancellation, on_start, on_end, voice_id, rate, pitch))
                self._speech_active.set()
        except Exception as exc:
            cancellation.set()
            print(f"[TTS Queue Error]: {exc}")
            try:
                if on_end:
                    on_end()
            except Exception:
                pass

VOICE_ENGINE = FastVoiceEngine()
