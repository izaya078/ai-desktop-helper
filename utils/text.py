import base64
import re
import secrets
import string

def fix_keyboard_layout(text: str) -> str:
    """Автоматичне виправлення неправильної розкладки (EN <-> UA)."""
    en_chars = "`qwertyuiop[]asdfghjkl;'zxcvbnm,.~QWERTYUIOP{}ASDFGHJKL:\"ZXCVBNM<>?"
    ua_chars = "'йцукенгшщзхїфівапролджєячсмитьбюʼЙЦУКЕНГШЩЗХЇФІВАПРОЛДЖЄЯЧСМИТЬБЮ,"
    en_to_ua = str.maketrans(en_chars, ua_chars)
    ua_to_en = str.maketrans(ua_chars, en_chars)

    latin_count = sum(1 for c in text if "a" <= c.lower() <= "z")
    cyr_count = sum(1 for c in text if "а" <= c.lower() <= "я" or c.lower() in "іїєґ")
    if latin_count >= cyr_count:
        return text.translate(en_to_ua)
    return text.translate(ua_to_en)

def generate_secure_password(length: int = 16) -> str:
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*_-+="
    return "".join(secrets.choice(alphabet) for _ in range(length))

def try_local_math_or_decode(raw_text: str) -> str | None:
    s = raw_text.strip()
    low = s.lower()

    if re.fullmatch(r"[0-9\s\+\-\*\/\(\)\.\,\^%]+", s) and any(op in s for op in "+-*/^"):
        expr = s.replace(",", ".").replace("^", "**")
        try:
            res = eval(expr, {"__builtins__": None}, {})
            if isinstance(res, (int, float)):
                clean_res = int(res) if float(res).is_integer() else round(float(res), 4)
                return f"Порахував локально: {s} = {clean_res}"
        except Exception:
            pass

    if low.startswith("base64 ") or low.startswith("декодуй "):
        payload = s.split(" ", 1)[1].strip()
        try:
            decoded = base64.b64decode(payload).decode("utf-8", errors="replace")
            return f"Розшифрував Base64: {decoded}"
        except Exception:
            return "Не схоже на валідний рядок Base64."

    return None
