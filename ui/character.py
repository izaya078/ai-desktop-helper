import math
import tkinter as tk
from PIL import Image, ImageDraw, ImageGrab, ImageTk
from config.constants import CHARACTER_PRESETS

def _draw_rounded_box(draw: ImageDraw.ImageDraw, coords, radius: int, fill, outline="#0F1115", width: int = 2):
    x0, y0, x1, y1 = coords
    r = max(1, min(radius, int((x1 - x0) / 2), int((y1 - y0) / 2)))
    if hasattr(draw, "rounded_rectangle"):
        draw.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=fill, outline=outline, width=width)
    else:
        draw.rectangle([x0, y0, x1, y1], fill=fill, outline=outline, width=width)

def _draw_football(draw: ImageDraw.ImageDraw, bx: float, by: float, radius: float, rot_rad: float):
    x0, y0, x1, y1 = bx - radius, by - radius, bx + radius, by + radius
    draw.ellipse([x0, y0, x1, y1], fill="#F8FAFC", outline="#0F1115", width=2)
    draw.pieslice([x0 + 1, y0 + 1, x1 - 1, y1 - 1], start=-35, end=75, fill="#CBD5E1")
    ox = math.cos(rot_rad) * (radius * 0.28)
    oy = math.sin(rot_rad) * (radius * 0.28)
    pr = max(2.2, radius * 0.34)
    draw.ellipse([bx + ox - pr, by + oy - pr, bx + ox + pr, by + oy + pr], fill="#1E293B", outline="#0F1115", width=1)
    for ang in (0.0, 2.1, 4.2):
        a = rot_rad + ang
        px = bx + math.cos(a) * (radius * 0.66)
        py = by + math.sin(a) * (radius * 0.66)
        sr = max(1.6, radius * 0.22)
        draw.ellipse([px - sr, py - sr, px + sr, py + sr], fill="#334155")
    draw.ellipse([bx - radius * 0.42, by - radius * 0.45, bx - radius * 0.15, by - radius * 0.18], fill="#FFFFFF")

