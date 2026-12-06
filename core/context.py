import ctypes
import os
from config.constants import CONTEXT_PROFILES, _BROWSER_PROCESSES

def get_windows_ram_info() -> tuple[int, float, float]:
    try:
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        stat = MEMORYSTATUSEX()
        stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
        total_gb = stat.ullTotalPhys / (1024 ** 3)
        avail_gb = stat.ullAvailPhys / (1024 ** 3)
        used_gb = max(0.0, total_gb - avail_gb)
        return int(stat.dwMemoryLoad), round(used_gb, 1), round(total_gb, 1)
    except Exception:
        return 0, 0.0, 0.0

def get_windows_battery_info() -> tuple[int, bool]:
    try:
        class SYSTEM_POWER_STATUS(ctypes.Structure):
            _fields_ = [
                ("ACLineStatus", ctypes.c_byte),
                ("BatteryFlag", ctypes.c_byte),
                ("BatteryLifePercent", ctypes.c_byte),
                ("SystemStatusFlag", ctypes.c_byte),
                ("BatteryLifeTime", ctypes.c_ulong),
                ("BatteryFullLifeTime", ctypes.c_ulong),
            ]

        sps = SYSTEM_POWER_STATUS()
        if ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(sps)):
            pct = min(100, int(sps.BatteryLifePercent))
            plugged = sps.ACLineStatus == 1
            return pct, plugged
    except Exception:
        pass
    return 100, True

def get_foreground_window_info(excluded_hwnds: set[int]) -> tuple[int, int, int, int, int, str] | None:
    try:
        user32 = ctypes.windll.user32
        hwnd = int(user32.GetForegroundWindow() or 0)
        if not hwnd or hwnd in excluded_hwnds or not user32.IsWindowVisible(hwnd):
            return None

        length = user32.GetWindowTextLengthW(hwnd)
        if length <= 0:
            return None
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value.strip()
        skip_titles = ("Program Manager", "Taskbar Helper", "Windows Input Experience", "Search", "Пуск")
        if not title or any(s.lower() == title.lower() for s in skip_titles):
            return None

        class RECT(ctypes.Structure):
            _fields_ = [
                ("left", ctypes.c_long),
                ("top", ctypes.c_long),
                ("right", ctypes.c_long),
                ("bottom", ctypes.c_long),
            ]

        rect = RECT()
        if user32.GetWindowRect(hwnd, ctypes.byref(rect)):
            w = rect.right - rect.left
            h = rect.bottom - rect.top
            eff_top = max(0, rect.top)
            if w >= 280 and h >= 180:
                return hwnd, rect.left, eff_top, rect.right, rect.bottom, title
    except Exception:
        pass
    return None

def get_foreground_window_context(excluded_hwnds: set[int]) -> dict | None:
    try:
        info = get_foreground_window_info(excluded_hwnds)
        if not info:
            return None
        hwnd, left, top, right, bottom, title = info
        user32 = ctypes.windll.user32
        process_id = ctypes.c_ulong()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(process_id))
        process_name = ""
        process_handle = ctypes.windll.kernel32.OpenProcess(
            0x1000, False, process_id.value
        )
        if process_handle:
            try:
                image_path = ctypes.create_unicode_buffer(1024)
                path_length = ctypes.c_ulong(len(image_path))
                if ctypes.windll.kernel32.QueryFullProcessImageNameW(
                    process_handle, 0, image_path, ctypes.byref(path_length)
                ):
                    process_name = os.path.basename(image_path.value).lower()
            finally:
                ctypes.windll.kernel32.CloseHandle(process_handle)
        screen_width, screen_height = get_system_screen_size()
        fullscreen = (
            screen_width > 0
            and screen_height > 0
            and left <= 0
            and top <= 0
            and right >= screen_width - 2
            and bottom >= screen_height - 2
        )
        return {
            "hwnd": hwnd,
            "left": left,
            "top": top,
            "right": right,
            "bottom": bottom,
            "title": title,
            "process": process_name,
            "fullscreen": fullscreen,
        }
    except Exception as exc:
        print(f"[Контекст вікна] {exc}")
        return None

def get_system_screen_size() -> tuple[int, int]:
    try:
        return int(ctypes.windll.user32.GetSystemMetrics(0)), int(
            ctypes.windll.user32.GetSystemMetrics(1)
        )
    except Exception:
        return 0, 0

def classify_context_profile(process_name: str, title: str, fullscreen: bool) -> str:
    process = (process_name or "").lower()
    lowered_title = (title or "").lower()
    if fullscreen:
        return "FOCUS"
    if any(name in process for name in CONTEXT_PROFILES["CODE"]["processes"]):
        return "CODE"
    if any(name in process for name in CONTEXT_PROFILES["DOC"]["processes"]):
        return "DOC"
    if any(name in process for name in CONTEXT_PROFILES["TG"]["processes"]):
        return "TG"
    if any(name in process for name in CONTEXT_PROFILES["TERM"]["processes"]):
        return "TERM"
    if any(browser in process for browser in _BROWSER_PROCESSES):
        if "telegram" in lowered_title:
            return "TG"
        for profile in ("YT", "GH", "STUDY", "SEC"):
            if any(term in lowered_title for term in CONTEXT_PROFILES[profile]["titles"]):
                return profile
        return "WEB"
    return "DESKTOP"

def is_media_playing_windows() -> bool:
    try:
        user32 = ctypes.windll.user32
        found = []
        media_hints = ("youtube", "streamtube", "spotify", "soundcloud", "music", "музика", "фільм", "twitch")
        WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

        def enum_cb(hwnd, lparam):
            if user32.IsWindowVisible(hwnd):
                length = user32.GetWindowTextLengthW(hwnd)
                if length > 2:
                    buf = ctypes.create_unicode_buffer(length + 1)
                    user32.GetWindowTextW(hwnd, buf, length + 1)
                    t = buf.value.lower()
                    if any(h in t for h in media_hints) and "google" not in t[:15]:
                        found.append(t)
                        return False
            return True

        user32.EnumWindows(WNDENUMPROC(enum_cb), 0)
        return len(found) > 0
    except Exception:
        return False
