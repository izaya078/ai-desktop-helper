from datetime import datetime, timedelta
import json
import os
import re
import tempfile
import time
from urllib import parse as urlparse
from urllib import request as urlrequest
from config.paths import LOCAL_BRAIN_PATH, LOCAL_KNOWLEDGE_PATH, MACROS_PATH, PET_STATE_PATH, ROUTINES_PATH

SENSITIVE_PATTERNS = (
    (re.compile(r"\b(?:\d[ -]*?){13,19}\b"), "[НОМЕР КАРТКИ]"),
    (re.compile(r"(?i)\b(?:api[_-]?key|token|secret|password|пароль)\s*[:=]\s*\S+"), "[СЕКРЕТ]"),
    (re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"), "[EMAIL]"),
    (re.compile(r"\b(?:\+?380|0)\d{9}\b"), "[ТЕЛЕФОН]"),
)

def mask_sensitive_data(text: str) -> str:
    masked = text or ""
    for pattern, replacement in SENSITIVE_PATTERNS:
        masked = pattern.sub(replacement, masked)
    return masked[:1000]

class LocalBrainMemory:
    def __init__(self, path: str = LOCAL_BRAIN_PATH):
        self.path = path
        self.state = {
            "command_counts": {},
            "recent_commands": [],
            "contexts": [],
            "notes": [],
            "assistant_actions": [],
            "hints_seen": [],
        }
        self.load()

    def load(self):
        try:
            if os.path.isfile(self.path):
                with open(self.path, "r", encoding="utf-8") as memory_file:
                    saved = json.load(memory_file)
                if isinstance(saved, dict):
                    for key in self.state:
                        if isinstance(saved.get(key), type(self.state[key])):
                            self.state[key] = saved[key]
        except Exception as exc:
            print(f"[Локальна пам'ять] Не вдалося прочитати файл: {exc}")
        if not os.path.exists(self.path):
            self.save()

    def save(self):
        temp_path = None
        try:
            directory = os.path.dirname(self.path)
            fd, temp_path = tempfile.mkstemp(prefix="local_brain_", suffix=".tmp", dir=directory)
            with os.fdopen(fd, "w", encoding="utf-8") as memory_file:
                json.dump(self.state, memory_file, ensure_ascii=False, indent=2)
            os.replace(temp_path, self.path)
        except Exception as exc:
            print(f"[Локальна пам'ять] Не вдалося зберегти файл: {exc}")
            if temp_path and os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except OSError as cleanup_error:
                    print(f"[Локальна пам'ять] Не вдалося прибрати тимчасовий файл: {cleanup_error}")
            raise

    def remember_command(self, command: str):
        counts = self.state["command_counts"]
        counts[command] = int(counts.get(command, 0)) + 1
        self.state["recent_commands"].append({
            "time": datetime.now().isoformat(timespec="minutes"),
            "command": command,
        })
        self.state["recent_commands"] = self.state["recent_commands"][-20:]
        self.save()

    def remember_context(self, profile: str, process: str, title: str):
        contexts = self.state["contexts"]
        entry = {
            "time": datetime.now().isoformat(timespec="minutes"),
            "profile": profile,
            "process": process[:80],
            "title": mask_sensitive_data(title)[:180],
        }
        if (
            not contexts
            or contexts[-1].get("profile") != profile
            or contexts[-1].get("process") != entry["process"]
            or contexts[-1].get("title") != entry["title"]
        ):
            contexts.append(entry)
            self.state["contexts"] = contexts[-30:]
            self.save()

    def add_note(self, text: str, context: str):
        self.state["notes"].append({
            "time": datetime.now().isoformat(timespec="minutes"),
            "text": mask_sensitive_data(text)[:500],
            "context": mask_sensitive_data(context)[:240],
        })
        self.state["notes"] = self.state["notes"][-100:]
        self.save()

    def remember_action(self, text: str):
        self.state["assistant_actions"].append({
            "time": datetime.now().isoformat(timespec="minutes"),
            "text": mask_sensitive_data(text)[:200],
        })
        self.state["assistant_actions"] = self.state["assistant_actions"][-20:]
        self.save()

try:
    LOCAL_BRAIN = LocalBrainMemory()
except Exception as exc:
    print(f"[Локальна пам'ять] Ініціалізація не вдалася: {exc}")
    LOCAL_BRAIN = None

class LocalKnowledgeStore:
    def __init__(self, path: str = LOCAL_KNOWLEDGE_PATH):
        self.path = path
        self.items = {}
        self.load()

    def load(self):
        try:
            if os.path.exists(self.path):
                with open(self.path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    self.items = data
        except Exception:
            self.items = {}

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.items, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def learn(self, question: str, answer: str):
        key = re.sub(r"\W+", " ", question.lower()).strip()[:80]
        if key:
            self.items[key] = {"question": mask_sensitive_data(question), "answer": mask_sensitive_data(answer)}
            self.save()

    def recall(self, question: str) -> str | None:
        low = re.sub(r"\W+", " ", question.lower()).strip()
        best = None
        best_score = 0
        for key, item in self.items.items():
            words = set(key.split())
            score = len(words.intersection(low.split()))
            if score > best_score:
                best_score = score
                best = item
        if best_score >= 2:
            return best.get("answer")
        return None

class CharacterNeeds:
    def __init__(self, path: str = PET_STATE_PATH):
        self.path = path
        self.needs = {"energy": 72, "focus": 68, "social": 64, "mood": 70}
        self.last_update = time.time()
        self.load()

    def load(self):
        try:
            if os.path.exists(self.path):
                with open(self.path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    self.needs.update({k: float(v) for k, v in data.items() if k in self.needs})
        except Exception:
            pass

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.needs, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def tick(self, seconds: float = 1.0):
        elapsed = max(0.0, seconds)
        self.needs["energy"] = max(0.0, self.needs["energy"] - elapsed * 0.006)
        self.needs["focus"] = max(0.0, self.needs["focus"] - elapsed * 0.004)
        self.needs["social"] = max(0.0, self.needs["social"] - elapsed * 0.003)
        self.needs["mood"] = max(0.0, min(100.0, (self.needs["mood"] * 0.9998) + 0.02))

    def interact(self):
        self.needs["social"] = min(100.0, self.needs["social"] + 8)
        self.needs["mood"] = min(100.0, self.needs["mood"] + 4)
        self.save()

    def rest(self):
        self.needs["energy"] = min(100.0, self.needs["energy"] + 12)
        self.needs["mood"] = min(100.0, self.needs["mood"] + 3)
        self.save()

    def lowest_need(self) -> str:
        return min(self.needs, key=self.needs.get)

class RoutinePlanner:
    def __init__(self, path: str = ROUTINES_PATH):
        self.path = path
        self.routines = []
        self.load()

    def load(self):
        try:
            if os.path.exists(self.path):
                with open(self.path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list):
                    self.routines = data
        except Exception:
            self.routines = []

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.routines, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def add_daily(self, text: str, hour: int, minute: int = 0):
        self.routines.append({
            "text": mask_sensitive_data(text),
            "hour": max(0, min(23, int(hour))),
            "minute": max(0, min(59, int(minute))),
            "last_done": "",
        })
        self.save()

    def due(self, now: datetime | None = None) -> list[str]:
        now = now or datetime.now()
        today = now.strftime("%Y-%m-%d")
        due = []
        for routine in self.routines:
            if routine.get("last_done") == today:
                continue
            if now.hour == int(routine.get("hour", 0)) and now.minute == int(routine.get("minute", 0)):
                routine["last_done"] = today
                due.append(routine["text"])
        if due:
            self.save()
        return due

class MacroRecorder:
    def __init__(self, path: str = MACROS_PATH):
        self.path = path
        self.macros = {}
        self.recording = None
        self.load()

    def load(self):
        try:
            if os.path.exists(self.path):
                with open(self.path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    self.macros = data
        except Exception:
            self.macros = {}

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.macros, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def start(self, name: str):
        self.recording = {"name": name.strip().lower(), "steps": []}

    def add_step(self, step: str):
        if self.recording is not None:
            self.recording["steps"].append(mask_sensitive_data(step))

    def stop(self):
        if self.recording:
            name = self.recording["name"]
            self.macros[name] = self.recording["steps"]
            self.recording = None
            self.save()

    def get(self, name: str) -> list[str] | None:
        return self.macros.get(name.strip().lower())

class SmartHomeClient:
    def __init__(self):
        self.endpoint = os.environ.get("LOCAL_SMARTHOME_URL", "").strip()

    def set_endpoint(self, url: str):
        url = url.strip()
        parsed = urlparse.urlparse(url)
        if parsed.scheme == "http" and parsed.hostname in ("127.0.0.1", "localhost", "::1"):
            self.endpoint = url
            return True
        return False

    def request(self, path: str):
        if not self.endpoint:
            return "Розумний будинок не налаштований для локальної мережі."
        endpoint = self.endpoint.rstrip("/") + "/" + path.strip("/")
        req = urlrequest.Request(endpoint, headers={"Accept": "application/json"})
        try:
            with urlrequest.urlopen(req, timeout=2.5) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            return f"Локальний пристрій недоступний: {exc}"

LOCAL_KNOWLEDGE = LocalKnowledgeStore()

CHARACTER_NEEDS = CharacterNeeds()

ROUTINE_PLANNER = RoutinePlanner()

MACRO_RECORDER = MacroRecorder()

SMART_HOME = SmartHomeClient()