def make_helper_frame(
    step: int,
    spin_angle: float = 0.0,
    gesture: str = "idle",
    jump_y: float = 0.0,
    preset_key: str = "classic",
    show_drone: bool = False,
) -> Image.Image:
    pal = CHARACTER_PRESETS.get(preset_key, CHARACTER_PRESETS["classic"])
    size = 116
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    outline_col = None

    if gesture == "talk":
        bob = -2.0 if (step % 4 < 2) else 0.0
    elif gesture == "walk":
        bob = -2.5 if ((step // 2) % 2 == 1) else 0.0
    elif gesture == "juggle":
        bob = -2.0 * max(0.0, math.sin(((step % 28) / 28.0) * 2.0 * math.pi))
    elif gesture in ("dance", "music"):
        bob = -3.0 * abs(math.sin((step / 5.0) * math.pi))
    elif gesture == "boxing":
        bob = -2.2 * abs(math.sin((step / 4.0) * math.pi))
    elif gesture == "workout":
        bob = 2.0 * max(0.0, math.sin((step / 8.0) * math.pi))
    elif gesture == "meditate":
        bob = -7.5 + 3.0 * math.sin(step * 0.14)
    elif gesture == "sleep":
        bob = 1.5 * math.sin(step * 0.1)
    elif gesture == "sit":
        bob = -0.7 * math.sin(step * 0.16)
    elif gesture == "drag":
        bob = -4.0 + 1.5 * math.sin(step * 0.6)
    elif gesture == "idle":
        bob = -0.8 + 0.8 * math.sin(step * 0.1)
    elif gesture == "listening":
        bob = -0.5 + 0.6 * math.sin(step * 0.12)
    else:
        bob = 0.0

    y = bob + jump_y
    cx = 52.0

    if gesture not in ("drag", "sit"):
        shadow_scale = 0.65 if gesture == "meditate" else max(0.55, 1.0 - abs(jump_y) / 28.0)
        sw = 22.0 * shadow_scale
        draw.ellipse([cx - sw, 95, cx + sw, 101], fill="#111827")

    # Ноги
    if gesture == "sit":
        sw_l = math.sin(step * 0.28) * 6.0
        sw_r = -math.sin(step * 0.28) * 6.0
        _draw_rounded_box(draw, [39, 69 + y, 52, 76 + y], 3, fill=pal["pants"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [52, 69 + y, 65, 76 + y], 3, fill=pal["pants"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [44 + sw_l * 0.5, 74 + y, 52 + sw_l * 0.5, 93 + y], 3, fill=pal["pants"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [43 + sw_l * 0.5, 92 + y, 56 + sw_l * 0.5, 98 + y], 3, fill="#F8FAFC", outline=outline_col, width=2)
        _draw_rounded_box(draw, [57 + sw_r * 0.5, 74 + y, 65 + sw_r * 0.5, 93 + y], 3, fill=pal["pants"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [56 + sw_r * 0.5, 92 + y, 69 + sw_r * 0.5, 98 + y], 3, fill="#F8FAFC", outline=outline_col, width=2)
    elif gesture == "drag":
        kick_l = math.sin(step * 0.75) * 6.5
        kick_r = -math.sin(step * 0.75) * 6.5
        lx0, lx1 = 38.0 + kick_l * 0.5, 46.0 + kick_l * 0.5
        ly_bot = 89 + y + abs(kick_l) * 0.4
        _draw_rounded_box(draw, [lx0, 70 + y, lx1, ly_bot], 4, fill=pal["pants"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [lx0 - 2, ly_bot - 1, lx1 + 4, ly_bot + 6], 3, fill="#F8FAFC", outline=outline_col, width=2)
        rx0, rx1 = 56.0 + kick_r * 0.5, 64.0 + kick_r * 0.5
        ry_bot = 89 + y + abs(kick_r) * 0.4
        _draw_rounded_box(draw, [rx0, 70 + y, rx1, ry_bot], 4, fill=pal["pants"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [rx0 - 1, ry_bot - 1, rx1 + 5, ry_bot + 6], 3, fill="#F8FAFC", outline=outline_col, width=2)
    elif gesture == "meditate":
        _draw_rounded_box(draw, [31, 71 + y, 54, 79 + y], 4, fill=pal["pants"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [49, 71 + y, 72, 79 + y], 4, fill=pal["pants"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [33, 75 + y, 42, 81 + y], 3, fill="#F8FAFC", outline=outline_col, width=2)
        _draw_rounded_box(draw, [61, 75 + y, 70, 81 + y], 3, fill="#F8FAFC", outline=outline_col, width=2)
    else:
        if gesture == "walk":
            swing = 5.5 if ((step // 2) % 2 == 1) else -5.5
            kick_lift = 0.0
        elif gesture in ("dance", "boxing"):
            swing = math.sin((step / 4.5) * math.pi) * 5.5
            kick_lift = -3.0 if ((step // 5) % 2 == 0) else 0.0
        elif gesture == "juggle":
            swing = 0.0
            t_j = (step % 28) / 28.0
            kick_lift = -11.5 * math.sin(((t_j - 0.45) / 0.40) * math.pi) if 0.45 <= t_j <= 0.85 else 0.0
        else:
            swing = 0.0
            kick_lift = 0.0

        lx0, lx1 = 40.0 + swing * 0.4, 48.0 + swing * 0.4
        _draw_rounded_box(draw, [lx0, 70 + y, lx1, 88 + y + swing * 0.4], 4, fill=pal["pants"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [lx0 - 1, 87 + y + swing * 0.4, lx1 + 5, 94 + y + swing * 0.4], 3, fill="#F8FAFC", outline=outline_col, width=2)
        draw.rectangle([lx0, 92 + y + swing * 0.4, lx1 + 4, 94 + y + swing * 0.4], fill=pal["accent"])

        rx0, rx1 = 55.0 - swing * 0.4, 63.0 - swing * 0.4
        ry_bot = 88 + y - swing * 0.4 + kick_lift
        _draw_rounded_box(draw, [rx0, 70 + y, rx1, ry_bot], 4, fill=pal["pants"], outline=outline_col, width=2)
        _draw_rounded_box(
            draw,
            [rx0 - 1 + (-kick_lift * 0.32), ry_bot - 1, rx1 + 6 + (-kick_lift * 0.32), ry_bot + 6],
            3,
            fill="#F8FAFC",
            outline=outline_col,
            width=2,
        )
        draw.rectangle(
            [rx0 + (-kick_lift * 0.32), ry_bot + 4, rx1 + 5 + (-kick_lift * 0.32), ry_bot + 6],
            fill=pal["accent"],
        )

    # Торс
    _draw_rounded_box(draw, [36, 48 + y, 67, 73 + y], 6, fill=pal["shirt"], outline=outline_col, width=2)
    _draw_rounded_box(draw, [38, 49 + y, 65, 73 + y], 5, fill=pal["jacket"], outline=outline_col, width=2)
    draw.polygon([(46, 49 + y), (51, 55 + y), (56, 49 + y)], fill=pal["shirt"], outline=outline_col)
    draw.polygon(
        [(50, 53 + y), (52, 53 + y), (53.5, 67 + y), (51, 70.5 + y), (48.5, 67 + y)],
        fill=pal["tie"],
        outline=outline_col,
    )

    # Руки та реквізит
    if gesture == "sit":
        _draw_rounded_box(draw, [30, 52 + y, 38, 69 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [30, 68 + y, 38, 74 + y], 3, fill="#F1C29B", outline=outline_col, width=2)
        _draw_rounded_box(draw, [65, 52 + y, 73, 69 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [65, 68 + y, 73, 74 + y], 3, fill="#F1C29B", outline=outline_col, width=2)
    elif gesture == "drag":
        flap = math.sin(step * 0.8) * 3.5
        _draw_rounded_box(draw, [26, 36 + y + flap, 35, 53 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [25, 29 + y + flap, 32, 37 + y + flap], 3, fill="#F1C29B", outline=outline_col, width=2)
        _draw_rounded_box(draw, [68, 36 + y - flap, 77, 53 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [71, 29 + y - flap, 78, 37 + y - flap], 3, fill="#F1C29B", outline=outline_col, width=2)
    elif gesture == "read":
        _draw_rounded_box(draw, [30, 51 + y, 38, 63 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [65, 51 + y, 73, 63 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [37, 54 + y, 69, 68 + y], 3, fill="#B45309", outline=outline_col, width=2)
        draw.polygon([(39, 53 + y), (53, 55 + y), (53, 66 + y), (39, 64 + y)], fill="#FEF3C7", outline="#0F1115")
        draw.polygon([(53, 55 + y), (67, 53 + y), (67, 64 + y), (53, 66 + y)], fill="#FFFBEB", outline="#0F1115")
        _draw_rounded_box(draw, [35, 59 + y, 41, 64 + y], 2, fill="#F1C29B", outline=outline_col, width=2)
        _draw_rounded_box(draw, [65, 59 + y, 71, 64 + y], 2, fill="#F1C29B", outline=outline_col, width=2)
    elif gesture == "phone":
        _draw_rounded_box(draw, [30, 50 + y, 38, 63 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [30, 62 + y, 37, 68 + y], 3, fill="#F1C29B", outline=outline_col, width=2)
        _draw_rounded_box(draw, [64, 49 + y, 72, 60 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [67, 40 + y, 77, 56 + y], 3, fill="#0F172A", outline=outline_col, width=2)
        draw.rectangle([69, 42 + y, 75, 54 + y], fill=pal["accent"])
        _draw_rounded_box(draw, [65, 50 + y, 71, 56 + y], 2, fill="#F1C29B", outline=outline_col, width=2)
    elif gesture == "coffee":
        sip = -5.5 if ((step // 14) % 3 == 1) else 0.0
        _draw_rounded_box(draw, [29, 50 + y, 36, 65 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [29, 64 + y, 36, 70 + y], 3, fill="#F1C29B", outline=outline_col, width=2)
        _draw_rounded_box(draw, [64, 48 + y + sip, 72, 60 + y + sip], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [66, 44 + y + sip, 77, 55 + y + sip], 2, fill="#F8FAFC", outline=outline_col, width=2)
        draw.arc([75, 46 + y + sip, 80, 53 + y + sip], start=-90, end=90, fill="#0F1115", width=2)
        _draw_rounded_box(draw, [64, 48 + y + sip, 70, 54 + y + sip], 2, fill="#F1C29B", outline=outline_col, width=2)
        steam_off = (step // 4) % 5
        draw.line([(69, 42 + y + sip - steam_off), (71, 38 + y + sip - steam_off)], fill="#CBD5E1", width=2)
    elif gesture == "workout":
        curl = math.sin((step / 8.0) * math.pi)
        hand_y = 63 + y - curl * 14.0
        _draw_rounded_box(draw, [29, 50 + y, 36, 65 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [29, 64 + y, 36, 70 + y], 3, fill="#F1C29B", outline=outline_col, width=2)
        _draw_rounded_box(draw, [65, 50 + y, 73, max(54 + y, hand_y + 4)], 3, fill=pal["jacket"], outline=outline_col, width=2)
        draw.line([(65, hand_y), (81, hand_y)], fill="#475569", width=3)
        _draw_rounded_box(draw, [63, hand_y - 4, 67, hand_y + 4], 1, fill="#0F172A", outline="#0F1115", width=1)
        _draw_rounded_box(draw, [79, hand_y - 4, 83, hand_y + 4], 1, fill="#0F172A", outline="#0F1115", width=1)
        _draw_rounded_box(draw, [69, hand_y - 3, 76, hand_y + 3], 2, fill="#F1C29B", outline=outline_col, width=2)
    elif gesture == "laptop":
        type_l = -2 if (step % 4 < 2) else 0
        type_r = 0 if (step % 4 < 2) else -2
        _draw_rounded_box(draw, [30, 51 + y, 38, 62 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [65, 51 + y, 73, 62 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [38, 62 + y, 70, 66 + y], 2, fill="#334155", outline=outline_col, width=2)
        draw.polygon([(42, 62 + y), (46, 48 + y), (74, 48 + y), (70, 62 + y)], fill="#1E293B", outline=outline_col)
        draw.polygon([(45, 60 + y), (48, 50 + y), (71, 50 + y), (68, 60 + y)], fill=pal["accent"])
        _draw_rounded_box(draw, [37, 59 + y + type_l, 43, 64 + y + type_l], 2, fill="#F1C29B", outline=outline_col, width=2)
        _draw_rounded_box(draw, [58, 59 + y + type_r, 64, 64 + y + type_r], 2, fill="#F1C29B", outline=outline_col, width=2)
    elif gesture == "gaming":
        shake = -1 if (step % 6 < 3) else 1
        _draw_rounded_box(draw, [30, 51 + y, 38, 62 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [65, 51 + y, 73, 62 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [39, 55 + y + shake, 65, 64 + y + shake], 4, fill="#1E293B", outline=outline_col, width=2)
        draw.ellipse([43, 57 + y + shake, 47, 61 + y + shake], fill="#38BDF8")
        draw.ellipse([57, 57 + y + shake, 61, 61 + y + shake], fill="#EF4444")
    elif gesture == "music":
        _draw_rounded_box(draw, [30, 50 + y, 37, 65 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [66, 50 + y, 73, 65 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        note_y = 20 + y - ((step // 3) % 7)
        draw.ellipse([78, note_y + 5, 83, note_y + 9], fill=pal["accent"], outline="#0F1115")
        draw.line([(82, note_y + 7), (82, note_y), (86, note_y + 2)], fill=pal["accent"], width=2)
    elif gesture == "binoculars":
        _draw_rounded_box(draw, [31, 46 + y, 39, 58 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [64, 46 + y, 72, 58 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [42, 32 + y, 52, 41 + y], 3, fill="#1E293B", outline=outline_col, width=2)
        _draw_rounded_box(draw, [52, 32 + y, 62, 41 + y], 3, fill="#1E293B", outline=outline_col, width=2)
        draw.ellipse([44, 34 + y, 50, 39 + y], fill=pal["accent"])
        draw.ellipse([54, 34 + y, 60, 39 + y], fill=pal["accent"])
    elif gesture == "boxing":
        punch = math.sin(step * 0.85) * 7.0
        _draw_rounded_box(draw, [29, 48 + y, 37, 60 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [64, 48 + y, 74 + max(0, punch), 58 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        draw.ellipse([32 - max(0, -punch), 47 + y, 43 - max(0, -punch), 57 + y], fill="#DC2626", outline="#0F1115", width=2)
        draw.ellipse([68 + max(0, punch), 45 + y, 80 + max(0, punch), 56 + y], fill="#DC2626", outline="#0F1115", width=2)
    elif gesture == "meditate":
        _draw_rounded_box(draw, [28, 52 + y, 36, 68 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [67, 52 + y, 75, 68 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        r_aura = 3 + (step % 6) * 0.5
        draw.ellipse([22 - r_aura, 66 + y - r_aura, 22 + r_aura, 66 + y + r_aura], outline=pal["accent"], width=1)
        draw.ellipse([81 - r_aura, 66 + y - r_aura, 81 + r_aura, 66 + y + r_aura], outline=pal["accent"], width=1)
    elif gesture == "burger":
        bite = -4.0 if ((step // 10) % 2 == 1) else 0.0
        _draw_rounded_box(draw, [29, 50 + y, 36, 65 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [64, 48 + y + bite, 72, 60 + y + bite], 3, fill=pal["jacket"], outline=outline_col, width=2)
        bx, by = 68, 43 + y + bite
        _draw_rounded_box(draw, [bx, by, bx + 13, by + 4], 2, fill="#D97706", outline="#0F1115", width=1)
        draw.rectangle([bx, by + 4, bx + 13, by + 6], fill="#22C55E")
        draw.rectangle([bx, by + 6, bx + 13, by + 9], fill="#78350F")
        _draw_rounded_box(draw, [bx, by + 9, bx + 13, by + 12], 2, fill="#F59E0B", outline="#0F1115", width=1)
    elif gesture == "sleep":
        _draw_rounded_box(draw, [29, 50 + y, 36, 65 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [66, 50 + y, 73, 65 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        z_off = (step // 4) % 8
        draw.text((70, 14 + y - z_off), "Z", fill=pal["accent"])
        draw.text((78, 8 + y - z_off), "z", fill="#94A3B8")
    elif gesture == "flashlight":
        _draw_rounded_box(draw, [29, 50 + y, 36, 65 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [64, 50 + y, 73, 60 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [68, 51 + y, 79, 56 + y], 2, fill="#334155", outline="#0F1115", width=1)
        draw.polygon([(79, 51 + y), (108, 42 + y), (108, 65 + y), (79, 56 + y)], fill="#FEF08A")
    elif gesture == "camera":
        _draw_rounded_box(draw, [31, 47 + y, 39, 58 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [64, 47 + y, 72, 58 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [43, 39 + y, 61, 50 + y], 3, fill="#1E293B", outline=outline_col, width=2)
        draw.ellipse([48, 41 + y, 56, 48 + y], fill=pal["accent"], outline="#0F1115")
        if step % 24 < 3:
            draw.ellipse([54, 29 + y, 68, 43 + y], fill="#FEF9C3")
    elif gesture == "magic":
        _draw_rounded_box(draw, [29, 50 + y, 36, 65 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [64, 48 + y, 73, 59 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        orb_r = 5.5 + math.sin(step * 0.4) * 1.5
        ox, oy = 76, 39 + y
        draw.ellipse([ox - orb_r - 2, oy - orb_r - 2, ox + orb_r + 2, oy + orb_r + 2], outline="#FFFFFF", width=1)
        draw.ellipse([ox - orb_r, oy - orb_r, ox + orb_r, oy + orb_r], fill=pal["accent"], outline="#0F1115")
    elif gesture == "salute":
        _draw_rounded_box(draw, [29, 50 + y, 36, 65 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [65, 36 + y, 73, 53 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [61, 29 + y, 69, 36 + y], 2, fill="#F1C29B", outline=outline_col, width=2)
    elif gesture in ("dance", "think"):
        if gesture == "dance":
            beat = math.sin((step / 5.0) * math.pi)
            arm_l = -10.0 * max(0.0, beat)
            arm_r = -10.0 * max(0.0, -beat)
            _draw_rounded_box(draw, [28, 46 + y + arm_l, 36, 61 + y + arm_l], 3, fill=pal["jacket"], outline=outline_col, width=2)
            _draw_rounded_box(draw, [66, 46 + y + arm_r, 74, 61 + y + arm_r], 3, fill=pal["jacket"], outline=outline_col, width=2)
        else:
            _draw_rounded_box(draw, [29, 50 + y, 36, 65 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
            _draw_rounded_box(draw, [62, 47 + y, 71, 60 + y], 3, fill=pal["jacket"], outline=outline_col, width=2)
            _draw_rounded_box(draw, [55, 41 + y, 63, 47 + y], 3, fill="#F1C29B", outline=outline_col, width=2)
            q_y = 14 + y - ((step // 5) % 3)
            draw.arc([72, q_y, 79, q_y + 7], start=180, end=45, fill=pal["accent"], width=2)
            draw.ellipse([74, q_y + 9, 77, q_y + 12], fill=pal["accent"])
    else:
        arm_l = -3 if (gesture == "walk" and (step // 2) % 2 == 1) else 0
        arm_r = 3 if (gesture == "walk" and (step // 2) % 2 == 1) else 0
        if gesture == "juggle":
            bal = 4.0 * math.sin(((step % 28) / 28.0) * math.pi)
            arm_l, arm_r = -bal, bal
        _draw_rounded_box(draw, [29, 50 + y + arm_l, 36, 65 + y + arm_l], 3, fill=pal["jacket"], outline=outline_col, width=2)
        _draw_rounded_box(draw, [29, 64 + y + arm_l, 36, 70 + y + arm_l], 3, fill="#F1C29B", outline=outline_col, width=2)
        if gesture == "wave":
            w_off = -6 if ((step // 3) % 2 == 0) else 1
            _draw_rounded_box(draw, [66, 40 + y + w_off, 74, 51 + y + w_off], 3, fill=pal["jacket"], outline=outline_col, width=2)
            _draw_rounded_box(draw, [72, 32 + y + w_off, 79, 42 + y + w_off], 3, fill="#F1C29B", outline=outline_col, width=2)
        else:
            _draw_rounded_box(draw, [66, 50 + y + arm_r, 73, 65 + y + arm_r], 3, fill=pal["jacket"], outline=outline_col, width=2)
            _draw_rounded_box(draw, [66, 64 + y + arm_r, 73, 70 + y + arm_r], 3, fill="#F1C29B", outline=outline_col, width=2)

    # Шия та голова
    draw.rectangle([47, 44 + y, 55, 49 + y], fill="#DDA578", outline=outline_col, width=2)
    _draw_rounded_box(draw, [37, 25 + y, 66, 47 + y], 9, fill="#F3C59E", outline=outline_col, width=2)
    draw.ellipse([40, 37 + y, 44, 40 + y], fill="#F29E88")
    draw.ellipse([58, 37 + y, 62, 40 + y], fill="#F29E88")

    # Очі
    if gesture == "petted":
        draw.arc([40, 31 + y, 46, 36 + y], start=180, end=360, fill="#0F1115", width=2)
        draw.arc([56, 31 + y, 62, 36 + y], start=180, end=360, fill="#0F1115", width=2)
    elif gesture == "drag":
        draw.ellipse([40, 32 + y, 46, 38 + y], fill="#FFFFFF", outline="#0F1115", width=1)
        draw.ellipse([56, 32 + y, 62, 38 + y], fill="#FFFFFF", outline="#0F1115", width=1)
        draw.ellipse([42, 34 + y, 45, 37 + y], fill="#0F1115")
        draw.ellipse([58, 34 + y, 61, 37 + y], fill="#0F1115")
    elif gesture in ("sleep", "meditate"):
        draw.arc([40, 33 + y, 46, 37 + y], start=0, end=180, fill="#0F1115", width=2)
        draw.arc([56, 33 + y, 62, 37 + y], start=0, end=180, fill="#0F1115", width=2)
    else:
        eye_dy = 2 if gesture in ("read", "phone", "laptop", "gaming") else (-1 if gesture == "think" else 0)
        blink = gesture in ("idle", "listening") and step % 72 < 6
        if blink:
            draw.line([(40, 35 + y), (46, 35 + y)], fill="#0F1115", width=2)
            draw.line([(56, 35 + y), (62, 35 + y)], fill="#0F1115", width=2)
        else:
            gaze_x = -1 if gesture == "listening" else (1 if (step // 30) % 4 == 1 else 0)
            draw.line([(41, 31 + y), (45, 31 + y)], fill="#0F1115", width=2)
            draw.line([(57, 31 + y), (61, 31 + y)], fill="#0F1115", width=2)
            draw.ellipse([41 + gaze_x, 33 + y + eye_dy, 45 + gaze_x, 37 + y + eye_dy], fill="#0F1115")
            draw.ellipse([57 + gaze_x, 33 + y + eye_dy, 61 + gaze_x, 37 + y + eye_dy], fill="#0F1115")
            draw.ellipse([42 + gaze_x, 33 + y + eye_dy, 43 + gaze_x, 34 + y + eye_dy], fill="#FFFFFF")
            draw.ellipse([58 + gaze_x, 33 + y + eye_dy, 59 + gaze_x, 34 + y + eye_dy], fill="#FFFFFF")

    if preset_key in ("cyber", "hacker", "synthwave", "gold_cyber") and gesture not in ("drag", "binoculars"):
        draw.rectangle([39, 32 + y, 47, 37 + y], outline=pal["accent"], width=1)
        draw.rectangle([55, 32 + y, 63, 37 + y], outline=pal["accent"], width=1)
        draw.line([(47, 34 + y), (55, 34 + y)], fill=pal["accent"], width=1)

    # Рот
    if gesture == "drag":
        draw.ellipse([48, 39 + y, 54, 44 + y], fill="#0F1115")
        draw.ellipse([49, 41 + y, 53, 43 + y], fill="#FB7185")
    elif gesture == "talk":
        m_phase = (step // 2) % 3
        if m_phase == 0:
            _draw_rounded_box(draw, [47, 39 + y, 55, 43 + y], 2, fill="#0F1115", outline="#0F1115", width=1)
            draw.rectangle([49, 40 + y, 53, 42 + y], fill="#FB7185")
        elif m_phase == 1:
            draw.line([(47, 40 + y), (55, 40 + y)], fill="#0F1115", width=2)
        else:
            _draw_rounded_box(draw, [48, 39 + y, 54, 42 + y], 2, fill="#0F1115", outline="#0F1115", width=1)
    elif gesture in ("excited", "juggle", "dance", "gaming", "sit", "petted"):
        draw.arc([47, 38 + y, 55, 43 + y], start=0, end=180, fill="#0F1115", width=2)
    else:
        draw.line([(48, 40 + y), (54, 40 + y)], fill="#0F1115", width=2)
    if gesture == "listening":
        draw.arc([68, 28 + y, 76, 43 + y], start=285, end=75, fill=pal["accent"], width=2)
        draw.arc([70, 25 + y, 81, 46 + y], start=285, end=75, fill=pal["accent"], width=1)

    # Зачіска
    draw.polygon(
        [
            (35, 31 + y), (37, 20 + y), (44, 16 + y), (52, 15 + y),
            (61, 18 + y), (67, 26 + y), (67, 34 + y), (62, 33 + y),
            (59, 27 + y), (54, 31 + y), (49, 26 + y), (43, 30 + y), (38, 31 + y),
        ],
        fill=pal["hair"],
        outline=outline_col,
    )

    if gesture == "music":
        draw.arc([34, 14 + y, 69, 42 + y], start=180, end=360, fill="#1E293B", width=3)
        _draw_rounded_box(draw, [32, 28 + y, 38, 39 + y], 3, fill=pal["accent"], outline="#0F1115", width=2)
        _draw_rounded_box(draw, [65, 28 + y, 71, 39 + y], 3, fill=pal["accent"], outline="#0F1115", width=2)

    if gesture == "juggle":
        t_j = (step % 28) / 28.0
        arc = math.sin(t_j * math.pi)
        ball_r = 7.6
        ball_x = rx1 + 11.0 + math.sin(t_j * math.pi * 2.0) * 2.0
        ball_y = (86.0 + y) - arc * 28.0
        draw.ellipse([ball_x - 6, 95, ball_x + 6, 99], fill="#111827")
        _draw_football(draw, ball_x, ball_y, ball_r, rot_rad=t_j * 2.2 * math.pi)

    # Міні-дрон розвідник поруч із персонажем
    if show_drone:
        dx = 16.0 + math.sin(step * 0.14) * 5.0
        dy = 18.0 + math.cos(step * 0.22) * 4.5
        prop_w = 5.0 if (step % 2 == 0) else 2.0
        draw.line([(dx - 6 - prop_w, dy - 4), (dx - 6 + prop_w, dy - 4)], fill="#94A3B8", width=2)
        draw.line([(dx + 6 - prop_w, dy - 4), (dx + 6 + prop_w, dy - 4)], fill="#94A3B8", width=2)
        _draw_rounded_box(draw, [dx - 7, dy - 2, dx + 7, dy + 5], 3, fill="#1E293B", outline=pal["accent"], width=1)
        eye_col = "#30D158" if ((step // 6) % 2 == 0) else pal["accent"]
        draw.ellipse([dx - 2, dy, dx + 2, dy + 3], fill=eye_col)

    if spin_angle != 0.0:
        img = img.rotate(-spin_angle, resample=Image.Resampling.BICUBIC, expand=False)

    return img

def _lerp_hex(c1: str, c2: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    r = int(r1 + (r2 - r1) * t)
    g = int(g1 + (g2 - g1) * t)
    b = int(b1 + (b2 - b1) * t)
    return f"#{r:02x}{g:02x}{b:02x}"

def draw_ios_squircle(canvas: tk.Canvas, x0: int, y0: int, x1: int, y1: int, r: int, fill: str, border: str = "", specular: str = ""):
    """Малює плавний скляний прямокутник у стилі iOS 27 із відблиском на верхній грані."""
    r = max(2, min(r, (x1 - x0) // 2, (y1 - y0) // 2))
    canvas.create_rectangle(x0 + r, y0, x1 - r, y1, fill=fill, outline="")
    canvas.create_rectangle(x0, y0 + r, x1, y1 - r, fill=fill, outline="")
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=fill, outline="")
    if border:
        canvas.create_arc(x0, y0, x0 + 2 * r, y0 + 2 * r, start=90, extent=90, style="arc", outline=border, width=1)
        canvas.create_arc(x1 - 2 * r, y0, x1, y0 + 2 * r, start=0, extent=90, style="arc", outline=border, width=1)
        canvas.create_arc(x0, y1 - 2 * r, x0 + 2 * r, y1, start=180, extent=90, style="arc", outline=border, width=1)
        canvas.create_arc(x1 - 2 * r, y1 - 2 * r, x1, y1, start=270, extent=90, style="arc", outline=border, width=1)
        canvas.create_line(x0 + r, y0, x1 - r, y0, fill=specular or border, width=1)
        canvas.create_line(x0 + r, y1, x1 - r, y1, fill=border, width=1)
        canvas.create_line(x0, y0 + r, x0, y1 - r, fill=border, width=1)
        canvas.create_line(x1, y0 + r, x1, y1 - r, fill=border, width=1)
