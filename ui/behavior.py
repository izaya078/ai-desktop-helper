from datetime import datetime, timedelta
import math
import random
import time
from config.constants import ALL_ANIMATIONS, CONTEXT_PROFILES, DRAG_DROP_QUOTES, DRAG_GRAB_QUOTES, WINDOW_PROFILE_REPLIES
from core.config_store import CONFIG
from core.context import get_foreground_window_info
from core.memory import CHARACTER_NEEDS, LOCAL_BRAIN
from utils.i18n import tr
from voice.tts import VOICE_ENGINE

class BehaviorMixin:
    """Behavior behavior for the taskbar companion."""

    def toggle_drone_companion(self):
        cur = not bool(CONFIG.data.get("drone_enabled", False))
        CONFIG.data["drone_enabled"] = cur
        CONFIG.save()
        self._invalidate_sprite_cache()
        center_x = int(self.x_pos) + self.sprite_size // 2
        if CONFIG.data.get("language") == "en":
            msg = "🛸 Companion drone activated!" if cur else "🛸 The drone has returned."
        else:
            msg = "🛸 Міні-дрон розвідник активований!" if cur else "🛸 Дрон повернувся на базу."
        self.thought_bubble.show(msg, center_x, int(self.base_y), 3500)

    def on_mouse_hover_pet(self, event):
        if self.drag_data["dragging"]:
            return
        center_x = int(self.x_pos) + self.sprite_size // 2
        self.hud_popup.show_near(center_x, int(self.base_y))

        if 15 <= event.y <= 44 and 30 <= event.x <= 80:
            now = time.time()
            if now - self._last_head_pet_ts > 4.0 and not self.busy and not self.is_speaking:
                self._last_head_pet_ts = now
                self.gesture_name = "petted"
                self.mode_ticks_left = 120
                self.jump_ticks = 7

    def _set_context_profile(self, profile: str, context: dict):
        old_profile = self.context_profile
        previous = self.active_context
        self.active_context = context
        self.context_profile = profile
        self.thought_bubble.set_context_profile(profile)
        if profile == "FOCUS":
            self.perched_on_window = False
            self.perched_hwnd = 0
            if old_profile != "FOCUS" and not self.busy and not self.is_speaking:
                self.gesture_name = "idle"
                self.mode_ticks_left = 100000
        elif old_profile == "FOCUS":
            self.mode_ticks_left = 0
        if (
            CONTEXT_PROFILES.get(old_profile, {}).get("quiet", False)
            and not CONTEXT_PROFILES.get(profile, {}).get("quiet", False)
            and self._deferred_notifications
        ):
            self._schedule_deferred_notification(500)
        if LOCAL_BRAIN is not None:
            try:
                if (
                    previous.get("process") != context.get("process")
                    or previous.get("title") != context.get("title")
                ):
                    LOCAL_BRAIN.remember_context(
                        profile,
                        context.get("process", ""),
                        context.get("title", ""),
                    )
            except Exception as exc:
                print(f"[Локальна пам'ять контексту] {exc}")

        if profile != old_profile:
            self._announce_window_profile(profile)

    def _announce_window_profile(self, profile: str):
        if (
            profile not in WINDOW_PROFILE_REPLIES
            or CONTEXT_PROFILES.get(profile, {}).get("quiet", False)
            or time.monotonic() - self._last_profile_reply_at < 30
        ):
            return

        reply = tr(random.choice(WINDOW_PROFILE_REPLIES[profile])).format(user=self._u())
        center_x = int(self.x_pos) + self.sprite_size // 2
        try:
            self.thought_bubble.show(
                reply,
                center_x,
                int(self.base_y),
                record=True,
            )
        except Exception as exc:
            print(f"[Репліка профілю {profile}] Не вдалося показати репліку: {exc}")
            return

        self._last_profile_reply_at = time.monotonic()
        if LOCAL_BRAIN is not None:
            try:
                LOCAL_BRAIN.remember_action(reply)
            except Exception as exc:
                print(f"[Локальна пам'ять репліки профілю] {exc}")

        if not CONFIG.data.get("voice_enabled", True):
            return

        was_busy = self.busy
        if not was_busy:
            self.busy = True
        try:
            VOICE_ENGINE.speak(
                reply,
                on_start=lambda: self.root.after(0, self._set_speaking, True),
                on_end=lambda: self.root.after(
                    0, self._finish_profile_speech, was_busy
                ),
            )
        except Exception as exc:
            if not was_busy:
                self.busy = False
            self.is_speaking = False
            print(f"[Озвучення репліки профілю] {exc}")

    def _finish_profile_speech(self, was_busy: bool):
        if VOICE_ENGINE.is_speaking:
            self.root.after(50, self._finish_profile_speech, was_busy)
            return
        self._set_speaking(False)
        if not was_busy:
            self.busy = False

    def perch_on_window_rect(self, hwnd: int, left: int, top: int, right: int):
        target_x = random.randint(left + 35, max(left + 40, right - self.sprite_size - 35))
        target_x = max(12, min(self.screen_w - self.sprite_size - 12, target_x))
        target_y = max(0, top - 76)
        self.x_pos = float(target_x)
        self.base_y = float(target_y)
        self.perched_on_window = True
        self.perched_hwnd = hwnd
        self.gesture_name = "sit"
        self.jump_ticks = 12
        self.mode_ticks_left = random.randint(520, 920)

    def jump_to_active_window(self) -> bool:
        win_info = get_foreground_window_info(self._own_hwnds())
        if not win_info:
            return False
        hwnd, left, top, right, _, _ = win_info
        self.last_seen_fg_hwnd = hwnd
        self.perch_on_window_rect(hwnd, left, top, right)
        return True

    def _smart_startup_greeting(self):
        if CONTEXT_PROFILES.get(self.context_profile, {}).get("quiet", False):
            return
        hour = datetime.now().hour
        u = self._u()
        pname = self._p_name()

        if 5 <= hour < 11:
            self.gesture_name = "coffee"
            self.mode_ticks_left = 540
            time_msg = (
                f"Good morning, {u}! {pname} is here and ready."
                if CONFIG.data.get("language") == "en"
                else f"Доброго ранку, {u}! {pname} на зв'язку, кава вже гаряча."
            )
        elif 11 <= hour < 18:
            self.gesture_name = "wave"
            self.mode_ticks_left = 360
            time_msg = (
                f"Hello, {u}! {pname} is ready at your desktop."
                if CONFIG.data.get("language") == "en"
                else f"Привіт, {u}! {pname} на посту, панель асистента активована."
            )
        elif 18 <= hour < 23:
            self.gesture_name = "laptop"
            self.mode_ticks_left = 540
            time_msg = (
                f"Good evening, {u}! Ready when you are."
                if CONFIG.data.get("language") == "en"
                else f"Вечір добрий, {u}! Продовжуємо вечірню зміну."
            )
        else:
            self.gesture_name = "sleep"
            self.mode_ticks_left = 540
            time_msg = (
                f"It's late, {u}. Remember to get some rest."
                if CONFIG.data.get("language") == "en"
                else f"Ого, {u}, вже глибока ніч... Не засиджуйся до ранку!"
            )

        center_x = int(self.x_pos) + self.sprite_size // 2
        self.thought_bubble.show(time_msg, center_x, int(self.base_y), duration_ms=7500)

    def toggle_guard_mode(self):
        self.guard_mode = not self.guard_mode
        center_x = int(self.x_pos) + self.sprite_size // 2
        if self.guard_mode:
            self.guard_last_cursor = (self.root.winfo_pointerx(), self.root.winfo_pointery())
            self.gesture_name = "binoculars"
            self.mode_ticks_left = 9999
            self.thought_bubble.show(
                (
                    f"🛡️ Guard mode is on, {self._u()}! I'll alert you if someone moves the mouse."
                    if CONFIG.data.get("language") == "en"
                    else f"🛡️ Режим охоронця увімкнено, {self._u()}! Якщо хтось торкнеться мишки — підніму тривогу!"
                ),
                center_x,
                int(self.base_y),
                duration_ms=4500,
            )
        else:
            self.gesture_name = "idle"
            self.thought_bubble.show("🛡️ Режим охоронця вимкнено.", center_x, int(self.base_y), 3000)

    def start_drag(self, event):
        self.drag_data["dragging"] = True
        self.drag_data["moved"] = False
        self.drag_data["offset_x"] = event.x_root - self.x_pos
        self.drag_data["offset_y"] = event.y_root - self.base_y
        self.perched_on_window = False
        self.physics_airborne = False
        self.vx = 0.0
        self.vy = 0.0
        self.last_drag_x = self.x_pos
        self.last_drag_y = self.base_y
        self.drag_tilt = 0.0
        if not self.busy and not self.is_speaking:
            self.gesture_name = "drag"

    def do_drag(self, event):
        if self.drag_data["dragging"]:
            new_x = event.x_root - self.drag_data["offset_x"]
            new_y = event.y_root - self.drag_data["offset_y"]
            new_x = max(10.0, min(float(self.screen_w - self.sprite_size - 10), new_x))
            new_y = max(10.0, min(float(self.screen_h - self.sprite_size - 10), new_y))

            dx = new_x - self.last_drag_x
            dy = new_y - self.last_drag_y
            self.vx = self.vx * 0.45 + dx * 0.55
            self.vy = self.vy * 0.45 + dy * 0.55
            self.last_drag_x = new_x
            self.last_drag_y = new_y

            if not self.drag_data["moved"] and (abs(new_x - self.x_pos) > 3 or abs(new_y - self.base_y) > 3):
                self.drag_data["moved"] = True
                if not self.busy and not self.is_speaking:
                    center_x = int(new_x) + self.sprite_size // 2
                    q = tr(random.choice(DRAG_GRAB_QUOTES)).format(user=self._u())
                    self.thought_bubble.show(q, center_x, int(new_y), duration_ms=4000)

            target_tilt = max(-26.0, min(26.0, -dx * 1.5))
            self.drag_tilt = self.drag_tilt * 0.6 + target_tilt * 0.4

            self.x_pos = new_x
            self.base_y = new_y
            self.last_interaction_time = time.time()
            self.root.geometry(f"{self.sprite_size}x{self.sprite_size}+{int(self.x_pos)}+{int(self.base_y)}")
            self.thought_bubble.update_position(int(self.x_pos) + self.sprite_size // 2, int(self.base_y))

    def stop_drag(self, event):
        was_moved = self.drag_data.get("moved", False)
        self.drag_data["dragging"] = False
        self.drag_data["moved"] = False

        if not was_moved:
            self.drag_tilt = 0.0
            if not self.busy and not self.is_speaking and self.gesture_name == "drag":
                self.gesture_name = "idle"
                self.mode_ticks_left = 450
            self.thought_bubble.toggle()
            return

        if was_moved and CONFIG.data.get("physics_throw_enabled", True):
            # Якщо кинули з розгоном — запускаємо живий політ і гравітацію
            self.vx = max(-24.0, min(24.0, self.vx * 1.15))
            self.vy = max(-22.0, min(18.0, self.vy * 1.15))
            if abs(self.vx) > 2.2 or abs(self.vy) > 2.2 or self.base_y < self.target_base_y - 12:
                self.physics_airborne = True
                if not self.busy and not self.is_speaking:
                    self.gesture_name = "drag"
                return

        self.drag_tilt = 0.0
        if not self.busy and not self.is_speaking:
            self.gesture_name = "idle"
            self.mode_ticks_left = 450
            if was_moved:
                self.jump_ticks = 9
                center_x = int(self.x_pos) + self.sprite_size // 2
                q = tr(random.choice(DRAG_DROP_QUOTES)).format(user=self._u())
                self.thought_bubble.show(q, center_x, int(self.base_y), duration_ms=3200)

    def check_auto_return(self):
        if (
            not self.drag_data["dragging"]
            and not self.physics_airborne
            and not self.busy
            and not self.is_speaking
            and not self.perched_on_window
        ):
            if time.time() - self.last_interaction_time > self.auto_return_delay:
                if abs(self.base_y - self.target_base_y) > 2.0:
                    dy = self.target_base_y - self.base_y
                    self.base_y += dy * 0.08
        self.root.after(100, self.check_auto_return)

    def force_animation(self, anim_key: str):
        if anim_key == "sit":
            if not self.jump_to_active_window():
                self.perched_on_window = False
                self.gesture_name = "sit"
                self.mode_ticks_left = 600
            return
        self.perched_on_window = False
        self.base_y = self.target_base_y
        self.gesture_name = anim_key
        self.mode_ticks_left = 650

    def background_behavior_loop(self):
        now = time.perf_counter()
        elapsed = min(max(now - self._last_behavior_time, 0.0), 3.0)
        self._last_behavior_time = now
        self.refresh_screen_bounds()

        if self.mode_ticks_left > 0 and not self.drag_data["dragging"] and not self.physics_airborne:
            self.mode_ticks_left = max(0.0, self.mode_ticks_left - elapsed / 0.035)
        elif not self.busy and not self.drag_data["dragging"] and not self.physics_airborne:
            self.pick_next_behavior()

        self.root.after(1800, self.background_behavior_loop)

    def pick_next_behavior(self):
        """Рідкісні інтелектуальні переходи: спочатку реакція на стан і потреби персонажа."""
        if self.context_profile == "FOCUS":
            self.gesture_name = "idle"
            self.mode_ticks_left = 100000
            return
        if self._is_sleeping:
            self.gesture_name = "sleep"
            self.mode_ticks_left = 100000
            return
        if self.is_speaking:
            self.gesture_name = "talk"
            self.mode_ticks_left = 40
            return
        if self.busy:
            self.gesture_name = "think"
            self.mode_ticks_left = 40
            return

        lowest = CHARACTER_NEEDS.lowest_need()
        need_gestures = {"energy": "sleep", "focus": "read", "social": "phone", "mood": "meditate"}
        if CHARACTER_NEEDS.needs[lowest] < 35:
            self.gesture_name = need_gestures[lowest]
            self.mode_ticks_left = random.randint(900, 1500)
            if lowest == "energy":
                CHARACTER_NEEDS.rest()
            return

        if CONFIG.data.get("window_perch_enabled", True) and not self.perched_on_window and random.random() < 0.25:
            context = self.active_context
            if self._active_window_available and context.get("hwnd"):
                self.perch_on_window_rect(
                    context["hwnd"], context["left"], context["top"], context["right"]
                )
                return

        if self.perched_on_window:
            self.perched_on_window = False
            self.perched_hwnd = 0
            self.base_y = self.target_base_y
            self.jump_ticks = 12

        if CONFIG.data.get("media_react_enabled", True) and random.random() < 0.35:
            if self._media_playing:
                self.gesture_name = random.choice(["music", "dance"])
                self.mode_ticks_left = random.randint(520, 900)
                self.jump_ticks = 8
                return

        pool = [a for a, _ in ALL_ANIMATIONS if a != "sit"]
        if not CONFIG.data.get("walk_enabled", True):
            pool = [a for a in pool if a != "walk"]
        if (
            self.thought_bubble.win.state() == "normal"
            and not self.thought_bubble.collapsed
        ):
            pool = [animation for animation in pool if animation != "walk"]

        self.gesture_name = random.choice(pool)
        self.jump_ticks = 8  # М'який підскок при зміні заняття
        if self.gesture_name == "walk":
            self.direction = random.choice([-1, 1])
            self.mode_ticks_left = random.randint(900, 1500)
        else:
            # Інтелектуальна зміна рідко: 35–75 секунд без зайвої міткації.
            self.mode_ticks_left = random.randint(1000, 2200)

    def animate_loop(self):
        if self._animation_running:
            if not self._animation_job_pending:
                self._animation_job_pending = True
                self.root.after(16, self.animate_loop)
            return

        self._animation_running = True
        self._animation_job_pending = False
        tick_started = time.perf_counter()
        try:
            now = tick_started
            elapsed = min(max(now - self._last_animation_time, 0.0), 0.15)
            self._last_animation_time = now
            frame_scale = elapsed / 0.035
            self.step += frame_scale
            wall_now = time.time()
            pointer = (self.root.winfo_pointerx(), self.root.winfo_pointery())
            if self._last_pointer_position is None:
                self._last_pointer_position = pointer
            elif pointer != self._last_pointer_position:
                self._last_pointer_position = pointer
                self._last_mouse_activity = wall_now
                if self._is_sleeping:
                    self._is_sleeping = False
                    self.gesture_name = "idle"
                    self.mode_ticks_left = 480
            inactive_for = wall_now - max(
                self.last_interaction_time, self._last_mouse_activity
            )
            if (
                inactive_for >= 240
                and not self.busy
                and not self.is_speaking
                and not self.drag_data["dragging"]
                and not self.physics_airborne
            ):
                self._is_sleeping = True
                self.gesture_name = "sleep"
                self.mode_ticks_left = 100000

            # Жива фізика польоту, гравітації та відскоків після кидка
            if self.physics_airborne and not self.drag_data["dragging"]:
                self.vy += 1.05 * frame_scale
                self.x_pos += self.vx * frame_scale
                self.base_y += self.vy * frame_scale
                self.drag_tilt += self.vx * 1.6 * frame_scale

                if self.x_pos <= 10.0:
                    self.x_pos = 10.0
                    self.vx = abs(self.vx) * 0.65
                elif self.x_pos >= self.screen_w - self.sprite_size - 10.0:
                    self.x_pos = float(self.screen_w - self.sprite_size - 10.0)
                    self.vx = -abs(self.vx) * 0.65

                if self.base_y <= 10.0:
                    self.base_y = 10.0
                    self.vy = abs(self.vy) * 0.5

                if self.base_y >= self.target_base_y:
                    self.base_y = self.target_base_y
                    if abs(self.vy) > 4.5:
                        self.vy = -self.vy * 0.42
                        self.vx *= 0.72
                    else:
                        self.physics_airborne = False
                        self.vx = 0.0
                        self.vy = 0.0
                        self.drag_tilt = 0.0
                        self.jump_ticks = 10
                        if not self.busy and not self.is_speaking:
                            self.gesture_name = "idle"
                            self.mode_ticks_left = 480
                        center_x = int(self.x_pos) + self.sprite_size // 2
                        if not CONTEXT_PROFILES.get(self.context_profile, {}).get("quiet", False):
                            q = random.choice(DRAG_DROP_QUOTES).format(user=self._u())
                            self.thought_bubble.show(q, center_x, int(self.base_y), duration_ms=3000)

            elif self.gesture_name == "walk" and not self.drag_data["dragging"] and not self.perched_on_window:
                self.x_pos += self.direction * 2.1 * frame_scale
                if self.x_pos <= 20:
                    self.x_pos = 20
                    self.direction = 1
                elif self.x_pos >= self.screen_w - self.sprite_size - 20:
                    self.x_pos = self.screen_w - self.sprite_size - 20
                    self.direction = -1

            if self.drag_data["dragging"]:
                self.drag_tilt *= 0.85 ** frame_scale
            elif not self.physics_airborne:
                self.drag_tilt = 0.0

            if (
                self.context_profile == "FOCUS"
                and not self.busy
                and not self.is_speaking
                and not self.drag_data["dragging"]
                and not self.physics_airborne
            ):
                focus_x = max(8, self.screen_w - self.sprite_size - 12)
                self.x_pos += (focus_x - self.x_pos) * min(1.0, 0.035 * frame_scale)

            if self.jump_ticks > 0:
                self.jump_ticks = max(0.0, self.jump_ticks - frame_scale)
                phase = 1.0 - abs((self.jump_ticks - 6.5) / 6.5)
                self.jump_y = -11.0 * max(0.0, phase)
            else:
                self.jump_y = 0.0

            if self._is_sleeping:
                render_gesture = "sleep"
                activity_state = "sleep"
            elif self.is_speaking:
                render_gesture = "talk"
                activity_state = "speaking"
            elif self.busy:
                render_gesture = "think"
                activity_state = "thinking"
            elif wall_now < self._alert_until:
                render_gesture = "flashlight"
                activity_state = "alert"
            elif (
                self.context_profile != "FOCUS"
                and self.mic_running
                and self._mic_level > 0.04
            ):
                render_gesture = "listening"
                activity_state = "listening"
            elif wall_now < self._happy_until and self.context_profile != "FOCUS":
                render_gesture = "excited"
                activity_state = "happy"
            elif self.context_profile == "FOCUS":
                render_gesture = "idle"
                activity_state = "idle"
            elif self.context_profile in ("CODE", "SEC") and self.gesture_name == "idle":
                render_gesture = "think"
                activity_state = "idle"
            else:
                render_gesture = self.gesture_name
                activity_state = "idle" if self.gesture_name == "idle" else "active"
            self.activity_state = activity_state

            visual_jump_y = self.jump_y
            sprite_offset_x = max(-3.0, min(3.0, self.drag_tilt * 0.12))
            if render_gesture in ("idle", "listening") and not self._is_sleeping:
                pointer_x, pointer_y = pointer
                pet_center_x = int(self.x_pos) + self.sprite_size // 2
                pet_center_y = int(self.base_y) + self.sprite_size // 2
                near_cursor = (
                    abs(pointer_x - pet_center_x) < 150
                    and abs(pointer_y - pet_center_y) < 130
                )
                if near_cursor:
                    visual_jump_y -= 2.2
                    sprite_offset_x = 2 if pointer_x >= pet_center_x else -2
                elif render_gesture == "idle":
                    visual_jump_y -= 0.6 * math.sin(self.step * 0.08)

            photo = self.get_photo(int(self.step), render_gesture)
            if photo is not None:
                if self._sprite_item is None:
                    self._sprite_item = self.canvas.create_image(
                        self.sprite_size // 2, self.sprite_size // 2, image=photo
                    )
                    self.canvas.tag_raise(self._sleep_label_item)
                    self._displayed_photo = photo
                elif photo is not self._displayed_photo:
                    self.canvas.itemconfig(self._sprite_item, image=photo)
                    self._displayed_photo = photo

            if self._sprite_item is not None:
                self.canvas.coords(
                    self._sprite_item,
                    self.sprite_size // 2 + sprite_offset_x,
                    self.sprite_size // 2 + visual_jump_y,
                )
            if self._is_sleeping != self._sleep_label_visible:
                self.canvas.itemconfigure(
                    self._sleep_label_item,
                    state="normal" if self._is_sleeping else "hidden",
                )
                self._sleep_label_visible = self._is_sleeping

            screen_x = int(self.x_pos)
            screen_y = int(self.base_y)
            if str(self.root.state()) != "normal":
                self.root.deiconify()
            if self._window_position != (screen_x, screen_y):
                self.root.geometry(f"{self.sprite_size}x{self.sprite_size}+{screen_x}+{screen_y}")
                self._window_position = (screen_x, screen_y)
        except Exception as exc:
            print(f"[Анімація] {exc}")
        finally:
            self._animation_running = False
            try:
                if not self._animation_job_pending:
                    elapsed_ms = (time.perf_counter() - tick_started) * 1000
                    delay_ms = max(1, int(16 - elapsed_ms))
                    self._animation_job_pending = True
                    self.root.after(delay_ms, self.animate_loop)
            except Exception as exc:
                print(f"[Анімація] Не вдалося запланувати наступний цикл: {exc}")
