from collections import OrderedDict, deque
import importlib
import math
import queue
import threading
import time
import tkinter as tk
from core.config_store import CONFIG
from utils.i18n import speech_locale
from voice.tts import VOICE_ENGINE

class SpeechRecognitionMixin:
    """Microphone capture and speech-recognition callbacks for the app."""

    def set_mic_listener(self, enable: bool):
        print(f"[МІКРОФОН] Перемикання стану: {enable}")
        CONFIG.data["mic_enabled"] = enable
        CONFIG.save()
        if enable and not getattr(self, "mic_running", False):
            self.start_mic_listener()
        elif not enable and getattr(self, "mic_running", False):
            self.stop_mic_listener()

    def start_mic_listener(self):
        print("[МІКРОФОН] Запуск потоку...")
        self.mic_running = True
        self.mic_thread = threading.Thread(target=self._mic_loop, daemon=True)
        self.mic_thread.start()

    def stop_mic_listener(self):
        print("[МІКРОФОН] Зупинка потоку...")
        self.mic_running = False
        self._mic_level = 0.0

    def _queue_mic_input(self, text: str, speech_generation: int):
        stripped_text = text.strip()
        if (
            len(stripped_text) < 8
            or len(stripped_text.split()) < 2
            or not self.mic_running
            or self.busy
            or self.is_speaking
            or VOICE_ENGINE.is_speaking
            or speech_generation != VOICE_ENGINE.speech_generation
            or self._mic_request_pending.is_set()
        ):
            return

        self._mic_request_pending.set()
        try:
            self.root.after(
                0,
                lambda t=text, g=speech_generation: self._process_mic_input(t, g),
            )
        except tk.TclError as exc:
            self._mic_request_pending.clear()
            print(f"[МІКРОФОН] Не вдалося передати команду у вікно: {exc}")

    def _process_mic_input(self, text: str, speech_generation: int):
        try:
            if (
                self.mic_running
                and not self.busy
                and not self.is_speaking
                and not VOICE_ENGINE.is_speaking
                and speech_generation == VOICE_ENGINE.speech_generation
            ):
                self.process_text_input(text)
        finally:
            self._mic_request_pending.clear()

    def _mic_loop(self):
        try:
            import speech_recognition as sr
        except ImportError as exc:
            self.mic_running = False
            print(f"[ПОМИЛКА МІКРОФОНА] Не встановлено SpeechRecognition: {exc}")
            return

        recognizer = sr.Recognizer()
        recognizer.energy_threshold = 400
        recognizer.dynamic_energy_threshold = False
        recognizer.pause_threshold = 0.8
        recognizer.non_speaking_duration = 0.4
        recognizer.phrase_threshold = 0.25
        recognizer.operation_timeout = 30.0
        use_sounddevice = False
        try:
            importlib.import_module("pyaudio")
        except (ImportError, OSError):
            try:
                import sounddevice as sd
                import numpy as np
                use_sounddevice = True
            except (ImportError, OSError) as exc:
                print(
                    "[ПОМИЛКА МІКРОФОНА] Потрібен PyAudio або sounddevice та numpy: "
                    f"{exc}"
                )
                self.mic_running = False
                return

        if not use_sounddevice:
            ambient_adjusted = False
            while self.mic_running:
                if self.busy or self.is_speaking or VOICE_ENGINE.is_speaking:
                    ambient_adjusted = False
                    time.sleep(0.2)
                    continue
                speech_generation = VOICE_ENGINE.speech_generation
                try:
                    with sr.Microphone() as source:
                        if not ambient_adjusted:
                            recognizer.adjust_for_ambient_noise(source, duration=0.8)
                            recognizer.energy_threshold = max(400, recognizer.energy_threshold)
                            ambient_adjusted = True
                            print("[МІКРОФОН] Слухаю (PyAudio)...")
                        audio = recognizer.listen(source, timeout=3.0)
                    if (
                        self.busy
                        or self.is_speaking
                        or VOICE_ENGINE.is_speaking
                    ):
                        ambient_adjusted = False
                        continue
                    if self.mic_running and audio:
                        speech_language = speech_locale(CONFIG.data.get("language", "uk"))
                        text = recognizer.recognize_google(audio, language=speech_language)
                        print(f"[МІКРОФОН] Почув: {text}")
                        self._queue_mic_input(text, speech_generation)
                except (sr.WaitTimeoutError, sr.UnknownValueError):
                    continue
                except Exception as e:
                    ambient_adjusted = False
                    print(f"[ПОМИЛКА МІКРОФОНА]: {e}")
                    time.sleep(2.0)
        else:
            samplerate = 16000
            block_duration = 0.2
            end_silence_blocks = max(1, math.ceil(recognizer.pause_threshold / block_duration))
            preroll_blocks = max(1, math.ceil(recognizer.non_speaking_duration / block_duration))
            energy_threshold = 400.0
            print("[МІКРОФОН] Слухаю через sounddevice... Говори!")
            while self.mic_running:
                try:
                    if self.busy or self.is_speaking or VOICE_ENGINE.is_speaking:
                        time.sleep(0.2)
                        continue

                    speech_generation = VOICE_ENGINE.speech_generation
                    audio_blocks = queue.Queue()

                    def audio_callback(indata, frames, time_info, status):
                        audio_blocks.put(indata.copy())

                    phrase_blocks = []
                    preroll = deque(maxlen=preroll_blocks)
                    speech_started = False
                    silence_blocks = 0
                    with sd.InputStream(
                        samplerate=samplerate,
                        channels=1,
                        dtype="int16",
                        blocksize=int(block_duration * samplerate),
                        callback=audio_callback,
                    ):
                        while self.mic_running and (
                            not speech_started or silence_blocks < end_silence_blocks
                        ):
                            if self.busy or self.is_speaking or VOICE_ENGINE.is_speaking:
                                break
                            try:
                                recording = audio_blocks.get(timeout=0.25)
                            except queue.Empty:
                                continue

                            volume = float(np.sqrt(np.mean(np.square(recording.astype(np.float32)))))
                            self._mic_level = min(1.0, volume / 1600.0)
                            if not speech_started:
                                preroll.append(recording)
                                if volume < energy_threshold:
                                    continue
                                speech_started = True
                                phrase_blocks.extend(preroll)
                                print(f"[МІКРОФОН] Розпізнаю (гучність {volume:.0f})...")
                            else:
                                phrase_blocks.append(recording)

                            if volume < energy_threshold:
                                silence_blocks += 1
                            else:
                                silence_blocks = 0

                    if not self.mic_running:
                        break
                    if not speech_started or self.busy or self.is_speaking or VOICE_ENGINE.is_speaking:
                        self._mic_level = 0.0
                        continue

                    pcm_data = b"".join(block.astype(np.int16, copy=False).tobytes() for block in phrase_blocks)
                    audio_data = sr.AudioData(pcm_data, samplerate, 2)
                    speech_language = speech_locale(CONFIG.data.get("language", "uk"))
                    text = recognizer.recognize_google(audio_data, language=speech_language)
                    print(f"[МІКРОФОН] Почув: {text}")
                    self._queue_mic_input(text, speech_generation)
                except sr.UnknownValueError:
                    continue
                except Exception as e:
                    self._mic_level = 0.0
                    print(f"[ПОМИЛКА МІКРОФОНА (sd)]: {e}")
                    time.sleep(2.0)
