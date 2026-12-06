import tkinter as tk
from config.constants import IOS_BG_DEEP, IOS_BLUE, IOS_BLUE_HOVER, IOS_FONT, IOS_GLASS_CARD, IOS_GLASS_DARK, IOS_GREEN
from ui.character import _lerp_hex, draw_ios_squircle

class IOSToggle(tk.Canvas):
    """Фірмовий тумблер iOS 27 із зеленим/блакитним світінням."""

    def __init__(self, parent, initial: bool = True, on_change=None, bg=IOS_GLASS_CARD, active_col=IOS_GREEN):
        super().__init__(parent, width=52, height=30, bg=bg, highlightthickness=0, bd=0, cursor="hand2")
        self.state = bool(initial)
        self.anim_t = 1.0 if self.state else 0.0
        self.on_change = on_change
        self.active_col = active_col
        self.bind("<Button-1>", self.toggle)
        self._draw()

    def toggle(self, event=None):
        self.state = not self.state
        if self.on_change:
            self.on_change(self.state)
        self._animate()

    def _animate(self):
        target = 1.0 if self.state else 0.0
        diff = target - self.anim_t
        if abs(diff) < 0.04:
            self.anim_t = target
            self._draw()
            return
        self.anim_t += diff * 0.34
        self._draw()
        self.after(16, self._animate)

    def _draw(self):
        self.delete("all")
        track_col = _lerp_hex("#2C354D", self.active_col, self.anim_t)
        self.create_oval(2, 2, 28, 28, fill=track_col, outline="")
        self.create_oval(24, 2, 50, 28, fill=track_col, outline="")
        self.create_rectangle(15, 2, 37, 28, fill=track_col, outline="")
        kx = 4 + self.anim_t * 22
        self.create_oval(kx, 4, kx + 22, 26, fill="#FFFFFF", outline="")

class IOSSlider(tk.Canvas):
    """Слайдер гучності в стилі iOS 27 Control Center."""

    def __init__(self, parent, value: float = 0.9, on_change=None, bg=IOS_GLASS_CARD):
        super().__init__(parent, width=320, height=28, bg=bg, highlightthickness=0, bd=0, cursor="hand2")
        self.value = max(0.0, min(1.0, float(value)))
        self.on_change = on_change
        self.hover = False
        self.bind("<Button-1>", self._set_from_x)
        self.bind("<B1-Motion>", self._set_from_x)
        self.bind("<Enter>", lambda e: self._set_hover(True))
        self.bind("<Leave>", lambda e: self._set_hover(False))
        self.bind("<Configure>", lambda e: self._draw())
        self._draw()

    def _set_hover(self, state: bool):
        self.hover = state
        self._draw()

    def _set_from_x(self, event):
        pad = 14
        w = max(1, self.winfo_width() - pad * 2)
        self.value = max(0.0, min(1.0, (event.x - pad) / w))
        self._draw()
        if self.on_change:
            self.on_change(self.value)

    def _draw(self):
        self.delete("all")
        w = self.winfo_width() if self.winfo_width() >= 20 else 320
        pad = 14
        cy = 14
        x0, x1 = pad, w - pad
        fx = x0 + (x1 - x0) * self.value
        self.create_line(x0, cy, x1, cy, fill="#2C354D", width=7, capstyle="round")
        if fx > x0:
            self.create_line(x0, cy, fx, cy, fill=IOS_BLUE, width=7, capstyle="round")
        r = 10 if self.hover else 9
        self.create_oval(fx - r, cy - r, fx + r, cy + r, fill="#FFFFFF", outline="#CBD5E1", width=1)

class IOSPillButton(tk.Canvas):
    """Кнопка-пігулка iOS 27 із плавною зміною відтінку при наведенні."""

    def __init__(
        self,
        parent,
        text: str,
        command=None,
        width: int = 160,
        height: int = 38,
        bg_normal: str = IOS_BLUE,
        bg_hover: str = IOS_BLUE_HOVER,
        fg: str = "#FFFFFF",
        border_col: str = "",
        parent_bg: str = IOS_GLASS_DARK,
    ):
        super().__init__(parent, width=width, height=height, bg=parent_bg, highlightthickness=0, bd=0, cursor="hand2")
        self.btn_text = text
        self.command = command
        self.w = width
        self.h = height
        self.bg_normal = bg_normal
        self.bg_hover = bg_hover
        self.fg = fg
        self.border_col = border_col
        self.hover_t = 0.0
        self.target_t = 0.0
        self.pressed = False

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self._draw()

    def _on_enter(self, e):
        self.target_t = 1.0
        self._anim()

    def _on_leave(self, e):
        self.target_t = 0.0
        self.pressed = False
        self._anim()

    def _on_press(self, e):
        self.pressed = True
        self._draw()

    def _on_release(self, e):
        was_pressed = self.pressed
        self.pressed = False
        self._draw()
        if was_pressed and self.command:
            self.command()

    def _anim(self):
        diff = self.target_t - self.hover_t
        if abs(diff) < 0.05:
            self.hover_t = self.target_t
            self._draw()
            return
        self.hover_t += diff * 0.35
        self._draw()
        self.after(16, self._anim)

    def _draw(self):
        self.delete("all")
        fill = _lerp_hex(self.bg_normal, self.bg_hover, self.hover_t)
        y_off = 1 if self.pressed else 0
        r = (self.h - 4) // 2
        draw_ios_squircle(self, 2, 2 + y_off, self.w - 3, self.h - 3, r, fill=fill, border=self.border_col)
        self.create_text(
            self.w // 2,
            (self.h // 2) + y_off,
            text=self.btn_text,
            fill=self.fg,
            font=(IOS_FONT, 9, "bold"),
        )

class ScrollableTab(tk.Frame):
    def __init__(self, parent, bg=IOS_BG_DEEP):
        super().__init__(parent, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.scrollbar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = tk.Frame(self.canvas, bg=bg)

        self.inner.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.win_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(self.win_id, width=e.width),
        )
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.canvas.bind("<Enter>", self._bind_mousewheel)
        self.canvas.bind("<Leave>", self._unbind_mousewheel)

    def _bind_mousewheel(self, event=None):
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _unbind_mousewheel(self, event=None):
        self.canvas.unbind_all("<MouseWheel>")

    def _on_mousewheel(self, event):
        if self.canvas.winfo_exists():
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
