import random
import tkinter as tk
from PIL import Image, ImageDraw, ImageGrab, ImageTk
from core.config_store import CONFIG
from ui.character import _draw_football

class FootballMiniGame:
    def __init__(self, root: tk.Tk, parent_app):
        self.root = root
        self.parent = parent_app
        self.active = False

        self.win = tk.Toplevel(root)
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        key_col = "#010203"
        self.win.configure(bg=key_col)
        self.win.attributes("-transparentcolor", key_col)
        self.win.withdraw()

        self.size = 44
        self.canvas = tk.Canvas(self.win, width=self.size, height=self.size, bg=key_col, highlightthickness=0, bd=0, cursor="hand2")
        self.canvas.pack()

        self.bx = 300.0
        self.by = 200.0
        self.vx = 4.0
        self.vy = -5.0
        self.rot = 0.0
        self.streak = 0

        self.canvas.bind("<Button-1>", self.kick_with_mouse)
        self.canvas.bind("<Button-3>", lambda e: self.stop())

    def start(self):
        if self.active:
            self.stop()
            return
        self.active = True
        self.streak = 0
        self.bx = self.parent.x_pos + 30
        self.by = self.parent.base_y - 140
        self.vx = random.choice([-4.5, 4.5])
        self.vy = -6.0
        self.win.deiconify()
        self.win.lift()

        default_title = "friend" if CONFIG.data.get("language") == "en" else "друже"
        user = (CONFIG.data.get("user_title") or default_title).strip()
        best = int(CONFIG.data.get("football_best", 0))
        message = (
            f"Game on, {user}! Click the ball to keep it up; right-click to stop. Best: {best}"
            if CONFIG.data.get("language") == "en"
            else f"Матч почався, {user}! Клікай по м'ячу мишкою, а я підстрахую! (ПКМ по м'ячу — стоп). Рекорд: {best}"
        )
        self.parent.thought_bubble.show(
            message,
            int(self.parent.x_pos) + 58,
            int(self.parent.base_y),
            duration_ms=5500,
        )
        self._loop()

    def stop(self):
        self.active = False
        self.win.withdraw()
        best = int(CONFIG.data.get("football_best", 0))
        message = (
            f"Game over! Your best score is {best}. Nice!"
            if CONFIG.data.get("language") == "en"
            else f"Гру завершено! Твій рекорд набивань: {best}. Непогано!"
        )
        self.parent.thought_bubble.show(
            message,
            int(self.parent.x_pos) + 58,
            int(self.parent.base_y),
            duration_ms=4000,
        )

    def kick_with_mouse(self, event=None):
        if not self.active:
            return
        self.vy = random.uniform(-11.5, -8.5)
        self.vx = random.uniform(-6.5, 6.5)
        self.streak += 1
        best = int(CONFIG.data.get("football_best", 0))
        if self.streak > best:
            CONFIG.data["football_best"] = self.streak
            CONFIG.save()
        if self.streak in (5, 10, 20, 30, 50):
            self.parent.jump_ticks = 12
            self.parent.thought_bubble.show(
                f"🔥 Серія {self.streak} ударів поспіль! Краса!",
                int(self.parent.x_pos) + 58,
                int(self.parent.base_y),
                duration_ms=2500,
            )

    def _loop(self):
        if not self.active:
            return
        sw = self.parent.screen_w
        floor_y = self.parent.target_base_y + 72

        self.vy += 0.42
        self.bx += self.vx
        self.by += self.vy
        self.rot += self.vx * 0.08

        if self.bx <= 10:
            self.bx = 10
            self.vx = abs(self.vx) * 0.9
        elif self.bx >= sw - self.size - 10:
            self.bx = sw - self.size - 10
            self.vx = -abs(self.vx) * 0.9

        px = self.parent.x_pos + 58
        py = self.parent.base_y + 58
        if abs((self.bx + 22) - px) < 48 and abs((self.by + 22) - py) < 48 and self.vy > 0:
            self.vy = random.uniform(-11.0, -8.0)
            self.vx = random.uniform(-5.5, 5.5)
            self.streak += 1
            self.parent.jump_ticks = 10
            best = int(CONFIG.data.get("football_best", 0))
            if self.streak > best:
                CONFIG.data["football_best"] = self.streak
                CONFIG.save()

        if self.by >= floor_y:
            self.by = floor_y
            if self.streak > 0:
                best = int(CONFIG.data.get("football_best", 0))
                message = (
                    f"Ball dropped! Streak: {self.streak} | Best: {best}"
                    if CONFIG.data.get("language") == "en"
                    else f"М'яч впав! Серія: {self.streak} | Рекорд: {best}"
                )
                self.parent.thought_bubble.show(
                    message,
                    int(self.parent.x_pos) + 58,
                    int(self.parent.base_y),
                    duration_ms=2800,
                )
            self.streak = 0
            self.vy = -7.2
            self.vx = random.uniform(-3.5, 3.5)

        img = Image.new("RGBA", (self.size, self.size), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        _draw_football(d, 22, 22, 16, self.rot)
        self._ball_photo = ImageTk.PhotoImage(master=self.win, image=img)

        self.canvas.delete("all")
        self.canvas.create_image(22, 22, image=self._ball_photo)
        self.win.geometry(f"{self.size}x{self.size}+{int(self.bx)}+{int(self.by)}")
        self.root.after(28, self._loop)
