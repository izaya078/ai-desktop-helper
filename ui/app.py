from collections import OrderedDict, deque
import queue
import threading
import time
import tkinter as tk
from core.config_store import CONFIG
from ui.actions import LocalActionsMixin
from ui.behavior import BehaviorMixin
from ui.conversation import ConversationMixin
from ui.game import FootballMiniGame
from ui.monitoring import MonitoringMixin
from ui.popups import HoverHudPopup, IOSActionSheetMenu, IOSChatCapsulePopup, LaserScanOverlay, ThoughtBubble
from ui.settings import SettingsWindow
from ui.sprites import SpriteMixin
from voice.stt import SpeechRecognitionMixin
from voice.tts import VOICE_ENGINE
from utils.i18n import tr

class TaskbarHelperApp(SpeechRecognitionMixin, ConversationMixin, LocalActionsMixin, MonitoringMixin, BehaviorMixin, SpriteMixin):
    """Initialize the taskbar companion and compose its feature mixins."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(tr("Taskbar Helper"))
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)

        key_color = "#010203"
        self.root.configure(bg=key_color)
        self.root.attributes("-transparentcolor", key_color)

        self.sprite_size = 116
        self.refresh_screen_bounds()

        self.x_pos = float(self.screen_w // 2)
        self.base_y = float(self.screen_h - self.sprite_size - 40)
        self.direction = 1
        self.step = 0
        self._last_animation_time = time.perf_counter()
        self._last_behavior_time = self._last_animation_time
        self._window_position = None
        self._animation_running = False
        self._animation_job_pending = False

        # Довгі цикли поведінки (450..950 тиків = 16..35 секунд на одну дію)
        self.gesture_name = "idle"
        self.mode_ticks_left = 480
        self.perched_on_window = False
        self.perched_hwnd = 0
        self.last_seen_fg_hwnd = 0
        # Жива фізика кидання та гравітації
        self.vx = 0.0
        self.vy = 0.0
        self.physics_airborne = False
        self.last_drag_x = self.x_pos
        self.last_drag_y = self.base_y

        # Історія буфера обміну (останні 5 копіювань)
        self.clipboard_history = []
        self._last_clip_seen = ""
        self._screen_monitor_last = 0.0
        self._screen_monitor_hash = ""
        self._screen_monitor_queue = queue.Queue()
        self._screen_monitor_running = False
        self._window_context_queue = queue.Queue()
        self._window_context_check_running = False
        self._system_health_queue = queue.Queue()
        self._system_health_check_running = False
        self._media_playing = False
        self._active_window_available = False

        self.guard_mode = False
        self.guard_last_cursor = (0, 0)

        self.jump_ticks = 0
        self.jump_y = 0.0
        self.drag_tilt = 0.0
        self.busy = False
        self.is_speaking = False
        self._last_ram_warn_ts = 0.0
        self._last_bat_warn_ts = 0.0
        self._last_head_pet_ts = 0.0
        self.context_profile = "DESKTOP"
        self.active_context = {"process": "", "title": "", "fullscreen": False}
        self._last_profile_reply_at = 0.0
        self._mic_level = 0.0
        self._is_sleeping = False
        self._last_mouse_activity = time.time()
        self._last_pointer_position = None
        self._happy_until = 0.0
        self._alert_until = 0.0
        self._deferred_notifications = deque(maxlen=10)
        self._last_background_reaction = 0.0
        self._notification_job_pending = False

        self.canvas = tk.Canvas(
            self.root,
            width=self.sprite_size,
            height=self.sprite_size,
            bg=key_color,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack()
        self._sprite_item = None
        self._sleep_label_item = self.canvas.create_text(
            self.sprite_size - 23, 18, text="zZz",
            fill="#7DD3FC", font=("Segoe UI", 10, "bold"), state="hidden",
        )
        self._sleep_label_visible = False

        self.input_popup = IOSChatCapsulePopup(self.root, self)
        self.thought_bubble = ThoughtBubble(self.root)
        self.thought_bubble.set_context_profile(self.context_profile)
        self.hud_popup = HoverHudPopup(self.root)
        self.action_menu = IOSActionSheetMenu(self.root, self)
        self.laser_scanner = LaserScanOverlay(self.root)
        self.football_game = FootballMiniGame(self.root, self)
        self.settings_win = None

        self._photo_cache = OrderedDict()
        self._last_photo = None
        self._sprite_frame_queue = queue.Queue()
        self._sprite_frame_building = set()
        self._sprite_frame_generation = 0
        self._sprite_frame_loader_pending = False

        self.canvas.bind("<ButtonPress-1>", self.start_drag)
        self.canvas.bind("<B1-Motion>", self.do_drag)
        self.canvas.bind("<ButtonRelease-1>", self.stop_drag)
        self.canvas.bind("<Double-Button-1>", lambda e: self.open_chat_near_pet())
        self.canvas.bind("<Button-3>", self.open_context_menu)
        self.canvas.bind("<Motion>", self.on_mouse_hover_pet)
        self.canvas.bind("<Leave>", lambda e: self.hud_popup.hide())

        self.drag_data = {"offset_x": 0.0, "offset_y": 0.0, "dragging": False, "moved": False}
        self.last_interaction_time = time.time()
        self.auto_return_delay = float(CONFIG.data.get("return_delay_sec", 75))

        self.mic_thread = None
        self.mic_running = False
        self._mic_request_pending = threading.Event()
        if CONFIG.data.get("mic_enabled", False):
            self.start_mic_listener()

        self.animate_loop()
        self.background_behavior_loop()
        self.check_auto_return()
        self.check_reminders_loop()
        self.check_system_health_loop()
        self.watch_active_window_loop()
        self.watch_clipboard_history_loop()
        self.check_character_needs_loop()
        self.check_routines_loop()
        self.check_low_frequency_screen_loop()
        self.root.after(1100, self._smart_startup_greeting)

    def _u(self) -> str:
        default = "friend" if CONFIG.data.get("language") == "en" else "друже"
        return (CONFIG.data.get("user_title") or default).strip()

    def _p_name(self) -> str:
        default = "Assistant" if CONFIG.data.get("language") == "en" else "Помічник"
        return (CONFIG.data.get("pet_name") or default).strip()

    def _own_hwnds(self) -> set[int]:
        ids = set()
        for w in (
            self.root,
            self.thought_bubble.win,
            self.input_popup.win,
            self.hud_popup.win,
            self.action_menu.win,
            self.laser_scanner.win,
            self.football_game.win,
        ):
            try:
                ids.add(int(w.winfo_id()))
            except Exception:
                pass
        if self.settings_win and self.settings_win.win.winfo_exists():
            try:
                ids.add(int(self.settings_win.win.winfo_id()))
            except Exception:
                pass
        return ids






    # ---------- ІСТОРІЯ БУФЕРА ОБМІНУ, ПАРОЛЬ ТА РОЗКЛАДКА ----------





    # ---------- РЕАКЦІЯ НА КУРСОР МИШКИ ТА HUD ----------




    # ---------- АВТОМАТИЧНА ПОСАДКА НА ВІДКРИТІ ВІКНА ----------





    # ---------- РЕЖИМ ОХОРОНЦЯ, QR, МАТЧІ, БАТАРЕЯ ----------






























    # ---------- ЖИВА ФІЗИКА ПЕРЕТЯГУВАННЯ, КИДАННЯ ТА ВІДСКОКІВ ----------





    def open_context_menu(self, event):
        self.action_menu.show_at(event.x_root, event.y_root)

    def open_settings(self):
        if self.settings_win is None or not self.settings_win.win.winfo_exists():
            self.settings_win = SettingsWindow(self.root, self)
        else:
            self.settings_win.win.lift()

    def update_language(self):
        self.root.title(tr("Taskbar Helper"))
        self.thought_bubble.update_language()
        self.input_popup.update_language()


    def apply_settings(self):
        self.auto_return_delay = float(CONFIG.data.get("return_delay_sec", 75))
        self._invalidate_sprite_cache()
        self.jump_ticks = 13
        if not CONFIG.data.get("voice_enabled", True):
            VOICE_ENGINE.stop()









    def quit_app(self):
        VOICE_ENGINE.stop()
        self.root.quit()
