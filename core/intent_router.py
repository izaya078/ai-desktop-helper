import re
from utils.text import fix_keyboard_layout

_LOCAL_INTENT_PATTERNS = (
    ("system_memory_check_or_clean", re.compile(
        r"^(?:прибери|очисти|розвантаж|звільни|перевір|покажи)\b.*"
        r"(?:опер\w*|оператив\w*|ram|пам'ят|пам’ят|ноут)"
    )),
    ("restore_last_backup", re.compile(
        r"^(?:відкоти|віднови|поверни)\b.*"
        r"(?:останн\w*\s+)?(?:бекап|резервн\w*\s+коп)"
    )),
    ("code_backup", re.compile(
        r"^(?:зроби|створи|збережи)\b.*(?:бекап|резервн\w*\s+коп|копію)"
    )),
    ("quick_note", re.compile(
        r"^(?:занотуй|запиши (?:ідею|нотатк))\b"
    )),
    ("clipboard_inspect", re.compile(
        r"^(?:що (?:зараз )?(?:у|в) буфері|перевір(?:и|ити)? "
        r"(?:посилання|лінк|url|хеш|hash|ip|айпі))\b"
    )),
    ("system_health", re.compile(
        r"^(?:стан системи|пінг(?: мережі)?|мережа|перевір мережу|стан мережі)\b"
    )),
    ("open_target", re.compile(r"^відкрий\s+(.+)$")),
)

_LAYOUT_INTENT_WORDS = (
    "відкрий", "занотуй", "запиши", "бекап", "резервну копію",
    "буфері", "пам'ять", "пам’ять", "розвантаж", "ноут", "відкоти",
    "віднови", "хеш", "пінг", "стан системи", "мережа",
)

def normalize_intent_text(raw_text: str) -> str:
    normalized = " ".join((raw_text or "").lower().split())
    if not any("а" <= char <= "я" or char in "іїєґ" for char in normalized):
        try:
            corrected = " ".join(fix_keyboard_layout(normalized).lower().split())
            if any(word in corrected for word in _LAYOUT_INTENT_WORDS):
                return corrected
        except Exception as exc:
            print(f"[Intent Router] Помилка виправлення розкладки: {exc}")
    return normalized

def detect_local_intent(raw_text: str) -> tuple[str | None, str]:
    try:
        normalized = normalize_intent_text(raw_text)
        for intent, pattern in _LOCAL_INTENT_PATTERNS:
            match = pattern.search(normalized)
            if match:
                return intent, match.group(1).strip() if match.lastindex else normalized
    except Exception as exc:
        print(f"[Intent Router] Помилка розпізнавання: {exc}")
    return None, ""
