import ipaddress
import os
import random
import re
import subprocess
import threading
import time
from urllib import parse as urlparse
import webbrowser
from core.context import get_windows_ram_info
from core.memory import LOCAL_BRAIN, mask_sensitive_data
from skills.commands import create_project_code_backup, restore_last_project_code_backup, try_open_app_or_site
from ui.popups import QrPopupWindow
from utils.text import fix_keyboard_layout, generate_secure_password, try_local_math_or_decode

class LocalActionsMixin:
    """LocalActions behavior for the taskbar companion."""

    def fix_clipboard_layout_action(self):
        center_x = int(self.x_pos) + self.sprite_size // 2
        try:
            clip = self.root.clipboard_get().strip()
        except Exception:
            clip = ""
        if not clip:
            self.thought_bubble.show("Скопіюй текст із неправильною розкладкою в буфер!", center_x, int(self.base_y), 4000)
            return
        fixed = fix_keyboard_layout(clip)
        self.root.clipboard_clear()
        self.root.clipboard_append(fixed)
        self._finish_ai_response(f"Виправив розкладку і поклав у буфер: {fixed}", duration_ms=9000)

    def generate_password_action(self):
        pwd = generate_secure_password(16)
        self.root.clipboard_clear()
        self.root.clipboard_append(pwd)
        self._finish_ai_response(f"Згенерував надійний 16-символьний пароль і скопіював у буфер обміну!", duration_ms=8500)

    def generate_qr_from_clipboard(self):
        try:
            clip = self.root.clipboard_get().strip()
        except Exception:
            clip = ""
        if not clip:
            center_x = int(self.x_pos) + self.sprite_size // 2
            self.thought_bubble.show("Спочатку скопіюй посилання чи текст у буфер обміну!", center_x, int(self.base_y), 4500)
            return
        QrPopupWindow(self.root, clip)

    def explain_clipboard_text(self):
        try:
            clip = self.root.clipboard_get().strip()
        except Exception:
            clip = ""
        if not clip:
            center_x = int(self.x_pos) + self.sprite_size // 2
            self.thought_bubble.show("У буфері обміну зараз порожньо. Скопіюй якийсь текст!", center_x, int(self.base_y), 5000)
            return
        local_dec = try_local_math_or_decode("base64 " + clip) if re.fullmatch(r"[A-Za-z0-9+/=]{8,}", clip) else None
        if local_dec and len(clip) % 4 == 0:
            self._finish_ai_response(local_dec, duration_ms=10000)
            return
        self.process_text_input(
            f"Коротко переклади українською або поясни простими словами цей скопійований текст:\n{clip[:1200]}"
        )

    def _inspect_clipboard_locally(self) -> str:
        try:
            clipboard = self.root.clipboard_get().strip()
        except Exception as exc:
            print(f"[Локальна дія: буфер обміну] {exc}")
            return "Не вдалося прочитати буфер обміну."
        if not clipboard:
            return "Буфер обміну порожній."

        url_match = re.search(r"https?://[^\s<>]+", clipboard, re.IGNORECASE)
        if url_match:
            try:
                hostname = urlparse.urlparse(url_match.group(0)).hostname or "невідомий домен"
            except Exception:
                hostname = "невідомий домен"
            return f"У буфері є посилання на {hostname}. Можу відкрити або пояснити його за твоїм запитом."

        ip_match = re.search(r"(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?![\w.])", clipboard)
        if ip_match:
            try:
                address = ipaddress.ip_address(ip_match.group(0))
                return f"Знайшов IPv{address.version}-адресу {address}. Можу допомогти з її перевіркою."
            except ValueError:
                pass

        hash_match = re.fullmatch(r"[a-fA-F0-9]{32}|[a-fA-F0-9]{64}", clipboard)
        if hash_match:
            kind = "MD5" if len(clipboard) == 32 else "SHA-256"
            return f"Схоже на хеш {kind} ({len(clipboard)} символів). Можу підказати локальну дію для нього."

        return (
            f"У буфері текст ({len(clipboard)} символів): "
            f"«{mask_sensitive_data(clipboard).replace(chr(10), ' ')[:120]}». "
            "Можу пояснити або перекласти його."
        )

    def _start_local_health_check(self):
        self.busy = True
        self.gesture_name = "think"
        self.last_interaction_time = time.time()
        center_x = int(self.x_pos) + self.sprite_size // 2
        self.thought_bubble.show(
            "Перевіряю стан системи й мережі локально...",
            center_x,
            int(self.base_y),
            duration_ms=None,
        )

        def worker():
            try:
                pct, used_gb, total_gb = get_windows_ram_info()
                ping_text = "ping недоступний"
                if os.name == "nt":
                    result = subprocess.run(
                        ["ping", "-n", "1", "-w", "1000", "1.1.1.1"],
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        errors="replace",
                        timeout=2.5,
                        check=False,
                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                    )
                    if result.returncode == 0:
                        match = re.search(
                            r"(?:time|час)[=<]\s*([\d.,]+)\s*(?:ms|мс)",
                            result.stdout,
                            re.IGNORECASE,
                        )
                        ping_text = (
                            f"відповідає за {match.group(1).replace(',', '.')} мс"
                            if match else "вузол відповідає"
                        )
                    else:
                        ping_text = "вузол не відповів"
                ram_text = (
                    f"RAM {pct}% ({used_gb}/{total_gb} ГБ)"
                    if total_gb else "показники RAM недоступні"
                )
                reply = f"Стан системи: {ram_text}; ping до 1.1.1.1: {ping_text}."
            except Exception as exc:
                print(f"[Локальна перевірка системи] {exc}")
                reply = "Не вдалося завершити локальну перевірку системи й мережі."
            try:
                self.root.after(
                    0,
                    lambda: self._complete_local_intent("system_health", reply),
                )
            except Exception as exc:
                print(f"[Локальна перевірка системи] Не вдалося повернути результат у tkinter: {exc}")

        threading.Thread(target=worker, daemon=True).start()

    def _complete_local_intent(self, intent: str, reply: str):
        self.busy = False
        if LOCAL_BRAIN is not None:
            try:
                LOCAL_BRAIN.remember_command(intent)
            except Exception as exc:
                print(f"[Локальна пам'ять команд] {exc}")
        self._happy_until = time.time() + 5
        self.gesture_name = "excited"
        self.mode_ticks_left = 45
        self._finish_ai_response(reply, duration_ms=9000)

    def _handle_local_intent(self, text: str, intent: str, target: str) -> str | None:
        try:
            if intent == "system_memory_check_or_clean":
                pct, used_gb, total_gb = get_windows_ram_info()
                process = self.active_context.get("process") or "поточна програма"
                if total_gb:
                    reply = random.choice((
                        f"Оперативна пам’ять зайнята на {pct}% ({used_gb}/{total_gb} ГБ). "
                        f"Активна програма: {process}.",
                        f"Перевірив локально: RAM {pct}% ({used_gb}/{total_gb} ГБ), "
                        f"зараз на передньому плані {process}.",
                    ))
                else:
                    reply = "Не вдалося отримати показники RAM через Windows API."
                if pct >= 88:
                    self._alert_until = time.time() + 4
                    self.gesture_name = "flashlight"
                return reply

            if intent == "code_backup":
                backup_path = create_project_code_backup()
                return f"Зробив локальну резервну копію вихідного коду: {os.path.basename(backup_path)}."

            if intent == "restore_last_backup":
                backup_path = restore_last_project_code_backup()
                return (
                    f"Відновив код із {os.path.basename(backup_path)}. "
                    "Перезапусти асистента, щоб завантажити відновлену версію."
                )

            if intent == "quick_note":
                note = re.sub(
                    r"^\s*(?:занотуй|запиши\s+(?:ідею|нотатк\w*))\s*[:,]?\s*",
                    "",
                    text,
                    flags=re.IGNORECASE,
                ).strip()
                if not note:
                    return "Що саме занотувати? Додай текст ідеї після команди."
                context = self.active_context
                context_text = (
                    f"[{self.context_profile}] {context.get('process', '')}: "
                    f"{context.get('title', '')}"
                ).strip()
                try:
                    clipboard = self.root.clipboard_get().strip()
                except Exception as exc:
                    print(f"[Нотатка] Буфер обміну недоступний: {exc}")
                    clipboard = ""
                if clipboard:
                    context_text += f"; буфер: {mask_sensitive_data(clipboard)[:120]}"
                if LOCAL_BRAIN is None:
                    raise RuntimeError("Локальна пам'ять недоступна.")
                LOCAL_BRAIN.add_note(note, context_text)
                return "Занотував ідею локально разом із контекстом."

            if intent == "clipboard_inspect":
                return self._inspect_clipboard_locally()

            if intent == "open_target":
                reply = try_open_app_or_site(f"відкрий {target}")
                if reply:
                    return reply
                parsed_target = urlparse.urlparse(target.strip())
                if parsed_target.scheme in ("http", "https") and parsed_target.netloc:
                    if webbrowser.open(target.strip()):
                        return "Відкрив посилання у браузері."
                return None

            return None
        except Exception as exc:
            print(f"[Локальна дія {intent}] {exc}; передаю запит Gemini.")
            self._alert_until = time.time() + 3
            return None
