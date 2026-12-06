from datetime import datetime, timedelta
import time
import tkinter as tk
from PIL import Image, ImageDraw, ImageGrab, ImageTk
from config.constants import ALL_ANIMATIONS, CHARACTER_PRESETS, DAILY_QUESTS_POOL, IOS_BG_DEEP, IOS_BLUE, IOS_BLUE_HOVER, IOS_CYAN, IOS_FONT, IOS_GLASS_BORDER, IOS_GLASS_CARD, IOS_GLASS_DARK, IOS_GLASS_ELEVATED, IOS_GLASS_HIGHLIGHT, IOS_GREEN, IOS_ORANGE, IOS_RED, IOS_TEXT_PRIMARY, IOS_TEXT_SECONDARY, PERSONALITY_STYLES, VOICE_PRESETS
from core.config_store import CONFIG, REMINDERS
from core.context import get_windows_battery_info, get_windows_ram_info
from ui.character import draw_ios_squircle, make_helper_frame
from ui.widgets import IOSPillButton, IOSSlider, IOSToggle, ScrollableTab
from utils.i18n import set_language, tr
from voice.tts import VOICE_ENGINE

class SettingsWindow:
    def __init__(self, root: tk.Tk, parent_app):
        self.root = root
        self.parent = parent_app
        self.win = tk.Toplevel(root)
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        self.win.configure(bg=IOS_BG_DEEP)

        sw = root.winfo_screenwidth()
        sh = root.winfo_screenheight()
        self.w = min(780, sw - 40)
        self.h = min(650, sh - 70)
        self.win.geometry(f"{self.w}x{self.h}+{(sw - self.w) // 2}+{(sh - self.h) // 2}")

        self.selected_char = CONFIG.data.get("character", "classic")
        self.selected_language = CONFIG.data.get("language", "uk")
        self.selected_voice = CONFIG.data.get("voice", "ostap_energetic")
        self.selected_personality = CONFIG.data.get("personality", "sarcastic")
        self.voice_enabled = bool(CONFIG.data.get("voice_enabled", True))
        self.volume_val = float(CONFIG.data.get("volume", 0.9))
        self.mic_enabled = bool(CONFIG.data.get("mic_enabled", False))
        self.ram_alert_enabled = bool(CONFIG.data.get("ram_alert_enabled", True))
        self.battery_alert_enabled = bool(CONFIG.data.get("battery_alert_enabled", True))
        self.window_perch_enabled = bool(CONFIG.data.get("window_perch_enabled", True))
        self.walk_enabled = bool(CONFIG.data.get("walk_enabled", True))
        self.media_react_enabled = bool(CONFIG.data.get("media_react_enabled", True))
        self.drone_enabled = bool(CONFIG.data.get("drone_enabled", False))
        self.physics_throw_enabled = bool(CONFIG.data.get("physics_throw_enabled", True))

        self.preview_step = 0
        self.preview_anim_idx = 0
        self.api_key_visible = False
        self.active_tab = "model"
        self.indicator_x = 18.0
        self.indicator_target_x = 18.0

        self.outer = tk.Frame(
            self.win, bg=IOS_BG_DEEP, highlightbackground="#3A4B6D", highlightthickness=1
        )
        self.outer.pack(fill="both", expand=True)

        self.topbar = tk.Frame(self.outer, bg="#111A2D", height=68)
        self.topbar.pack(side="top", fill="x")
        self.topbar.pack_propagate(False)
        self.topbar.bind("<ButtonPress-1>", self._start_drag)
        self.topbar.bind("<B1-Motion>", self._on_drag)

        brand_mark = tk.Label(
            self.topbar,
            text="✦",
            bg="#1C2B46",
            fg=IOS_CYAN,
            font=(IOS_FONT, 18, "bold"),
            width=3,
        )
        brand_mark.pack(side="left", padx=(18, 10), pady=10)

        title_box = tk.Frame(self.topbar, bg="#111A2D")
        title_box.pack(side="left", pady=10)
        title_lbl = tk.Label(
            title_box,
            text=tr("Панель керування асистентом"),
            bg="#111A2D",
            fg=IOS_TEXT_PRIMARY,
            font=(IOS_FONT, 13, "bold"),
            anchor="w",
        )
        title_lbl.pack(anchor="w")
        subtitle_lbl = tk.Label(
            title_box,
            text=tr("Модель і ШІ  •  Голос і Мікрофон  •  Інтерфейс  •  Система"),
            bg="#111A2D",
            fg=IOS_TEXT_SECONDARY,
            font=(IOS_FONT, 8),
            anchor="w",
        )
        subtitle_lbl.pack(anchor="w", pady=(1, 0))
        for drag_widget in (brand_mark, title_box, title_lbl, subtitle_lbl):
            drag_widget.bind("<ButtonPress-1>", self._start_drag)
            drag_widget.bind("<B1-Motion>", self._on_drag)

        badge_lbl = tk.Label(
            self.topbar,
            text="PET STUDIO",
            bg="#1C2B46",
            fg=IOS_CYAN,
            font=(IOS_FONT, 8, "bold"),
            padx=11,
            pady=5,
        )
        badge_lbl.pack(side="right", padx=(0, 18))

        close_btn = tk.Label(
            self.topbar,
            text="✕",
            bg="#202B40",
            fg=IOS_TEXT_SECONDARY,
            font=(IOS_FONT, 10, "bold"),
            width=3,
            pady=5,
            cursor="hand2",
        )
        close_btn.pack(side="right", padx=(0, 12))
        close_btn.bind("<Enter>", lambda e: close_btn.config(fg="#FFFFFF", bg=IOS_RED))
        close_btn.bind("<Leave>", lambda e: close_btn.config(fg=IOS_TEXT_SECONDARY, bg="#202B40"))
        close_btn.bind("<Button-1>", lambda e: self.close_window())

        tk.Frame(self.outer, bg="#263653", height=1).pack(side="top", fill="x")
        self.nav_canvas = tk.Canvas(self.outer, width=160, height=520, bg="#111A2D", highlightthickness=0, bd=0)
        self.nav_canvas.pack(side="left", fill="y")

        self.tabs_meta = [
            ("model", tr("🧠 Модель і ШІ"), 12, 72),
            ("style", tr("🎙️ Голос і Мікрофон"), 92, 72),
            ("persona", tr("🎨 Інтерфейс"), 172, 72),
            ("tools", tr("⚙️ Система"), 252, 72),
        ]
        self.nav_canvas.bind("<Button-1>", self._on_nav_click)
        self.nav_canvas.bind("<Motion>", self._on_nav_hover)
        self.hover_tab = None

        footer = tk.Frame(self.outer, bg="#111A2D", height=62, padx=20)
        footer.pack(side="bottom", fill="x")
        footer.pack_propagate(False)

        tk.Frame(footer, bg="#263653", height=1).pack(side="top", fill="x")

        self.status_lbl = tk.Label(
            footer,
            text=tr("Персональні налаштування асистента"),
            bg="#111A2D",
            fg=IOS_TEXT_SECONDARY,
            font=(IOS_FONT, 9, "bold"),
        )
        self.status_lbl.pack(side="left", pady=18)

        IOSPillButton(
            footer,
            text=tr("Зберегти зміни"),
            command=self.save_and_close,
            width=185,
            height=38,
            bg_normal=IOS_BLUE,
            bg_hover=IOS_BLUE_HOVER,
            parent_bg="#111A2D",
        ).pack(side="right", pady=12)

        IOSPillButton(
            footer,
            text=tr("Скасувати"),
            command=self.close_window,
            width=115,
            height=38,
            bg_normal=IOS_GLASS_ELEVATED,
            bg_hover="#333F61",
            fg=IOS_TEXT_PRIMARY,
            parent_bg="#111A2D",
        ).pack(side="right", padx=(0, 10), pady=12)

        self.content_area = tk.Frame(self.outer, bg=IOS_BG_DEEP, padx=16, pady=12)
        self.content_area.pack(side="top", fill="both", expand=True)

        self.pages = {}
        self._build_style_page()
        self._build_persona_page()
        self._build_reminders_page()
        self._build_tools_page()

        self._switch_tab("model", instant=True)
        self._animate_nav()
        self._animate_preview()

    def _start_drag(self, event):
        self._dx = event.x_root - self.win.winfo_x()
        self._dy = event.y_root - self.win.winfo_y()

    def _on_drag(self, event):
        self.win.geometry(f"+{event.x_root - self._dx}+{event.y_root - self._dy}")

    def _on_nav_hover(self, event):
        found = None
        for key, _, y0, h in self.tabs_meta:
            if y0 <= event.y <= y0 + h:
                found = key
                break
        if found != self.hover_tab:
            self.hover_tab = found
            self._draw_nav()

    def _on_nav_click(self, event):
        for key, _, y0, h in self.tabs_meta:
            if y0 <= event.y <= y0 + h:
                self._switch_tab(key)
                break

    def _switch_tab(self, key: str, instant: bool = False):
        self.active_tab = key
        for k, _, y0, _ in self.tabs_meta:
            if k == key:
                self.indicator_target_x = float(y0)
                if instant:
                    self.indicator_x = float(y0)
        for k, frame in self.pages.items():
            should_show = k == key or (key == "style" and k == "model")
            if should_show:
                frame.pack(fill="both", expand=True)
                frame._bind_mousewheel()
            else:
                frame.pack_forget()
        self._draw_nav()

    def _animate_nav(self):
        if not self.win.winfo_exists():
            return
        diff = self.indicator_target_x - self.indicator_x
        if abs(diff) > 0.5:
            self.indicator_x += diff * 0.30
            self._draw_nav()
        self.win.after(16, self._animate_nav)

    def _draw_nav(self):
        self.nav_canvas.delete("all")
        draw_ios_squircle(self.nav_canvas, 8, 8, 152, 512, 16, fill=IOS_GLASS_CARD)
        active_h = 72
        for key, _, _, h in self.tabs_meta:
            if key == self.active_tab:
                active_h = h
        iy = int(self.indicator_x)
        draw_ios_squircle(self.nav_canvas, 14, iy, 146, iy + active_h, 13, fill=IOS_GLASS_ELEVATED, border=IOS_GLASS_HIGHLIGHT)
        for key, label, y0, h in self.tabs_meta:
            is_act = key == self.active_tab
            col = IOS_TEXT_PRIMARY if is_act else (IOS_CYAN if key == self.hover_tab else IOS_TEXT_SECONDARY)
            self.nav_canvas.create_text(
                80, y0 + h // 2, text=label, fill=col, font=(IOS_FONT, 9, "bold"), width=126
            )

    def _build_style_page(self):
        scroll_page = ScrollableTab(self.content_area, bg=IOS_BG_DEEP)
        self.pages["model"] = scroll_page
        root_box = scroll_page.inner

        top_split = tk.Frame(root_box, bg=IOS_BG_DEEP)
        top_split.pack(fill="x", pady=(0, 10))

        preview_card = tk.Frame(
            top_split, bg=IOS_GLASS_CARD, highlightbackground=IOS_GLASS_BORDER, highlightthickness=1, padx=14, pady=12, width=225
        )
        preview_card.pack(side="left", fill="y", padx=(0, 12))
        preview_card.pack_propagate(False)

        tk.Label(
            preview_card, text=tr("ЖИВЕ ПРЕВ'Ю"), bg=IOS_GLASS_CARD, fg=IOS_CYAN, font=(IOS_FONT, 9, "bold")
        ).pack()

        self.preview_canvas = tk.Canvas(
            preview_card, width=142, height=142, bg=IOS_BG_DEEP, highlightbackground=IOS_GLASS_BORDER, highlightthickness=1
        )
        self.preview_canvas.pack(pady=8)

        self.preview_name_lbl = tk.Label(
            preview_card,
            text=CHARACTER_PRESETS.get(self.selected_char, CHARACTER_PRESETS["classic"])["label"],
            bg=IOS_GLASS_CARD,
            fg=IOS_TEXT_PRIMARY,
            font=(IOS_FONT, 9, "bold"),
            wraplength=195,
            justify="center",
        )
        self.preview_name_lbl.pack(pady=(0, 4))

        self.preview_anim_lbl = tk.Label(
            preview_card,
            text=tr("Дія: Набиває м'яч"),
            bg=IOS_GLASS_CARD,
            fg=IOS_TEXT_SECONDARY,
            font=(IOS_FONT, 8),
        )
        self.preview_anim_lbl.pack(pady=(0, 8))

        IOSPillButton(
            preview_card,
            text=tr("🎬 Наступна дія"),
            command=self._cycle_preview_anim,
            width=185,
            height=32,
            bg_normal=IOS_GLASS_ELEVATED,
            bg_hover="#333F61",
            fg=IOS_CYAN,
            parent_bg=IOS_GLASS_CARD,
        ).pack(pady=(0, 6))

        IOSPillButton(
            preview_card,
            text=tr("🔊 Перевірити голос"),
            command=self._test_voice_sample,
            width=185,
            height=34,
            bg_normal=IOS_BLUE,
            bg_hover=IOS_BLUE_HOVER,
            parent_bg=IOS_GLASS_CARD,
        ).pack()

        right_col = tk.Frame(top_split, bg=IOS_BG_DEEP)
        right_col.pack(side="left", fill="both", expand=True)

        model_card = tk.Frame(
            right_col, bg=IOS_GLASS_CARD, highlightbackground=IOS_GLASS_BORDER,
            highlightthickness=1, padx=14, pady=10
        )
        model_card.pack(fill="x", pady=(0, 10))
        tk.Label(
            model_card, text=tr("Активна модель Gemini"),
            bg=IOS_GLASS_CARD, fg=IOS_TEXT_PRIMARY,
            font=(IOS_FONT, 9, "bold")
        ).pack(anchor="w")
        tk.Label(
            model_card, text=tr("Автовизначення Flash-Lite за API-ключем"),
            bg=IOS_GLASS_CARD, fg=IOS_CYAN, font=(IOS_FONT, 9, "bold")
        ).pack(anchor="w", pady=(5, 0))

        tk.Label(
            model_card, text=tr("Мова інтерфейсу та відповідей:"),
            bg=IOS_GLASS_CARD, fg=IOS_TEXT_SECONDARY, font=(IOS_FONT, 8)
        ).pack(anchor="w", pady=(10, 3))
        language_labels = ("Українська (UA)", "English (EN)")
        self.language_var = tk.StringVar(
            value=tr("Українська (UA)" if self.selected_language == "uk" else "English (EN)")
        )
        language_menu = tk.OptionMenu(
            model_card, self.language_var, *language_labels, command=self._on_language_pick
        )
        language_menu.config(
            bg=IOS_GLASS_ELEVATED, fg=IOS_CYAN, activebackground=IOS_BLUE,
            activeforeground="#FFFFFF", font=(IOS_FONT, 9, "bold"),
            relief="flat", highlightthickness=0, bd=5, anchor="w",
        )
        language_menu["menu"].config(bg=IOS_GLASS_DARK, fg=IOS_TEXT_PRIMARY, activebackground=IOS_BLUE)
        language_menu.pack(fill="x", pady=(0, 4))

        voice_card = tk.Frame(
            right_col, bg=IOS_GLASS_CARD, highlightbackground=IOS_GLASS_BORDER, highlightthickness=1, padx=14, pady=12
        )
        voice_card.pack(fill="x", pady=(0, 10))

        row_top = tk.Frame(voice_card, bg=IOS_GLASS_CARD)
        row_top.pack(fill="x", pady=(0, 6))

        tk.Label(
            row_top, text=tr("Озвучувати відповіді вголос"), bg=IOS_GLASS_CARD, fg=IOS_TEXT_PRIMARY, font=(IOS_FONT, 9, "bold")
        ).pack(side="left")

        self.voice_toggle = IOSToggle(
            row_top, initial=self.voice_enabled, on_change=self._on_voice_toggle, bg=IOS_GLASS_CARD
        )
        self.voice_toggle.pack(side="right")

        tk.Label(
            voice_card, text=tr("Тембр голосу (16 варіантів):"), bg=IOS_GLASS_CARD, fg=IOS_TEXT_SECONDARY, font=(IOS_FONT, 8)
        ).pack(anchor="w")

        lang_prefix = "en-" if self.selected_language == "en" else "uk-"
        self.voice_label_to_key = {
            tr(v["label"]): k for k, v in VOICE_PRESETS.items()
            if v["voice_id"].startswith(lang_prefix)
        }
        default_voice = "guy_friendly" if self.selected_language == "en" else "ostap_energetic"
        if self.selected_voice not in self.voice_label_to_key.values():
            self.selected_voice = default_voice
        cur_v_lbl = tr(VOICE_PRESETS.get(self.selected_voice, VOICE_PRESETS[default_voice])["label"])
        self.voice_var = tk.StringVar(value=cur_v_lbl)

        v_menu = tk.OptionMenu(
            voice_card, self.voice_var, *self.voice_label_to_key.keys(), command=self._on_voice_pick
        )
        v_menu.config(
            bg=IOS_GLASS_ELEVATED,
            fg=IOS_CYAN,
            activebackground=IOS_BLUE,
            activeforeground="#FFFFFF",
            font=(IOS_FONT, 9, "bold"),
            relief="flat",
            highlightthickness=0,
            bd=5,
            anchor="w",
        )
        v_menu["menu"].config(bg=IOS_GLASS_DARK, fg=IOS_TEXT_PRIMARY, activebackground=IOS_BLUE)
        v_menu.pack(fill="x", pady=(4, 6))

        vol_row = tk.Frame(voice_card, bg=IOS_GLASS_CARD)
        vol_row.pack(fill="x")
        tk.Label(vol_row, text=tr("Гучність:"), bg=IOS_GLASS_CARD, fg=IOS_TEXT_SECONDARY, font=(IOS_FONT, 8)).pack(side="left")
        self.vol_pct_lbl = tk.Label(
            vol_row, text=f"{int(self.volume_val * 100)}%", bg=IOS_GLASS_CARD, fg=IOS_BLUE, font=(IOS_FONT, 9, "bold")
        )
        self.vol_pct_lbl.pack(side="right")

        self.vol_slider = IOSSlider(
            voice_card, value=self.volume_val, on_change=self._on_vol_change, bg=IOS_GLASS_CARD
        )
        self.vol_slider.pack(fill="x")

        char_card = tk.Frame(
            right_col, bg=IOS_GLASS_CARD, highlightbackground=IOS_GLASS_BORDER, highlightthickness=1, padx=14, pady=12
        )
        char_card.pack(fill="both", expand=True)

        tk.Label(
            char_card, text=tr("Стиль персонажа (20 образів)"), bg=IOS_GLASS_CARD, fg=IOS_TEXT_PRIMARY, font=(IOS_FONT, 9, "bold")
        ).pack(anchor="w", pady=(0, 6))

        grid_frame = tk.Frame(char_card, bg=IOS_GLASS_CARD)
        grid_frame.pack(fill="x")

        self.char_pills = {}
        keys = list(CHARACTER_PRESETS.keys())
        for idx, k in enumerate(keys):
            info = CHARACTER_PRESETS[k]
            short_title = tr(info["label"]).split("—")[0].strip()
            r, c = divmod(idx, 2)
            pill = tk.Label(
                grid_frame,
                text=f"● {short_title}",
                bg=IOS_GLASS_ELEVATED,
                fg=IOS_TEXT_PRIMARY,
                font=(IOS_FONT, 8, "bold"),
                padx=9,
                pady=5,
                anchor="w",
                cursor="hand2",
            )
            pill.grid(row=r, column=c, sticky="ew", padx=3, pady=2)
            grid_frame.columnconfigure(c, weight=1)
            pill.bind("<Button-1>", lambda e, ck=k: self._select_char(ck))
            self.char_pills[k] = pill
        self._refresh_char_pills()

    def _cycle_preview_anim(self):
        self.preview_anim_idx = (self.preview_anim_idx + 1) % len(ALL_ANIMATIONS)
        _, title = ALL_ANIMATIONS[self.preview_anim_idx]
        self.preview_anim_lbl.config(text=f"{tr('Дія:')} {tr(title)}")

    def _select_char(self, char_key: str):
        self.selected_char = char_key
        self._refresh_char_pills()
        lbl = tr(CHARACTER_PRESETS.get(char_key, CHARACTER_PRESETS["classic"])["label"])
        self.preview_name_lbl.config(text=lbl)

    def _refresh_char_pills(self):
        for k, pill in self.char_pills.items():
            accent = CHARACTER_PRESETS[k]["accent"]
            if k == self.selected_char:
                pill.config(bg=IOS_BLUE, fg="#FFFFFF")
            else:
                pill.config(bg=IOS_GLASS_ELEVATED, fg=accent)

    def _on_voice_toggle(self, state: bool):
        self.voice_enabled = state
        if not state:
            VOICE_ENGINE.stop()

    def _on_language_pick(self, label: str):
        language = "en" if label == "English (EN)" else "uk"
        if language == self.selected_language:
            return
        assistant_name = self.pet_name_entry.get().strip()
        address = self.user_title_entry.get().strip()
        self.selected_language = language
        set_language(language)
        if assistant_name in ("Помічник", "Assistant"):
            self.pet_name_entry.delete(0, tk.END)
            self.pet_name_entry.insert(0, tr("Помічник"))
        if address in ("друже", "friend"):
            self.user_title_entry.delete(0, tk.END)
            self.user_title_entry.insert(0, tr("друже"))
        compatible_voice_prefix = "en-" if language == "en" else "uk-"
        current_voice = VOICE_PRESETS.get(self.selected_voice, {})
        if not current_voice.get("voice_id", "").startswith(compatible_voice_prefix):
            self.selected_voice = "guy_friendly" if language == "en" else "ostap_energetic"
        self.save_and_close()
        self.parent.update_language()
        self.root.after(80, self.parent.open_settings)

    def _on_voice_pick(self, label: str):
        selected = self.voice_label_to_key.get(label, "ostap_energetic")
        self.selected_voice = selected

    def _on_vol_change(self, val: float):
        self.volume_val = val
        self.vol_pct_lbl.config(text=f"{int(val * 100)}%")

    def _test_voice_sample(self):
        CONFIG.data["voice"] = self.selected_voice
        CONFIG.data["volume"] = self.volume_val
        u = (self.user_title_entry.get() or tr("друже")).strip()
        sample = (
            f"Hello, {u}. This is a voice preview."
            if self.selected_language == "en"
            else f"Привіт, {u}. Це перевірка голосу."
        )
        VOICE_ENGINE.speak(
            sample,
            force_voice=True,
        )

    def _animate_preview(self):
        if not self.win.winfo_exists():
            return
        if self.active_tab == "model":
            self.preview_step += 1
            gest_key, _ = ALL_ANIMATIONS[self.preview_anim_idx]
            if gest_key == "idle":
                gest_key = "juggle"
            frame = make_helper_frame(
                self.preview_step, gesture=gest_key, preset_key=self.selected_char, show_drone=self.drone_enabled
            )
            big = frame.resize((128, 128), Image.Resampling.NEAREST)
            self._prev_photo = ImageTk.PhotoImage(master=self.win, image=big)
            self.preview_canvas.delete("all")
            self.preview_canvas.create_image(71, 71, image=self._prev_photo)
        self.win.after(45, self._animate_preview)

    def _build_persona_page(self):
        scroll_page = ScrollableTab(self.content_area, bg=IOS_BG_DEEP)
        self.pages["persona"] = scroll_page
        root_box = scroll_page.inner

        names_card = tk.Frame(
            root_box, bg=IOS_GLASS_CARD, highlightbackground=IOS_GLASS_BORDER, highlightthickness=1, padx=14, pady=12
        )
        names_card.pack(fill="x", pady=(0, 10))

        tk.Label(
            names_card, text=tr("Персоналізація імен"), bg=IOS_GLASS_CARD, fg=IOS_TEXT_PRIMARY, font=(IOS_FONT, 10, "bold")
        ).pack(anchor="w", pady=(0, 8))

        cols = tk.Frame(names_card, bg=IOS_GLASS_CARD)
        cols.pack(fill="x")

        c1 = tk.Frame(cols, bg=IOS_GLASS_CARD)
        c1.pack(side="left", fill="x", expand=True, padx=(0, 8))
        tk.Label(c1, text=tr("Ім'я асистента:"), bg=IOS_GLASS_CARD, fg=IOS_TEXT_SECONDARY, font=(IOS_FONT, 8)).pack(anchor="w")
        self.pet_name_entry = tk.Entry(
            c1, bg=IOS_GLASS_ELEVATED, fg=IOS_CYAN, insertbackground=IOS_CYAN, font=(IOS_FONT, 10, "bold"), relief="flat", bd=6
        )
        self.pet_name_entry.insert(0, CONFIG.data.get("pet_name", tr("Помічник")))
        self.pet_name_entry.pack(fill="x", pady=(2, 0))

        c2 = tk.Frame(cols, bg=IOS_GLASS_CARD)
        c2.pack(side="left", fill="x", expand=True, padx=(8, 0))
        tk.Label(c2, text=tr("Як звертатися до тебе:"), bg=IOS_GLASS_CARD, fg=IOS_TEXT_SECONDARY, font=(IOS_FONT, 8)).pack(anchor="w")
        self.user_title_entry = tk.Entry(
            c2, bg=IOS_GLASS_ELEVATED, fg=IOS_GREEN, insertbackground=IOS_GREEN, font=(IOS_FONT, 10, "bold"), relief="flat", bd=6
        )
        self.user_title_entry.insert(0, CONFIG.data.get("user_title", tr("друже")))
        self.user_title_entry.pack(fill="x", pady=(2, 0))

        tk.Label(
            root_box,
            text=tr("Характер спілкування (5 стилів)"),
            bg=IOS_BG_DEEP,
            fg=IOS_TEXT_PRIMARY,
            font=(IOS_FONT, 10, "bold"),
        ).pack(anchor="w", pady=(4, 6))

        self.persona_cards = {}
        for key, info in PERSONALITY_STYLES.items():
            card = tk.Frame(
                root_box,
                bg=IOS_GLASS_CARD,
                highlightbackground=IOS_GLASS_BORDER,
                highlightthickness=1,
                padx=14,
                pady=10,
                cursor="hand2",
            )
            card.pack(fill="x", pady=3)

            title = tk.Label(
                card,                 text=tr(info["label"]), bg=IOS_GLASS_CARD, fg=IOS_BLUE, font=(IOS_FONT, 10, "bold"), anchor="w"
            )
            title.pack(fill="x")

            desc = tk.Label(
                card, text=tr(info["desc"]), bg=IOS_GLASS_CARD, fg=IOS_TEXT_SECONDARY, font=(IOS_FONT, 8), anchor="w", wraplength=660, justify="left"
            )
            desc.pack(fill="x", pady=(2, 0))

            for w_item in (card, title, desc):
                w_item.bind("<Button-1>", lambda e, pk=key: self._select_personality(pk))

            self.persona_cards[key] = (card, title)

        self._refresh_persona_cards()

    def _select_personality(self, key: str):
        self.selected_personality = key
        self._refresh_persona_cards()

    def _refresh_persona_cards(self):
        for key, (card, title) in self.persona_cards.items():
            if key == self.selected_personality:
                card.config(bg="#192B4D", highlightbackground=IOS_BLUE)
                title.config(bg="#192B4D", fg="#FFFFFF")
                for ch in card.winfo_children():
                    ch.config(bg="#192B4D")
            else:
                card.config(bg=IOS_GLASS_CARD, highlightbackground=IOS_GLASS_BORDER)
                title.config(bg=IOS_GLASS_CARD, fg=IOS_CYAN)
                for ch in card.winfo_children():
                    ch.config(bg=IOS_GLASS_CARD)

    def _build_reminders_page(self):
        scroll_page = ScrollableTab(self.content_area, bg=IOS_BG_DEEP)
        self.pages["reminders"] = scroll_page
        root_box = scroll_page.inner

        add_card = tk.Frame(
            root_box, bg=IOS_GLASS_CARD, highlightbackground=IOS_GLASS_BORDER, highlightthickness=1, padx=14, pady=12
        )
        add_card.pack(fill="x", pady=(0, 10))

        tk.Label(
            add_card,
            text=tr("Нове нагадування"),
            bg=IOS_GLASS_CARD,
            fg=IOS_TEXT_PRIMARY,
            font=(IOS_FONT, 10, "bold"),
        ).pack(anchor="w", pady=(0, 6))

        inp_row = tk.Frame(add_card, bg=IOS_GLASS_CARD)
        inp_row.pack(fill="x")

        self.rem_entry = tk.Entry(
            inp_row,
            bg=IOS_GLASS_ELEVATED,
            fg=IOS_TEXT_PRIMARY,
            insertbackground=IOS_CYAN,
            font=(IOS_FONT, 10),
            relief="flat",
            bd=6,
        )
        self.rem_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.rem_entry.insert(0, tr("Зробити важливу справу"))
        self.rem_entry.bind("<FocusIn>", lambda e: self._clear_placeholder())
        self.rem_entry.bind("<Return>", lambda e: self._add_reminder())

        self.rem_when_var = tk.StringVar(value=tr("Через 15 хв"))
        when_options = [
            tr("Через 5 хв"),
            tr("Через 15 хв"),
            tr("Через 30 хв"),
            tr("Через 1 год"),
            tr("Через 2 год"),
            tr("Кожні 45 хв"),
            tr("Точний час (ГГ:ХХ)"),
        ]
        when_menu = tk.OptionMenu(inp_row, self.rem_when_var, *when_options, command=self._on_when_change)
        when_menu.config(
            bg=IOS_GLASS_ELEVATED,
            fg=IOS_CYAN,
            activebackground=IOS_BLUE,
            activeforeground="#FFFFFF",
            font=(IOS_FONT, 9, "bold"),
            relief="flat",
            highlightthickness=0,
            bd=5,
        )
        when_menu["menu"].config(bg=IOS_GLASS_DARK, fg=IOS_TEXT_PRIMARY, activebackground=IOS_BLUE)
        when_menu.pack(side="left", padx=(0, 8))

        IOSPillButton(
            inp_row,
            text=tr("+ Додати"),
            command=self._add_reminder,
            width=100,
            height=36,
            bg_normal=IOS_BLUE,
            bg_hover=IOS_BLUE_HOVER,
            parent_bg=IOS_GLASS_CARD,
        ).pack(side="right")

        self.exact_row = tk.Frame(add_card, bg=IOS_GLASS_CARD)
        tk.Label(
            self.exact_row, text=tr("Вкажи час (ГГ:ХХ):"), bg=IOS_GLASS_CARD, fg=IOS_TEXT_SECONDARY, font=(IOS_FONT, 8)
        ).pack(side="left")
        self.exact_time_entry = tk.Entry(
            self.exact_row,
            width=10,
            bg=IOS_GLASS_ELEVATED,
            fg=IOS_CYAN,
            insertbackground=IOS_CYAN,
            font=(IOS_FONT, 10, "bold"),
            relief="flat",
            bd=4,
        )
        self.exact_time_entry.insert(0, (datetime.now() + timedelta(minutes=20)).strftime("%H:%M"))
        self.exact_time_entry.pack(side="left", padx=8)

        list_card = tk.Frame(
            root_box, bg=IOS_GLASS_CARD, highlightbackground=IOS_GLASS_BORDER, highlightthickness=1, padx=14, pady=12
        )
        list_card.pack(fill="both", expand=True)

        tk.Label(
            list_card, text=tr("Активні завдання:"), bg=IOS_GLASS_CARD, fg=IOS_TEXT_SECONDARY, font=(IOS_FONT, 9, "bold")
        ).pack(anchor="w", pady=(0, 6))

        self.rem_list_frame = tk.Frame(list_card, bg=IOS_GLASS_CARD)
        self.rem_list_frame.pack(fill="both", expand=True)
        self._render_reminders_list()

    def _clear_placeholder(self):
        if self.rem_entry.get().strip() == tr("Зробити важливу справу"):
            self.rem_entry.delete(0, tk.END)

    def _on_when_change(self, val: str):
        if "Specific time" in val or "Точний час" in val:
            self.exact_row.pack(fill="x", pady=(8, 0))
        else:
            self.exact_row.pack_forget()

    def _add_reminder(self):
        txt = self.rem_entry.get().strip()
        if not txt or txt == tr("Зробити важливу справу"):
            return
        mode = self.rem_when_var.get()
        now = time.time()
        repeat_sec = 0

        if mode in ("Через 5 хв", "In 5 min"):
            trig = now + 5 * 60
            lbl = f"{'at' if self.selected_language == 'en' else 'о'} {datetime.fromtimestamp(trig).strftime('%H:%M')}"
        elif mode in ("Через 15 хв", "In 15 min"):
            trig = now + 15 * 60
            lbl = f"{'at' if self.selected_language == 'en' else 'о'} {datetime.fromtimestamp(trig).strftime('%H:%M')}"
        elif mode in ("Через 30 хв", "In 30 min"):
            trig = now + 30 * 60
            lbl = f"{'at' if self.selected_language == 'en' else 'о'} {datetime.fromtimestamp(trig).strftime('%H:%M')}"
        elif mode in ("Через 1 год", "In 1 hour"):
            trig = now + 60 * 60
            lbl = f"{'at' if self.selected_language == 'en' else 'о'} {datetime.fromtimestamp(trig).strftime('%H:%M')}"
        elif mode in ("Через 2 год", "In 2 hours"):
            trig = now + 120 * 60
            lbl = f"{'at' if self.selected_language == 'en' else 'о'} {datetime.fromtimestamp(trig).strftime('%H:%M')}"
        elif mode in ("Кожні 45 хв", "Every 45 min"):
            repeat_sec = 45 * 60
            trig = now + repeat_sec
            lbl = "every 45 min" if self.selected_language == "en" else "кожні 45 хв"
        else:
            raw_t = self.exact_time_entry.get().strip()
            try:
                hh, mm = map(int, raw_t.split(":"))
                dt = datetime.now().replace(hour=hh, minute=mm, second=0, microsecond=0)
                if dt.timestamp() <= now:
                    dt += timedelta(days=1)
                trig = dt.timestamp()
                lbl = f"{'at' if self.selected_language == 'en' else 'о'} {dt.strftime('%H:%M')}"
            except Exception:
                trig = now + 10 * 60
                lbl = f"{'at' if self.selected_language == 'en' else 'о'} {datetime.fromtimestamp(trig).strftime('%H:%M')}"

        REMINDERS.add(txt, lbl, trig, repeat_sec=repeat_sec)
        self.rem_entry.delete(0, tk.END)
        self._render_reminders_list()

    def _render_reminders_list(self):
        for child in self.rem_list_frame.winfo_children():
            child.destroy()

        if not REMINDERS.items:
            tk.Label(
                self.rem_list_frame,
                text=tr("Немає запланованих нагадувань"),
                bg=IOS_GLASS_CARD,
                fg=IOS_TEXT_SECONDARY,
                font=(IOS_FONT, 9),
            ).pack(pady=24)
            return

        for item in REMINDERS.items[-8:]:
            row = tk.Frame(self.rem_list_frame, bg=IOS_GLASS_ELEVATED, padx=10, pady=7)
            row.pack(fill="x", pady=3)

            done = item.get("done", False)
            status_icon = "✅" if done else "⏳"
            fg_col = IOS_TEXT_SECONDARY if done else IOS_TEXT_PRIMARY

            lbl = tk.Label(
                row,
                text=f"{status_icon}  {item.get('text')}  ({item.get('mode_label')})",
                bg=IOS_GLASS_ELEVATED,
                fg=fg_col,
                font=(IOS_FONT, 9, "bold" if not done else "normal"),
                anchor="w",
            )
            lbl.pack(side="left", fill="x", expand=True)

            del_btn = tk.Label(
                row, text="🗑️", bg=IOS_GLASS_ELEVATED, fg=IOS_RED, font=(IOS_FONT, 9), cursor="hand2", padx=6
            )
            del_btn.pack(side="right")
            del_btn.bind("<Button-1>", lambda e, iid=item["id"]: self._delete_reminder(iid))

            test_btn = tk.Label(
                row, text="🔔", bg=IOS_GLASS_ELEVATED, fg=IOS_CYAN, font=(IOS_FONT, 9), cursor="hand2", padx=6
            )
            test_btn.pack(side="right")
            test_btn.bind("<Button-1>", lambda e, t=item["text"]: self.parent.trigger_reminder_now(t))

    def _delete_reminder(self, item_id: int):
        REMINDERS.remove(item_id)
        self._render_reminders_list()

    def _build_tools_page(self):
        scroll_page = ScrollableTab(self.content_area, bg=IOS_BG_DEEP)
        self.pages["tools"] = scroll_page
        root_box = scroll_page.inner

        phys_card = tk.Frame(
            root_box, bg=IOS_GLASS_CARD, highlightbackground=IOS_GLASS_BORDER, highlightthickness=1, padx=14, pady=12
        )
        phys_card.pack(fill="x", pady=(0, 10))

        tk.Label(
            phys_card,
            text=tr("Жива фізика та міні-дрон"),
            bg=IOS_GLASS_CARD,
            fg=IOS_CYAN,
            font=(IOS_FONT, 9, "bold"),
        ).pack(anchor="w", pady=(0, 8))

        def _add_toggle_row(parent, text, init_val, setter):
            r = tk.Frame(parent, bg=IOS_GLASS_CARD)
            r.pack(fill="x", pady=3)
            tk.Label(r, text=text, bg=IOS_GLASS_CARD, fg=IOS_TEXT_PRIMARY, font=(IOS_FONT, 9)).pack(side="left")
            t = IOSToggle(r, initial=init_val, on_change=setter, bg=IOS_GLASS_CARD)
            t.pack(side="right")

        _add_toggle_row(
            phys_card,
            tr("🎯 Жива фізика кидання та відскоків від країв екрана (інерція)"),
            self.physics_throw_enabled,
            lambda s: setattr(self, "physics_throw_enabled", s),
        )
        _add_toggle_row(
            phys_card,
            tr("🛸 Міні-дрон розвідник поруч із персонажем"),
            self.drone_enabled,
            lambda s: setattr(self, "drone_enabled", s),
        )
        _add_toggle_row(
            phys_card,
            tr("🪟 Автоматично застрибувати на верх відкритих вікон"),
            self.window_perch_enabled,
            lambda s: setattr(self, "window_perch_enabled", s),
        )
        _add_toggle_row(
            phys_card,
            tr("🚶 Прогулюватися вздовж панелі завдань"),
            self.walk_enabled,
            lambda s: setattr(self, "walk_enabled", s),
        )
        game_row = tk.Frame(phys_card, bg=IOS_GLASS_CARD)
        game_row.pack(fill="x", pady=(8, 0))

        best = int(CONFIG.data.get("football_best", 0))
        IOSPillButton(
            game_row,
            text=f"{tr('⚽ Міні-гра: Пенальті')} ({best})",
            command=lambda: [self.close_window(), self.parent.football_game.start()],
            width=215,
            height=34,
            bg_normal=IOS_BLUE,
            bg_hover=IOS_BLUE_HOVER,
            parent_bg=IOS_GLASS_CARD,
        ).pack(side="left", padx=(0, 8))

        IOSPillButton(
            game_row,
            text=tr("⚽ Матчі (Реал / Барса / АПЛ)"),
            command=lambda: [self.close_window(), self.parent.check_football_matches()],
            width=215,
            height=34,
            bg_normal=IOS_GLASS_ELEVATED,
            bg_hover="#333F61",
            fg=IOS_GREEN,
            parent_bg=IOS_GLASS_CARD,
        ).pack(side="left")

        quest_card = tk.Frame(
            root_box, bg=IOS_GLASS_CARD, highlightbackground=IOS_GLASS_BORDER, highlightthickness=1, padx=14, pady=10
        )
        quest_card.pack(fill="x", pady=(0, 10))

        tk.Label(
            quest_card, text=tr("🏆 Міні-квести дня:"), bg=IOS_GLASS_CARD, fg=IOS_ORANGE, font=(IOS_FONT, 9, "bold")
        ).pack(anchor="w", pady=(0, 6))

        today_str = datetime.now().strftime("%Y-%m-%d")
        if CONFIG.data.get("quest_date") != today_str:
            CONFIG.data["quest_date"] = today_str
            CONFIG.data["quests_done"] = []
            CONFIG.save()

        self.quest_btns = {}
        for q_id, q_label in DAILY_QUESTS_POOL[:3]:
            is_done = q_id in (CONFIG.data.get("quests_done") or [])
            lbl = tk.Label(
                quest_card,
                text=("✅ " if is_done else "⬜ ") + tr(q_label),
                bg=IOS_GLASS_ELEVATED,
                fg=IOS_TEXT_SECONDARY if is_done else IOS_TEXT_PRIMARY,
                font=(IOS_FONT, 9, "bold"),
                padx=10,
                pady=6,
                anchor="w",
                cursor="hand2",
            )
            lbl.pack(fill="x", pady=2)
            lbl.bind("<Button-1>", lambda e, qid=q_id, ql=q_label: self._toggle_quest(qid, ql))
            self.quest_btns[q_id] = (lbl, q_label)

        sys_card = tk.Frame(
            root_box, bg=IOS_GLASS_CARD, highlightbackground=IOS_GLASS_BORDER, highlightthickness=1, padx=14, pady=12
        )
        sys_card.pack(fill="x", pady=(0, 10))

        pct, used_gb, total_gb = get_windows_ram_info()
        bat_pct, plugged = get_windows_battery_info()
        tk.Label(
            sys_card,
            text=f"{tr('📊 Система')}: {tr('Батарея')} {bat_pct}% ({tr('мережа') if plugged else tr('батарея')}) • RAM {used_gb}/{total_gb} {tr('ГБ')} ({pct}%)",
            bg=IOS_GLASS_CARD,
            fg=IOS_GREEN,
            font=(IOS_FONT, 9, "bold"),
        ).pack(anchor="w", pady=(0, 6))

        _add_toggle_row(
            sys_card,
            tr("🔋 Попереджати голосом, якщо заряд батареї нижче 20%"),
            self.battery_alert_enabled,
            lambda s: setattr(self, "battery_alert_enabled", s),
        )
        _add_toggle_row(
            sys_card,
            tr("🧠 Попереджати голосом, якщо RAM завантажена понад 88%"),
            self.ram_alert_enabled,
            lambda s: setattr(self, "ram_alert_enabled", s),
        )

        api_card = tk.Frame(
            root_box,
            bg="#172137",
            highlightbackground="#465A7C",
            highlightthickness=1,
            padx=18,
            pady=16,
        )
        api_card.pack(fill="x")

        tk.Label(
            api_card,
            text=tr("ПІДКЛЮЧЕННЯ GEMINI"),
            bg="#172137",
            fg=IOS_CYAN,
            font=(IOS_FONT, 9, "bold"),
        ).pack(anchor="w")
        tk.Label(
            api_card,
            text=tr("Встав API-ключ із буфера або введи його вручну. Ключ зберігається локально."),
            bg="#172137",
            fg=IOS_TEXT_SECONDARY,
            font=(IOS_FONT, 8),
        ).pack(anchor="w", pady=(3, 10))

        key_row = tk.Frame(api_card, bg="#172137")
        key_row.pack(fill="x")
        self.key_entry = tk.Entry(
            key_row,
            show="•",
            bg=IOS_GLASS_ELEVATED,
            fg=IOS_TEXT_PRIMARY,
            insertbackground="#FFFFFF",
            relief="flat",
            bd=8,
            font=("Consolas", 10),
            highlightthickness=1,
            highlightbackground="#3B4D6C",
            highlightcolor=IOS_BLUE,
        )
        self.key_entry.insert(0, CONFIG.data.get("api_key", ""))
        self.key_entry.pack(side="left", fill="x", expand=True)
        self.key_entry.bind("<Control-v>", self._paste_api_key)
        self.key_entry.bind("<Control-V>", self._paste_api_key)
        self.key_entry.bind("<Shift-Insert>", self._paste_api_key)
        self.key_entry.bind("<Button-3>", self._show_api_key_context_menu)

        self.key_context_menu = tk.Menu(
            self.win,
            tearoff=0,
            bg=IOS_GLASS_DARK,
            fg=IOS_TEXT_PRIMARY,
            activebackground=IOS_BLUE,
            activeforeground="#FFFFFF",
            bd=0,
        )
        self.key_context_menu.add_command(
            label=tr("Вставити ключ"), command=lambda: self._paste_api_key(replace=True)
        )
        self.key_context_menu.add_command(label=tr("Виділити все"), command=self._select_all_api_key)

        key_actions = tk.Frame(api_card, bg="#172137")
        key_actions.pack(fill="x", pady=(9, 0))
        IOSPillButton(
            key_actions,
            text=tr("📋 Вставити ключ"),
            command=lambda: self._paste_api_key(replace=True),
            width=142,
            height=34,
            bg_normal=IOS_BLUE,
            bg_hover=IOS_BLUE_HOVER,
            parent_bg="#172137",
        ).pack(side="right")
        self.api_key_visibility_button = IOSPillButton(
            key_actions,
            text=tr("Показати"),
            command=self._toggle_api_key_visibility,
            width=112,
            height=34,
            bg_normal=IOS_GLASS_ELEVATED,
            bg_hover="#354565",
            fg=IOS_TEXT_PRIMARY,
            parent_bg="#172137",
        )
        self.api_key_visibility_button.pack(side="right", padx=(0, 8))
        self.api_key_status = tk.Label(
            key_actions,
            text=tr("Ctrl+V також вставляє ключ у поле."),
            bg="#172137",
            fg=IOS_TEXT_SECONDARY,
            font=(IOS_FONT, 8),
        )
        self.api_key_status.pack(side="left", padx=(2, 8))

        tk.Frame(api_card, bg="#33425D", height=1).pack(fill="x", pady=(14, 8))

        _add_toggle_row(
            api_card,
            tr("🎙️ Слухати голосові команди з мікрофона"),
            self.mic_enabled,
            self._on_mic_toggle,
        )

    def _paste_api_key(self, _event=None, replace: bool = False):
        if _event is not None:
            self.key_entry.focus_set()
        try:
            pasted = self.win.clipboard_get().strip()
        except tk.TclError:
            self.api_key_status.config(text=tr("Буфер обміну порожній або недоступний."), fg=IOS_ORANGE)
            return "break"

        if not pasted:
            self.api_key_status.config(text=tr("У буфері немає тексту для вставлення."), fg=IOS_ORANGE)
            return "break"

        if replace:
            insert_at = 0
            self.key_entry.delete(0, tk.END)
        elif self.key_entry.selection_present():
            insert_at = self.key_entry.index("sel.first")
            self.key_entry.delete("sel.first", "sel.last")
        else:
            insert_at = self.key_entry.index(tk.INSERT)

        self.key_entry.insert(insert_at, pasted)
        self.key_entry.icursor(insert_at + len(pasted))
        self.key_entry.focus_set()
        self.api_key_status.config(text=tr("Ключ вставлено. Натисни «Зберегти зміни»."), fg=IOS_GREEN)
        return "break"

    def _toggle_api_key_visibility(self):
        self.api_key_visible = not self.api_key_visible
        self.key_entry.config(show="" if self.api_key_visible else "•")
        self.api_key_visibility_button.btn_text = (
            tr("Сховати") if self.api_key_visible else tr("Показати")
        )
        self.api_key_visibility_button._draw()

    def _select_all_api_key(self):
        self.key_entry.selection_range(0, tk.END)
        self.key_entry.icursor(tk.END)
        self.key_entry.focus_set()

    def _show_api_key_context_menu(self, event):
        self.key_entry.focus_set()
        self.key_entry.icursor(f"@{event.x}")
        try:
            self.key_context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.key_context_menu.grab_release()
        return "break"

    def _toggle_quest(self, q_id: str, q_label: str):
        done_list = list(CONFIG.data.get("quests_done") or [])
        if q_id in done_list:
            done_list.remove(q_id)
            is_done = False
        else:
            done_list.append(q_id)
            is_done = True
            self.parent.jump_ticks = 12
        CONFIG.data["quests_done"] = done_list
        CONFIG.save()
        lbl_widget, _ = self.quest_btns[q_id]
        lbl_widget.config(
            text=("✅ " if is_done else "⬜ ") + q_label,
            fg=IOS_TEXT_SECONDARY if is_done else IOS_TEXT_PRIMARY,
        )

    def _on_mic_toggle(self, state: bool):
        self.mic_enabled = state
        self.parent.set_mic_listener(state)

    def save_and_close(self):
        CONFIG.data["api_key"] = self.key_entry.get().strip()
        CONFIG.data["pet_name"] = (self.pet_name_entry.get() or tr("Помічник")).strip()
        CONFIG.data["user_title"] = (self.user_title_entry.get() or tr("друже")).strip()
        CONFIG.data["language"] = self.selected_language
        CONFIG.data["character"] = self.selected_char
        CONFIG.data["voice"] = self.selected_voice
        CONFIG.data["personality"] = self.selected_personality
        CONFIG.data["voice_enabled"] = self.voice_enabled
        CONFIG.data["volume"] = self.volume_val
        CONFIG.data["mic_enabled"] = self.mic_enabled
        CONFIG.data["ram_alert_enabled"] = self.ram_alert_enabled
        CONFIG.data["battery_alert_enabled"] = self.battery_alert_enabled
        CONFIG.data["window_perch_enabled"] = self.window_perch_enabled
        CONFIG.data["walk_enabled"] = self.walk_enabled
        CONFIG.data["media_react_enabled"] = self.media_react_enabled
        CONFIG.data["drone_enabled"] = self.drone_enabled
        CONFIG.data["physics_throw_enabled"] = self.physics_throw_enabled
        CONFIG.save()
        set_language(self.selected_language)
        self.parent.apply_settings()
        self.parent.set_mic_listener(CONFIG.data["mic_enabled"])
        self.close_window()

    def close_window(self):
        if self.win.winfo_exists():
            self.win.destroy()
