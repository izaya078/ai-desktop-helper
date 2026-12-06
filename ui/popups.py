from datetime import datetime, timedelta
import math
import tkinter as tk
from PIL import Image, ImageDraw, ImageGrab, ImageTk
from config.constants import CONTEXT_PROFILES, IOS_BG_DEEP, IOS_BLUE, IOS_BLUE_HOVER, IOS_CYAN, IOS_FONT, IOS_GLASS_BORDER, IOS_GLASS_CARD, IOS_GLASS_DARK, IOS_GLASS_ELEVATED, IOS_GLASS_HIGHLIGHT, IOS_GREEN, IOS_ORANGE, IOS_PURPLE, IOS_RED, IOS_TEXT_PRIMARY, IOS_TEXT_SECONDARY
from core.context import get_windows_battery_info, get_windows_ram_info
from core.memory import mask_sensitive_data
from ui.character import draw_ios_squircle
from ui.widgets import IOSPillButton
from utils.i18n import tr

class LaserScanOverlay:
    """Напівпрозорий скляний промінь iOS 27, який пробігає по екрану при скануванні."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.win = tk.Toplevel(root)
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        key_col = "#010203"
        self.win.configure(bg=key_col)
        self.win.attributes("-transparentcolor", key_col)
        self.win.attributes("-alpha", 0.72)
        self.win.withdraw()

        self.sw = root.winfo_screenwidth()
        self.sh = root.winfo_screenheight()
        self.canvas = tk.Canvas(self.win, width=self.sw, height=self.sh, bg=key_col, highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)
        self.scan_y = 0

    def run_scan(self, on_complete=None):
        self.sw = self.root.winfo_screenwidth()
        self.sh = self.root.winfo_screenheight()
        self.win.geometry(f"{self.sw}x{self.sh}+0+0")
        self.scan_y = 0
        self.win.deiconify()
        self.win.lift()
        self._step(on_complete)

    def _step(self, on_complete):
        self.canvas.delete("all")
        self.scan_y += max(26, self.sh // 24)
        if self.scan_y >= self.sh:
            self.win.withdraw()
            if on_complete:
                on_complete()
            return
        y = self.scan_y
        self.canvas.create_rectangle(0, max(0, y - 16), self.sw, y, fill="#0A84FF", outline="")
        self.canvas.create_line(0, y, self.sw, y, fill="#5AC8FA", width=3)
        self.win.after(16, lambda: self._step(on_complete))

class IOSActionSheetMenu:
    """Сучасне скляне меню дій у стилі iOS 27 замість стандартного сірого меню Windows."""

    def __init__(self, root: tk.Tk, parent_app):
        self.root = root
        self.parent = parent_app
        self.win = tk.Toplevel(root)
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        self.trans_col = "#010203"
        self.win.configure(bg=self.trans_col)
        self.win.attributes("-transparentcolor", self.trans_col)
        self.win.withdraw()

        self.w = 278
        self.h = 468
        self.canvas = tk.Canvas(self.win, width=self.w, height=self.h, bg=self.trans_col, highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)
        self.win.bind("<FocusOut>", lambda e: self.hide())
        self.win.bind("<Escape>", lambda e: self.hide())
        self.hover_idx = -1
        self.items = []

        self.canvas.bind("<Motion>", self._on_motion)
        self.canvas.bind("<Button-1>", self._on_click)

    def show_at(self, rx: int, ry: int):
        self.items = [
            (tr("💬  Історія діалогу"), IOS_CYAN, self.parent.thought_bubble.toggle),
            (tr("💬  Запитати AI / Калькулятор"), IOS_BLUE, self.parent.open_chat_near_pet),
            (tr("🪟  Застрибнути на верх вікна"), IOS_CYAN, self.parent.jump_to_active_window),
            (tr("👁️  Сканувати та прочитати екран"), IOS_PURPLE, self.parent.summarize_current_screen),
            (tr("📋  Пояснити / декодувати буфер"), IOS_GREEN, self.parent.explain_clipboard_text),
            (tr("🔄  Виправити розкладку (EN↔UA)"), IOS_ORANGE, self.parent.fix_clipboard_layout_action),
            (tr("📑  Історія буфера (5 останніх)"), IOS_CYAN, self.parent.show_clipboard_history_popup),
            (tr("📱  Згенерувати QR-код із буфера"), IOS_ORANGE, self.parent.generate_qr_from_clipboard),
            (tr("🔐  Згенерувати надійний пароль"), IOS_GREEN, self.parent.generate_password_action),
            (tr("⚽  Міні-гра: Пенальті / Матчі"), IOS_BLUE, self.parent.football_game.start),
            (tr("🛸  Увімк./Вимк. Дрона-розвідника"), IOS_PURPLE, self.parent.toggle_drone_companion),
            (tr("🛡️  Режим охоронця столу"), IOS_RED, self.parent.toggle_guard_mode),
            (tr("⚙️  Студія налаштувань iOS 27"), IOS_TEXT_PRIMARY, self.parent.open_settings),
            (tr("✕   Закрити помічника"), IOS_RED, self.parent.quit_app),
        ]
        self.h = 28 + len(self.items) * 32
        self.canvas.config(width=self.w, height=self.h)
        self.hover_idx = -1
        self._redraw()

        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        px = max(12, min(rx - self.w // 2, sw - self.w - 12))
        py = max(12, min(ry - self.h - 8, sh - self.h - 12))
        self.win.geometry(f"{self.w}x{self.h}+{px}+{py}")
        self.win.deiconify()
        self.win.lift()
        self.win.focus_force()

    def hide(self):
        self.win.withdraw()

    def _on_motion(self, event):
        idx = (event.y - 16) // 32
        if not (0 <= idx < len(self.items)):
            idx = -1
        if idx != self.hover_idx:
            self.hover_idx = idx
            self._redraw()

    def _on_click(self, event):
        idx = (event.y - 16) // 32
        self.hide()
        if 0 <= idx < len(self.items):
            _, _, fn = self.items[idx]
            fn()

    def _redraw(self):
        self.canvas.delete("all")
        draw_ios_squircle(
            self.canvas, 2, 2, self.w - 3, self.h - 3, 22,
            fill=IOS_GLASS_DARK, border=IOS_GLASS_BORDER, specular=IOS_GLASS_HIGHLIGHT
        )
        for i, (label, col, _) in enumerate(self.items):
            y0 = 14 + i * 32
            y1 = y0 + 28
            if i == self.hover_idx:
                draw_ios_squircle(self.canvas, 10, y0, self.w - 11, y1, 10, fill=IOS_GLASS_ELEVATED)
            self.canvas.create_text(
                22, (y0 + y1) // 2, text=label, fill=col if i == self.hover_idx else IOS_TEXT_PRIMARY,
                font=(IOS_FONT, 9, "bold"), anchor="w"
            )

class IOSChatCapsulePopup:
    """Скляний чат-бар у стилі iOS 27 iMessage / Spotlight."""

    def __init__(self, root: tk.Tk, parent_app):
        self.root = root
        self.parent = parent_app
        self.win = tk.Toplevel(root)
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        self.trans_col = "#010203"
        self.win.configure(bg=self.trans_col)
        self.win.attributes("-transparentcolor", self.trans_col)
        self.win.withdraw()

        self.w = 406
        self.h = 98
        self.canvas = tk.Canvas(self.win, width=self.w, height=self.h, bg=self.trans_col, highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)
        draw_ios_squircle(
            self.canvas, 2, 2, self.w - 3, self.h - 3, 24,
            fill=IOS_GLASS_DARK, border=IOS_GLASS_BORDER, specular=IOS_GLASS_HIGHLIGHT
        )

        # Поле вводу-капсула
        draw_ios_squircle(self.canvas, 14, 12, self.w - 54, 46, 17, fill=IOS_GLASS_CARD, border="#2E3A59")

        self.entry = tk.Entry(
            self.win,
            bg=IOS_GLASS_CARD,
            fg=IOS_TEXT_PRIMARY,
            insertbackground=IOS_CYAN,
            font=(IOS_FONT, 10, "bold"),
            relief="flat",
            bd=0,
        )
        self.entry.place(x=26, y=19, width=self.w - 92, height=20)
        self.entry.bind("<Return>", self.on_submit)
        self.entry.bind("<Escape>", lambda e: self.hide())

        # Синя кругла кнопка відправки iMessage
        self.canvas.create_oval(self.w - 46, 13, self.w - 14, 45, fill=IOS_BLUE, outline="")
        send_id = self.canvas.create_text(self.w - 30, 29, text="↑", fill="#FFFFFF", font=(IOS_FONT, 12, "bold"))
        self.canvas.tag_bind(send_id, "<Button-1>", self.on_submit)

        # Нижній ряд швидких скляних чіпів iOS
        chips = [
            (tr("👁️ Екран"), IOS_CYAN, 14, 92, self.on_summarize_screen),
            (tr("📋 Буфер"), IOS_GREEN, 112, 92, self.on_explain_clipboard),
            ("🔄 EN↔UA", IOS_ORANGE, 210, 92, self.on_fix_layout),
            (tr("📱 QR-код"), IOS_PURPLE, 308, 84, self.on_make_qr),
        ]
        self.chip_items = []
        for txt, col, cx, cw, cmd in chips:
            draw_ios_squircle(self.canvas, cx, 56, cx + cw, 84, 14, fill=IOS_GLASS_CARD, border="#2C3754")
            tid = self.canvas.create_text(cx + cw // 2, 70, text=txt, fill=col, font=(IOS_FONT, 8, "bold"))
            self.chip_items.append((tid, txt))
            self.canvas.tag_bind(tid, "<Button-1>", lambda e, f=cmd: f())

    def update_language(self):
        for item, source_text in self.chip_items:
            self.canvas.itemconfigure(item, text=tr(source_text))

    def show(self, center_x: int, top_y: int):
        screen_w = self.root.winfo_screenwidth()
        px = max(10, min(center_x - self.w // 2, screen_w - self.w - 10))
        py = max(10, top_y - self.h - 10)
        self.win.geometry(f"{self.w}x{self.h}+{px}+{py}")
        self.win.deiconify()
        self.win.lift()
        self.entry.delete(0, tk.END)
        self.entry.focus_force()

    def hide(self):
        self.win.withdraw()

    def on_submit(self, event=None):
        text = self.entry.get().strip()
        self.hide()
        if text:
            self.parent.process_text_input(text)

    def on_summarize_screen(self):
        self.hide()
        self.parent.summarize_current_screen()

    def on_explain_clipboard(self):
        self.hide()
        self.parent.explain_clipboard_text()

    def on_fix_layout(self):
        self.hide()
        self.parent.fix_clipboard_layout_action()

    def on_make_qr(self):
        self.hide()
        self.parent.generate_qr_from_clipboard()

class ThoughtBubble:
    """Прозора ігрова хмаринка з історією діалогу."""

    def __init__(self, parent_root: tk.Tk):
        self.root = parent_root
        self.win = tk.Toplevel(parent_root)
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        self.trans_col = "#010203"
        self.bubble_fill = "#151B34"
        self.bubble_border = "#38BDF8"
        self.text_color = "#E2E8F0"
        self.win.configure(bg=self.trans_col)
        self.win.attributes("-transparentcolor", self.trans_col)
        self.win.attributes("-alpha", 0.88)
        self._hide_job = None
        self.history = []
        self.current_text = ""
        self.current_profile = "DESKTOP"
        self.profile_indicator = None
        self.collapsed = False
        self._drag_offset = None
        screen_w = parent_root.winfo_screenwidth()
        screen_h = parent_root.winfo_screenheight()
        self.w = max(260, min(440, int(screen_w * 0.48)))
        self.max_h = max(150, min(int(screen_h * 0.5), screen_h - 24))
        self.h = 150
        self.tail_h = 20
        self.canvas = tk.Canvas(
            self.win,
            width=self.w,
            height=self.h,
            bg=self.trans_col,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<ButtonPress-1>", self._start_drag)
        self.canvas.bind("<B1-Motion>", self._drag)

        self.text = tk.Text(
            self.win,
            wrap="word",
            font=("Consolas", 10, "bold"),
            bg=self.bubble_fill,
            fg=self.text_color,
            insertbackground=self.text_color,
            selectbackground="#334155",
            relief="flat",
            bd=0,
            padx=2,
            pady=2,
            height=5,
            state="disabled",
        )
        self.text.tag_configure("user_role", foreground="#34D399", font=("Consolas", 10, "bold"))
        self.text.tag_configure("assistant_role", foreground="#38BDF8", font=("Consolas", 10, "bold"))
        self.text.tag_configure("message", foreground=self.text_color, font=("Consolas", 10, "bold"))
        self.text.bind("<MouseWheel>", self._on_mousewheel)
        self.text.bind("<Button-4>", lambda event: self._scroll_units(-1))
        self.text.bind("<Button-5>", lambda event: self._scroll_units(1))
        self.text.bind("<ButtonPress-1>", self._start_drag, add="+")
        self.text.bind("<B1-Motion>", self._drag, add="+")
        self.win.bind("<Escape>", lambda event: self.hide())
        self._draw()
        self.win.withdraw()

    def _draw(self):
        self.canvas.delete("all")
        face_bottom = self.h - self.tail_h
        radius = 22
        tail_x = self.w // 2
        top_color = (15, 23, 42)
        bottom_color = (30, 27, 75)

        def gradient_color(y):
            ratio = max(0.0, min(1.0, (y - 4) / max(1, self.h - 6)))
            rgb = tuple(
                round(start + (end - start) * ratio)
                for start, end in zip(top_color, bottom_color)
            )
            return "#{:02X}{:02X}{:02X}".format(*rgb)

        for y in range(4, face_bottom - 3):
            inset = 0
            edge_distance = min(y - 4, face_bottom - 4 - y)
            if edge_distance < radius:
                inset = radius - math.sqrt(radius ** 2 - (radius - edge_distance) ** 2)
            fill = gradient_color(y)
            self.canvas.create_rectangle(
                4 + inset, y, self.w - 4 - inset, y + 1,
                fill=fill, outline=fill,
            )
        for y in range(face_bottom - 3, self.h - 1):
            half_width = 17 * (self.h - 2 - y) / max(1, self.tail_h - 1)
            fill = gradient_color(y)
            self.canvas.create_rectangle(
                tail_x - half_width, y, tail_x + half_width, y + 1,
                fill=fill, outline=fill,
            )

        self.canvas.create_polygon(
            tail_x - 17, face_bottom - 3,
            tail_x, self.h - 2,
            tail_x + 17, face_bottom - 3,
            fill="",
            outline=self.bubble_border,
            width=2,
            joinstyle="round",
        )
        points = [
            4 + radius, 4, self.w - 4 - radius, 4,
            self.w - 4, 4, self.w - 4, 4 + radius,
            self.w - 4, face_bottom - radius,
            self.w - 4, face_bottom - 4, self.w - 4 - radius, face_bottom - 4,
            4 + radius, face_bottom - 4,
            4, face_bottom - 4, 4, face_bottom - radius,
            4, 4 + radius, 4, 4,
        ]
        self.canvas.create_polygon(
            points,
            smooth=True,
            splinesteps=12,
            fill="",
            outline=self.bubble_border,
            width=2,
            joinstyle="round",
        )
        self.history_title_item = self.canvas.create_text(
            18, 24, text=tr("ІСТОРІЯ ДІАЛОГУ"),
            fill="#CBD5E1", font=("Consolas", 9, "bold"), anchor="w",
        )
        self.profile_indicator = self.canvas.create_text(
            self.w - 104, 24, text=f"[{self.current_profile}]",
            fill="#7DD3FC", font=("Consolas", 8, "bold"), anchor="center",
        )
        self.collapse_button = self.canvas.create_text(
            self.w - 48, 23, text="_" if not self.collapsed else "+",
            fill="#94A3B8", font=("Consolas", 13, "bold"),
        )
        self.close_button = self.canvas.create_text(
            self.w - 24, 23, text="X",
            fill="#94A3B8", font=("Consolas", 10, "bold"),
        )
        self.canvas.tag_bind(self.collapse_button, "<Button-1>", lambda event: self.toggle_expanded())
        self.canvas.tag_bind(self.close_button, "<Button-1>", lambda event: self.hide())
        for button in (self.collapse_button, self.close_button):
            self.canvas.tag_bind(
                button, "<Enter>",
                lambda event, item=button: self._set_button_hover(item, True),
            )
            self.canvas.tag_bind(
                button, "<Leave>",
                lambda event, item=button: self._set_button_hover(item, False),
            )

    def set_context_profile(self, profile: str):
        try:
            self.current_profile = profile if profile in CONTEXT_PROFILES else "DESKTOP"
            if self.profile_indicator is not None:
                self.canvas.itemconfigure(
                    self.profile_indicator,
                    text=f"[{self.current_profile}]",
                    fill="#64748B" if self.current_profile == "FOCUS" else "#7DD3FC",
                )
        except Exception as exc:
            print(f"[ThoughtBubble] Не вдалося оновити профіль: {exc}")

    def update_language(self):
        self._render()

    def _set_button_hover(self, button, hovered: bool):
        self.canvas.configure(cursor="hand2" if hovered else "arrow")
        self.canvas.itemconfigure(button, fill="#38BDF8" if hovered else "#94A3B8")

    def _start_drag(self, event):
        self._drag_offset = (event.x_root - self.win.winfo_x(), event.y_root - self.win.winfo_y())

    def _drag(self, event):
        if self._drag_offset is None:
            return
        x_offset, y_offset = self._drag_offset
        self.win.geometry(f"+{event.x_root - x_offset}+{event.y_root - y_offset}")

    def _scroll_units(self, units: int):
        self.text.yview_scroll(units, "units")
        return "break"

    def _on_mousewheel(self, event):
        units = int(-event.delta / 120) if event.delta else 0
        if units == 0:
            units = -1 if event.delta > 0 else 1
        return self._scroll_units(units)

    def _render(self):
        follow_tail = self.text.yview()[1] >= 0.98
        old_position = self.text.yview()[0]
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        for role, message in self.history:
            role_tag = "user_role" if role.lower() in ("ти", "користувач") else "assistant_role"
            self.text.insert("end", f"{tr(role)}:\n", role_tag)
            self.text.insert("end", f"{message}\n\n", "message")
        if self.current_text:
            self.text.insert("end", f"{tr('Асистент')}:\n", "assistant_role")
            self.text.insert("end", self.current_text, "message")
        display_lines = self.text.count("1.0", "end-1c", "displaylines")
        display_lines = display_lines[0] if display_lines else 1
        self.text.configure(state="disabled")

        if self.collapsed:
            self.h = 68
            self.text.place_forget()
        else:
            body_max_h = max(50, self.max_h - 78)
            rows = max(3, min(max(3, body_max_h // 18), display_lines + 1))
            self.text.configure(height=rows)
            text_h = rows * 18
            self.h = min(self.max_h, 50 + text_h + self.tail_h)
            self.text.place(x=20, y=42, width=self.w - 40, height=text_h)
        self.canvas.configure(height=self.h)
        self._draw()
        if follow_tail:
            self.text.yview_moveto(1.0)
        else:
            self.text.yview_moveto(old_position)

    def update_position(self, pet_x: int, pet_y: int):
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        pos_x = max(12, min(screen_w - self.w - 12, pet_x - self.w // 2))
        pos_y = pet_y - self.h - 6
        if pos_y < 12:
            pos_y = min(screen_h - self.h - 12, pet_y + 122)
        self.win.geometry(f"{self.w}x{self.h}+{int(pos_x)}+{int(pos_y)}")

    def _present(self, pet_x: int = None, pet_y: int = None):
        if pet_x is None:
            pet_x = self.root.winfo_x() + self.root.winfo_width() // 2
        if pet_y is None:
            pet_y = self.root.winfo_y()
        self._render()
        self.update_position(pet_x, pet_y)
        self.win.deiconify()
        self.win.lift()

    def add_message(self, role: str, text: str, pet_x: int = None, pet_y: int = None):
        if self._hide_job:
            self.root.after_cancel(self._hide_job)
            self._hide_job = None
        self.history.append((role, text))
        self.current_text = ""
        self.collapsed = False
        self._present(pet_x, pet_y)
        self.text.yview_moveto(1.0)

    def show(
        self,
        text: str,
        pet_x: int = None,
        pet_y: int = None,
        duration_ms: int = None,
        record: bool = False,
    ):
        if self._hide_job:
            self.root.after_cancel(self._hide_job)
            self._hide_job = None

        display_text = tr(text)
        if record:
            self.history.append(("Асистент", display_text))
            self.current_text = ""
            self.collapsed = False
        else:
            self.current_text = display_text
        self._present(pet_x, pet_y)
        if record:
            self.text.yview_moveto(1.0)

        if duration_ms and not record:
            self._hide_job = self.root.after(duration_ms, self.hide)

    def toggle_expanded(self):
        self.collapsed = not self.collapsed
        if self.collapsed:
            self.text.place_forget()
            self.h = 68
        else:
            self._render()
        self.canvas.configure(height=self.h)
        self._draw()
        self.update_position(self.root.winfo_x() + self.root.winfo_width() // 2, self.root.winfo_y())

    def toggle(self):
        if self.win.state() == "withdrawn":
            if self._hide_job:
                self.root.after_cancel(self._hide_job)
                self._hide_job = None
            self.collapsed = False
            self._present()
        else:
            self.hide()

    def hide(self):
        if self._hide_job:
            self.root.after_cancel(self._hide_job)
            self._hide_job = None
        self.current_text = ""
        self._drag_offset = None
        self.win.withdraw()

class HoverHudPopup:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.win = tk.Toplevel(root)
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        self.trans_col = "#010203"
        self.win.configure(bg=self.trans_col)
        self.win.attributes("-transparentcolor", self.trans_col)
        self.win.withdraw()

        self.w = 295
        self.h = 52
        self.canvas = tk.Canvas(self.win, width=self.w, height=self.h, bg=self.trans_col, highlightthickness=0, bd=0)
        self.canvas.pack()

    def show_near(self, pet_x: int, pet_y: int):
        self.canvas.delete("all")
        draw_ios_squircle(
            self.canvas, 2, 2, self.w - 3, self.h - 3, 18,
            fill=IOS_GLASS_DARK, border=IOS_GLASS_BORDER, specular=IOS_GLASS_HIGHLIGHT
        )
        now_s = datetime.now().strftime("%H:%M:%S  •  %d.%m.%Y")
        ram_pct, used_gb, _ = get_windows_ram_info()
        bat_pct, plugged = get_windows_battery_info()
        bat_icon = "⚡" if plugged else "🔋"

        self.canvas.create_text(16, 16, text=f"🕒  {now_s}", fill=IOS_CYAN, font=(IOS_FONT, 9, "bold"), anchor="w")
        self.canvas.create_text(
            16, 36, text=f"{bat_icon}  {tr('Заряд')}: {bat_pct}%   •   RAM: {ram_pct}% ({used_gb} {tr('ГБ')})",
            fill=IOS_GREEN, font=(IOS_FONT, 8, "bold"), anchor="w"
        )

        sw = self.root.winfo_screenwidth()
        px = max(10, min(pet_x - self.w // 2, sw - self.w - 10))
        py = max(10, pet_y - self.h - 8)
        self.win.geometry(f"{self.w}x{self.h}+{px}+{py}")
        self.win.deiconify()
        self.win.lift()

    def hide(self):
        self.win.withdraw()

class QrPopupWindow:
    def __init__(self, root: tk.Tk, text_data: str):
        self.win = tk.Toplevel(root)
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        self.win.configure(bg=IOS_BG_DEEP)

        sw = root.winfo_screenwidth()
        sh = root.winfo_screenheight()
        self.win.geometry(f"300x355+{(sw - 300) // 2}+{(sh - 355) // 2}")

        box = tk.Frame(self.win, bg=IOS_GLASS_DARK, highlightbackground=IOS_GLASS_BORDER, highlightthickness=1, padx=16, pady=14)
        box.pack(fill="both", expand=True)

        tk.Label(box, text=tr("📱 Скануй камерою iPhone"), bg=IOS_GLASS_DARK, fg=IOS_CYAN, font=(IOS_FONT, 10, "bold")).pack(pady=(0, 10))

        qr_canvas = tk.Canvas(box, width=220, height=220, bg="#FFFFFF", highlightthickness=0)
        qr_canvas.pack()

        try:
            import qrcode
            qr = qrcode.QRCode(version=None, box_size=6, border=2)
            qr.add_data(mask_sensitive_data(text_data[:400]))
            qr.make(fit=True)
            pil_qr = qr.make_image(fill_color="black", back_color="white").convert("RGB").resize((210, 210), Image.Resampling.NEAREST)
            self._qr_img = ImageTk.PhotoImage(master=self.win, image=pil_qr)
            qr_canvas.create_image(110, 110, image=self._qr_img)
        except Exception:
            qr_canvas.create_text(110, 110, text=tr("Локальний QR-модуль\nнедоступний"), fill="#0F172A", font=(IOS_FONT, 10, "bold"))

        short_txt = text_data[:34] + ("..." if len(text_data) > 34 else "")
        tk.Label(box, text=short_txt, bg=IOS_GLASS_DARK, fg=IOS_TEXT_SECONDARY, font=(IOS_FONT, 8)).pack(pady=(8, 8))

        IOSPillButton(
            box, text=tr("Готово"), command=self.win.destroy, width=130, height=34,
            bg_normal=IOS_BLUE, bg_hover=IOS_BLUE_HOVER, parent_bg=IOS_GLASS_DARK
        ).pack()
