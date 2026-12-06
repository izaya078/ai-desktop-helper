import json
import os
import random
import time
from config.constants import DEFAULT_CONFIG
from config.paths import CONFIG_PATH, MEMORY_PATH, REMINDERS_PATH
from utils.i18n import set_language

class AppConfig:
    def __init__(self, path: str = CONFIG_PATH):
        self.path = path
        self.data = dict(DEFAULT_CONFIG)
        self.load()

    def load(self):
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                if isinstance(loaded, dict):
                    self.data.update(loaded)
                else:
                    raise ValueError("Settings file must contain a JSON object.")
            except (OSError, json.JSONDecodeError, ValueError) as exc:
                print(f"[Settings] Could not load {self.path}: {exc}")
        self.data["model"] = "gemini-3.5-flash-lite"
        self.data["language"] = "en" if self.data.get("language") == "en" else "uk"
        set_language(self.data["language"])
        voice_language = "en" if str(self.data.get("voice", "")).startswith(("guy_", "jenny_")) else "uk"
        if voice_language != self.data["language"] or self.data.get("voice") not in {
            "ostap_energetic", "polina_friendly", "guy_friendly", "jenny_friendly"
        }:
            self.data["voice"] = (
                "guy_friendly" if self.data["language"] == "en" else "ostap_energetic"
            )
        if not os.path.exists(self.path):
            self.save()

    def save(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except OSError as exc:
            print(f"[Settings] Could not save {self.path}: {exc}")
            raise

    def get_api_key(self) -> str:
        for env_name in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
            val = (os.environ.get(env_name) or "").strip()
            if val:
                return val
        key = (self.data.get("api_key") or "").strip()
        if key:
            return key
        return ""

CONFIG = AppConfig()

class ReminderStore:
    def __init__(self, path: str = REMINDERS_PATH):
        self.path = path
        self.items = []
        self.load()

    def load(self):
        try:
            if os.path.exists(self.path):
                with open(self.path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list):
                    self.items = data
        except Exception:
            self.items = []

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.items, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def add(self, text: str, mode_label: str, trigger_ts: float, repeat_sec: int = 0):
        item = {
            "id": int(time.time() * 1000) + random.randint(1, 999),
            "text": text.strip(),
            "mode_label": mode_label,
            "trigger_ts": float(trigger_ts),
            "repeat_sec": int(repeat_sec),
            "done": False,
        }
        self.items.append(item)
        self.save()
        return item

    def remove(self, item_id: int):
        self.items = [it for it in self.items if it.get("id") != item_id]
        self.save()

REMINDERS = ReminderStore()

class PetMind:
    def __init__(self, path: str = MEMORY_PATH):
        self.path = path
        self.state = {"history": []}
        self.load()

    def load(self):
        try:
            if os.path.exists(self.path):
                with open(self.path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    self.state.update({k: v for k, v in data.items() if k in self.state})
        except Exception:
            pass
        if not os.path.exists(self.path):
            self.save()

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.state, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def remember_turn(self, user_msg: str, bot_msg: str):
        hist = list(self.state.get("history") or [])
        hist.append({"u": user_msg, "a": bot_msg})
        self.state["history"] = hist[-6:]
        self.save()

PET_MIND = PetMind()
