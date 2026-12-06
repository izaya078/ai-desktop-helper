import ctypes
import hashlib
import queue
import random
import threading
import time
from PIL import Image, ImageDraw, ImageGrab, ImageTk
from config.constants import CONTEXT_PROFILES, REMINDER_INTROS
from core.config_store import CONFIG, REMINDERS
from core.context import classify_context_profile, get_foreground_window_context, get_windows_battery_info, get_windows_ram_info, is_media_playing_windows
from core.memory import CHARACTER_NEEDS, ROUTINE_PLANNER, mask_sensitive_data
from utils.i18n import tr

class MonitoringMixin:
    """Monitoring behavior for the taskbar companion."""

    def check_character_needs_loop(self):
        now = time.time()
        elapsed = max(1.0, now - CHARACTER_NEEDS.last_update)
        CHARACTER_NEEDS.last_update = now
        CHARACTER_NEEDS.tick(elapsed)
        lowest = CHARACTER_NEEDS.lowest_need()
        if CHARACTER_NEEDS.needs[lowest] < 24 and not self.busy:
            gestures = {"energy": "sleep", "focus": "coffee", "social": "wave", "mood": "meditate"}
            self.gesture_name = gestures.get(lowest, "idle")
            self.mode_ticks_left = random.randint(520, 760)
        CHARACTER_NEEDS.save()
        self.root.after(60 * 1000, self.check_character_needs_loop)

    def check_routines_loop(self):
        due = ROUTINE_PLANNER.due()
        if due and not self.busy:
            task = "; ".join(due)
            self.gesture_name = "salute"
            self.mode_ticks_left = 420
            routine_label = "Routine plan: " if CONFIG.data.get("language") == "en" else "План рутини: "
            self.trigger_reminder_now(routine_label + task)
        self.root.after(30 * 1000, self.check_routines_loop)

    def check_low_frequency_screen_loop(self):
        now = time.time()
        if now - self._screen_monitor_last >= 15 * 60 and not self._screen_monitor_running:
            self._screen_monitor_last = now
            self._screen_monitor_running = True
            threading.Thread(
                target=self._capture_screen_fingerprint,
                name="Screen-Monitor",
                daemon=True,
            ).start()
            self.root.after(100, self._poll_screen_monitor_result)
        self.root.after(60 * 1000, self.check_low_frequency_screen_loop)

    def _capture_screen_fingerprint(self):
        try:
            screenshot = ImageGrab.grab()
            small = screenshot.resize((160, 90), Image.Resampling.BILINEAR).convert("RGB")
            self._screen_monitor_queue.put(hashlib.sha256(small.tobytes()).hexdigest())
        except Exception as exc:
            self._screen_monitor_queue.put(exc)

    def _poll_screen_monitor_result(self):
        try:
            result = self._screen_monitor_queue.get_nowait()
        except queue.Empty:
            self.root.after(100, self._poll_screen_monitor_result)
            return

        self._screen_monitor_running = False
        if isinstance(result, Exception):
            print(f"[Моніторинг екрана] {result}")
        elif result != self._screen_monitor_hash:
            self._screen_monitor_hash = result
            # Низькочастотний моніторинг лише створює локальний відбиток екрану.
            self.gesture_name = "binoculars"
            self.mode_ticks_left = 420
            CHARACTER_NEEDS.needs["focus"] = max(0.0, CHARACTER_NEEDS.needs["focus"] - 1)

    def watch_clipboard_history_loop(self):
        try:
            clip = self.root.clipboard_get().strip()
            if clip and clip != self._last_clip_seen and len(clip) <= 1000:
                self._last_clip_seen = clip
                safe_clip = mask_sensitive_data(clip)
                if safe_clip in self.clipboard_history:
                    self.clipboard_history.remove(safe_clip)
                self.clipboard_history.insert(0, safe_clip)
                self.clipboard_history = self.clipboard_history[:5]
        except Exception:
            pass
        self.root.after(1800, self.watch_clipboard_history_loop)

    def show_clipboard_history_popup(self):
        center_x = int(self.x_pos) + self.sprite_size // 2
        if not self.clipboard_history:
            self.thought_bubble.show("Історія буфера обміну поки порожня.", center_x, int(self.base_y), 4000)
            return
        lines = ["📑 Останні копіювання (1-й елемент повернуто в буфер):"]
        for i, item in enumerate(self.clipboard_history, 1):
            short = item.replace("\n", " ")[:48] + ("..." if len(item) > 48 else "")
            lines.append(f"{i}. {short}")
        self.root.clipboard_clear()
        self.root.clipboard_append(self.clipboard_history[0])
        self.thought_bubble.show("\n".join(lines), center_x, int(self.base_y), duration_ms=9500)

    def watch_active_window_loop(self):
        try:
            try:
                context, media_playing = self._window_context_queue.get_nowait()
            except queue.Empty:
                context = media_playing = None
            else:
                self._window_context_check_running = False
                self._media_playing = media_playing
                if context:
                    self._active_window_available = True
                    profile = classify_context_profile(
                        context["process"], context["title"], context["fullscreen"]
                    )
                    self._set_context_profile(profile, context)
                    if (
                        CONFIG.data.get("window_perch_enabled", True)
                        and not self.drag_data["dragging"]
                        and not self.physics_airborne
                        and not self.busy
                        and not self.is_speaking
                        and not self.football_game.active
                    ):
                        hwnd = context["hwnd"]
                        left, top, right = context["left"], context["top"], context["right"]
                        if hwnd != self.last_seen_fg_hwnd:
                            self.last_seen_fg_hwnd = hwnd
                            self.perch_on_window_rect(hwnd, left, top, right)
                        elif self.perched_on_window and hwnd == self.perched_hwnd:
                            self.base_y = float(max(0, top - 76))
                            self.x_pos = max(
                                float(left + 16),
                                min(float(right - self.sprite_size - 16), self.x_pos),
                            )
                else:
                    self._active_window_available = False
                    if self.perched_on_window:
                        self.perched_on_window = False
                        self.perched_hwnd = 0
                        self.base_y = self.target_base_y

            if not self._window_context_check_running:
                own_hwnds = self._own_hwnds()
                self._window_context_check_running = True
                threading.Thread(
                    target=self._read_window_context,
                    args=(own_hwnds,),
                    name="Window-Context-Monitor",
                    daemon=True,
                ).start()
        except Exception as exc:
            print(f"[Моніторинг вікна] {exc}")
        self.root.after(1500, self.watch_active_window_loop)

    def _read_window_context(self, own_hwnds):
        try:
            context = get_foreground_window_context(own_hwnds)
            media_playing = is_media_playing_windows()
            self._window_context_queue.put((context, media_playing))
        except Exception as exc:
            print(f"[Моніторинг вікна] {exc}")
            self._window_context_queue.put((None, False))

    def check_football_matches(self):
        self.process_text_input(
            (
                "Briefly list today's or upcoming Real Madrid, Barcelona, or major Premier League matches. Include the date and Kyiv time."
                if CONFIG.data.get("language") == "en"
                else "Коротко і по суті: які найближчі або сьогоднішні матчі Реал Мадрид, Барселони або топ-матчі АПЛ? Вкажи дату та час за Києвом."
            )
        )

    def check_system_health_loop(self):
        quiet_mode = CONTEXT_PROFILES.get(self.context_profile, {}).get("quiet", False)
        if self.guard_mode and not quiet_mode:
            cur = (self.root.winfo_pointerx(), self.root.winfo_pointery())
            if abs(cur[0] - self.guard_last_cursor[0]) > 25 or abs(cur[1] - self.guard_last_cursor[1]) > 25:
                self.guard_mode = False
                self.gesture_name = "flashlight"
                alert = (
                    "ALERT! Someone moved the mouse while you were away."
                    if CONFIG.data.get("language") == "en"
                    else "ТРИВОГА! Хтось рухав мишкою біля твого ноутбука, поки тебе не було!"
                )
                self.trigger_reminder_now(alert)

        if (
            not quiet_mode
            and not self.busy
            and not self.is_speaking
            and not self._system_health_check_running
            and (
                CONFIG.data.get("battery_alert_enabled", True)
                or CONFIG.data.get("ram_alert_enabled", True)
            )
        ):
            check_battery = CONFIG.data.get("battery_alert_enabled", True)
            check_ram = CONFIG.data.get("ram_alert_enabled", True)
            self._system_health_check_running = True
            threading.Thread(
                target=self._read_system_health,
                args=(check_battery, check_ram),
                name="System-Health-Monitor",
                daemon=True,
            ).start()
            self.root.after(100, self._poll_system_health_result)
        self.root.after(2000, self.check_system_health_loop)

    def _read_system_health(self, check_battery, check_ram):
        try:
            battery = get_windows_battery_info() if check_battery else None
            ram = get_windows_ram_info() if check_ram else None
            self._system_health_queue.put((battery, ram, None))
        except Exception as exc:
            self._system_health_queue.put((None, None, exc))

    def _poll_system_health_result(self):
        try:
            battery, ram, error = self._system_health_queue.get_nowait()
        except queue.Empty:
            self.root.after(100, self._poll_system_health_result)
            return

        self._system_health_check_running = False
        if error is not None:
            print(f"[Моніторинг системи] {error}")
            return
        if (
            self.busy
            or self.is_speaking
            or CONTEXT_PROFILES.get(self.context_profile, {}).get("quiet", False)
        ):
            return

        if battery is not None:
            bat_pct, plugged = battery
            if not plugged and bat_pct <= 20 and time.time() - self._last_bat_warn_ts > 600:
                self._last_bat_warn_ts = time.time()
                self.gesture_name = "flashlight"
                battery_alert = (
                    f"Battery is down to {bat_pct}%. Connect the charger."
                    if CONFIG.data.get("language") == "en"
                    else f"Заряд батареї впав до {bat_pct}%! Підключи зарядний пристрій до ноутбука!"
                )
                self.trigger_reminder_now(battery_alert)

        if ram is not None:
            pct, used_gb, total_gb = ram
            if pct >= 88 and time.time() - self._last_ram_warn_ts > 600:
                self._last_ram_warn_ts = time.time()
                ram_alert = (
                    f"RAM use is {pct}% ({used_gb}/{total_gb} GB). Close unused apps or tabs."
                    if CONFIG.data.get("language") == "en"
                    else f"Оперативка забита на {pct}% ({used_gb}/{total_gb} ГБ). Закрий зайві вкладки!"
                )
                self.trigger_reminder_now(ram_alert)

    def check_reminders_loop(self):
        now = time.time()
        changed = False
        for item in REMINDERS.items:
            if item.get("done"):
                continue
            trig = float(item.get("trigger_ts", 0))
            if trig > 0 and now >= trig:
                task_text = item.get("text", "")
                rep = int(item.get("repeat_sec", 0))
                if rep > 0:
                    item["trigger_ts"] = now + rep
                else:
                    item["done"] = True
                changed = True
                self.trigger_reminder_now(task_text)
                break
        if changed:
            REMINDERS.save()
        self.root.after(3000, self.check_reminders_loop)

    def trigger_reminder_now(self, task_text: str):
        if CONTEXT_PROFILES.get(self.context_profile, {}).get("quiet", False):
            self._deferred_notifications.append(task_text)
            return
        cooldown = 60 - (time.time() - self._last_background_reaction)
        if cooldown > 0:
            self._deferred_notifications.append(task_text)
            self._schedule_deferred_notification(int(cooldown * 1000))
            return
        self._last_background_reaction = time.time()
        intro = tr(random.choice(REMINDER_INTROS)).format(user=self._u())
        msg = f"{intro} {task_text}"
        self.perched_on_window = False
        self.jump_ticks = 14
        self.gesture_name = "wave"
        self.mode_ticks_left = 360
        self._finish_ai_response(msg, duration_ms=14000)

    def _schedule_deferred_notification(self, delay_ms: int):
        if self._notification_job_pending or not self._deferred_notifications:
            return
        self._notification_job_pending = True
        self.root.after(max(100, delay_ms), self._deliver_deferred_notification)

    def _deliver_deferred_notification(self):
        self._notification_job_pending = False
        if (
            not self._deferred_notifications
            or CONTEXT_PROFILES.get(self.context_profile, {}).get("quiet", False)
        ):
            return
        self.trigger_reminder_now(self._deferred_notifications.popleft())

    def refresh_screen_bounds(self):
        w = max(640, self.root.winfo_screenwidth())
        h = max(480, self.root.winfo_screenheight())
        try:
            class RECT(ctypes.Structure):
                _fields_ = [
                    ("left", ctypes.c_long),
                    ("top", ctypes.c_long),
                    ("right", ctypes.c_long),
                    ("bottom", ctypes.c_long),
                ]

            rect = RECT()
            if ctypes.windll.user32.SystemParametersInfoW(48, 0, ctypes.byref(rect), 0):
                work_w = rect.right - rect.left
                work_bottom = rect.bottom
                w = max(w, work_w) if work_w > 300 else w
                self.target_base_y = (
                    float(max(0, work_bottom - self.sprite_size - 4))
                    if work_bottom > 200
                    else float(max(0, h - self.sprite_size - 44))
                )
            else:
                self.target_base_y = float(max(0, h - self.sprite_size - 44))
        except Exception:
            self.target_base_y = float(max(0, h - self.sprite_size - 44))

        self.screen_w = w
        self.screen_h = h
        if not hasattr(self, "base_y"):
            self.base_y = self.target_base_y
