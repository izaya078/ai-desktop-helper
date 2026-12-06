import re
import threading
import time
from PIL import Image, ImageDraw, ImageGrab, ImageTk
from config.constants import SCREEN_READ_KEYWORDS
from core.config_store import CONFIG
from core.gemini import analyze_screen_image, ask_gemini_direct
from core.intent_router import detect_local_intent, normalize_intent_text
from core.memory import CHARACTER_NEEDS, LOCAL_BRAIN, MACRO_RECORDER, ROUTINE_PLANNER, SMART_HOME
from utils.i18n import tr
from voice.tts import VOICE_ENGINE

class ConversationMixin:
    """Conversation behavior for the taskbar companion."""

    def open_chat_near_pet(self):
        center_x = int(self.x_pos) + self.sprite_size // 2
        self.input_popup.show(center_x, int(self.base_y))

    def summarize_current_screen(self, user_prompt: str = ""):
        if self.busy:
            return
        self.busy = True
        self.perched_on_window = False
        self.gesture_name = "think"
        self.last_interaction_time = time.time()
        self.thought_bubble.hide()
        self.input_popup.hide()
        self.laser_scanner.run_scan(on_complete=lambda: self._capture_and_analyze_screen(user_prompt))

    def _capture_and_analyze_screen(self, user_prompt: str = ""):
        center_x = int(self.x_pos) + self.sprite_size // 2
        try:
            screenshot = ImageGrab.grab()
        except Exception as exc:
            self.busy = False
            self.gesture_name = "idle"
            self.thought_bubble.show(f"Не вийшло зняти екран: {exc}", center_x, int(self.base_y), 10000)
            return

        self.thought_bubble.show("Сканую, що ти там наклацав...", center_x, int(self.base_y), duration_ms=None)

        def worker():
            try:
                reply = analyze_screen_image(
                    screenshot,
                    user_request=user_prompt,
                    context_note=f"[Контекст: {self.context_profile}]",
                )
            except Exception as exc:
                print(f"[Аналіз екрана] {exc}")
                reply = "Не вдалося завершити аналіз екрана."
            try:
                self.root.after(0, lambda: self._finish_ai_response(reply, duration_ms=16000))
            except Exception as exc:
                print(f"[Аналіз екрана] Не вдалося повернути результат у tkinter: {exc}")

        threading.Thread(target=worker, daemon=True).start()

    def _needs_screen_vision(self, text: str) -> bool:
        low = text.lower()
        return any(kw in low for kw in SCREEN_READ_KEYWORDS)

    def process_text_input(self, text: str):
        if self.busy:
            return
        clean_text = (text or "").strip()
        if len(clean_text) < 2:
            return
        text = clean_text
        self.thought_bubble.add_message("Ти", text)
        CHARACTER_NEEDS.interact()
        if MACRO_RECORDER.recording is not None:
            MACRO_RECORDER.add_step(text)

        normalized = normalize_intent_text(text)
        force_gemini = bool(re.match(r"^(?:ші|скажи)(?:,|\s)", normalized))
        if not force_gemini:
            intent, target = detect_local_intent(text)
            if intent:
                if intent == "system_health":
                    self._start_local_health_check()
                    return
                reply = self._handle_local_intent(text, intent, target)
                if reply:
                    self._complete_local_intent(intent, reply)
                    return

        low = text.lower().strip()
        if not force_gemini and (low.startswith("запиши макрос ") or low.startswith("record macro")):
            name = re.sub(r"^(запиши макрос|record macro)\s*", "", low).strip()
            MACRO_RECORDER.start(name or "останній")
            self._finish_ai_response("Макрос локально почато записувати.", duration_ms=5000)
            return
        if not force_gemini and low in ("зупини макрос", "stop macro"):
            MACRO_RECORDER.stop()
            self._finish_ai_response("Макрос зупинено і збережено лише на цьому пристрої.", duration_ms=5000)
            return
        if not force_gemini and (low.startswith("розумний будинок ") or low.startswith("local smart ")):
            cmd = re.sub(r"^(розумний будинок|local smart)\s*", "", low).strip()
            result = SMART_HOME.request(cmd)
            self._finish_ai_response(str(result), duration_ms=8000)
            return
        if not force_gemini and low.startswith("рутина "):
            parts = low.split()
            if len(parts) >= 4:
                try:
                    hour, minute = int(parts[-2]), int(parts[-1])
                    ROUTINE_PLANNER.add_daily(text[7:], hour, minute)
                    self._finish_ai_response("Рутину додано до локального планувальника.", duration_ms=5000)
                    return
                except ValueError:
                    pass

        if self._needs_screen_vision(text):
            self.summarize_current_screen(user_prompt=text)
            return

        self.busy = True
        self.perched_on_window = False
        self.gesture_name = "think"
        self.last_interaction_time = time.time()
        center_x = int(self.x_pos) + self.sprite_size // 2
        self.thought_bubble.show("Вмикаю мізки на повну...", center_x, int(self.base_y), duration_ms=None)

        def worker():
            try:
                reply = ask_gemini_direct(
                    text,
                    context_note=f"[Контекст: {self.context_profile}]",
                )
            except Exception as exc:
                reply = f"Ой, збій у моїх процесорах: {exc}"
            self.root.after(0, lambda: self._finish_ai_response(reply, duration_ms=14000))

        threading.Thread(target=worker, daemon=True).start()

    def _finish_ai_response(self, reply_text: str, duration_ms: int = 14000):
        reply_text = tr(reply_text)
        self.last_interaction_time = time.time()
        if LOCAL_BRAIN is not None:
            try:
                LOCAL_BRAIN.remember_action(reply_text)
            except Exception as exc:
                print(f"[Локальна пам'ять дій] {exc}")
        if any(
            term in (reply_text or "").lower()
            for term in ("збій", "ліміт", "помилка", "не вдалося", "error", "limit", "failed", "could not")
        ):
            self._alert_until = time.time() + 4
        center_x = int(self.x_pos) + self.sprite_size // 2
        self.thought_bubble.show(reply_text, center_x, int(self.base_y), duration_ms=None, record=True)

        if CONFIG.data.get("voice_enabled", True):
            self.busy = True
            try:
                VOICE_ENGINE.speak(
                    reply_text,
                    on_start=lambda: self.root.after(0, self._set_speaking, True),
                    on_end=lambda: self.root.after(0, self._on_speech_done),
                )
            except Exception as exc:
                self.busy = False
                self.is_speaking = False
                print(f"[Озвучення] Не вдалося запустити edge-tts: {exc}")
        else:
            self.busy = False

    def _on_speech_done(self):
        if VOICE_ENGINE.is_speaking:
            self.busy = True
            self.root.after(50, self._on_speech_done)
            return
        self.busy = False
        self._set_speaking(False)

    def _set_speaking(self, speaking: bool):
        self.is_speaking = speaking
        if speaking:
            self.gesture_name = "talk"
        elif self.gesture_name == "talk":
            self.gesture_name = "idle"
            self.mode_ticks_left = 450
