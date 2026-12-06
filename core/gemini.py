import io
import hashlib
import re
import threading
import time
from google import genai
from google.genai import types
from google.genai.errors import APIError
from PIL import Image, ImageDraw, ImageGrab, ImageTk
from config.constants import PERSONALITY_STYLES
from core.config_store import CONFIG, PET_MIND
from core.memory import mask_sensitive_data
from utils.i18n import tr

_LAST_API_CALL_TS = 0.0

_API_MIN_INTERVAL = 1.0

_API_CALL_LOCK = threading.Lock()

_GEMINI_REQUEST_TIMEOUT = 60.0

_GEMINI_COOLDOWN_UNTIL = 0.0

_GEMINI_IN_FLIGHT = threading.Lock()

_GEMINI_CLIENT_LOCK = threading.Lock()

_GEMINI_CLIENT = None

_GEMINI_CLIENT_API_KEY = None

_GEMINI_MODEL_NAME = None

_GEMINI_LAST_QUESTION = ""

_GEMINI_LAST_QUESTION_TS = 0.0

def _find_gemini_flash_lite_model(client: genai.Client) -> str:
    required_model = "gemini-3.5-flash-lite"
    for model in client.models.list():
        name = str(model.name or "").strip()
        normalized_name = name.lower().removeprefix("models/")
        if normalized_name != required_model:
            continue
        supported_actions = {
            str(action).lower() for action in (model.supported_actions or [])
        }
        if "generatecontent" in supported_actions:
            return name

    raise LookupError(
        "API-ключ не має доступної Gemini 3.5 Flash Lite моделі з підтримкою generateContent."
    )

def _get_gemini_client_and_model(api_key: str) -> tuple[genai.Client, str]:
    global _GEMINI_CLIENT, _GEMINI_CLIENT_API_KEY, _GEMINI_MODEL_NAME
    with _GEMINI_CLIENT_LOCK:
        if _GEMINI_CLIENT is None or _GEMINI_CLIENT_API_KEY != api_key:
            _GEMINI_CLIENT = genai.Client(
                api_key=api_key,
                http_options=types.HttpOptions(
                    timeout=int(_GEMINI_REQUEST_TIMEOUT * 1000)
                ),
            )
            _GEMINI_CLIENT_API_KEY = api_key
            _GEMINI_MODEL_NAME = None

        if _GEMINI_MODEL_NAME is None:
            _GEMINI_MODEL_NAME = _find_gemini_flash_lite_model(_GEMINI_CLIENT)
            print(f"[GEMINI] Обрана модель: {_GEMINI_MODEL_NAME}")

        return _GEMINI_CLIENT, _GEMINI_MODEL_NAME

def ask_gemini_direct(question: str, context_note: str = "", img: Image.Image | None = None) -> str:
    global _LAST_API_CALL_TS, _GEMINI_COOLDOWN_UNTIL
    global _GEMINI_LAST_QUESTION, _GEMINI_LAST_QUESTION_TS

    clean_question = (question or "").strip()
    if len(clean_question) < 2:
        return ""

    question_hash = hashlib.sha256(clean_question.encode("utf-8")).hexdigest()
    now = time.monotonic()
    if (
        question_hash == _GEMINI_LAST_QUESTION
        and now - _GEMINI_LAST_QUESTION_TS < 3.0
    ):
        return ""
    _GEMINI_LAST_QUESTION = question_hash
    _GEMINI_LAST_QUESTION_TS = now

    api_key = CONFIG.get_api_key()
    if not api_key:
        return tr(
            "API-ключ Gemini не налаштовано. Відкрий налаштування помічника та встав ключ у розділі підключення Gemini."
        )
    is_english = CONFIG.data.get("language") == "en"

    with _API_CALL_LOCK:
        now = time.monotonic()
        if now < _GEMINI_COOLDOWN_UNTIL:
            remaining = max(1, int(_GEMINI_COOLDOWN_UNTIL - now))
            if is_english:
                return f"Gemini is rate-limiting requests. Try again in about {remaining} seconds."
            return f"Gemini тимчасово обмежив запити. Спробуй ще раз приблизно за {remaining} секунд."
        wait_sec = _API_MIN_INTERVAL - (now - _LAST_API_CALL_TS)
        if wait_sec > 0:
            time.sleep(wait_sec)
        _LAST_API_CALL_TS = time.monotonic()

    recent_hist = PET_MIND.state.get("history") or []
    contents: list[types.Content] = []
    for item in recent_hist[-6:]:
        u = (item.get("u") or "").strip()
        a = (item.get("a") or "").strip()
        if u and a:
            contents.append(types.Content(role="user", parts=[types.Part(text=u)]))
            contents.append(types.Content(role="model", parts=[types.Part(text=a)]))

    user_parts = [types.Part(text=question)]
    if img is not None:
        buf = io.BytesIO()
        small_img = img.copy()
        small_img.thumbnail((1152, 720), Image.Resampling.LANCZOS)
        small_img.convert("RGB").save(buf, format="JPEG", quality=80)
        user_parts.append(types.Part.from_bytes(data=buf.getvalue(), mime_type="image/jpeg"))

    contents.append(types.Content(role="user", parts=user_parts))

    style_key = CONFIG.data.get("personality", "sarcastic")
    style_obj = PERSONALITY_STYLES.get(style_key, PERSONALITY_STYLES["sarcastic"])
    language = CONFIG.data.get("language", "uk")
    pet_name = (CONFIG.data.get("pet_name") or ("Assistant" if language == "en" else "Помічник")).strip()
    user_title = (CONFIG.data.get("user_title") or ("friend" if language == "en" else "друже")).strip()
    response_language = "English" if language == "en" else "Ukrainian"
    style_prompt = tr(style_obj["prompt"])

    persona_core = (
        f"You are {pet_name}, a friendly 2D desktop assistant for Windows. "
        f"Address the user neutrally as {user_title}. "
        f"{style_prompt} "
        f"Always reply in {response_language}. Answer directly from the first sentence; avoid long greetings. "
        f"Do not claim a personal creator or invent personal history. Keep replies concise, usually 1–2 sentences, "
        f"unless the user asks for detail. Do not use decorative symbols."
    )

    if img is not None:
        system_prompt = (
            f"{persona_core} "
            f"You are analyzing a screenshot supplied by the user. Summarize the relevant content and explain it "
            f"concisely in {response_language}."
        )
    else:
        system_prompt = persona_core
    if re.fullmatch(r"\[Контекст: [A-Z]+\]", (context_note or "").strip()):
        system_prompt += "\n" + context_note.strip()

    try:
        if not _GEMINI_IN_FLIGHT.acquire(blocking=False):
            return tr("Запит уже обробляється. Почекай хвильку.")
        try:
            response = None
            for attempt in range(3):
                try:
                    client, model_name = _get_gemini_client_and_model(api_key)
                    response = client.models.generate_content(
                        model=model_name,
                        contents=contents,
                        config=types.GenerateContentConfig(
                            system_instruction=system_prompt,
                            max_output_tokens=180,
                        ),
                    )
                    break
                except APIError as exc:
                    error_text = str(exc).lower()
                    error_code = exc.code
                    error_code_text = str(error_code).upper()
                    retryable = (
                        error_code == 503
                        or error_code_text in ("503", "UNAVAILABLE")
                        or "unavailable" in error_text
                        or "high demand" in error_text
                        or "high-demand" in error_text
                    )
                    if not retryable or attempt == 2:
                        raise
                    print(f"[Gemini API] Тимчасове перевантаження; повтор {attempt + 1}/2.")
                    time.sleep(1.5)
        finally:
            _GEMINI_IN_FLIGHT.release()
    except LookupError as exc:
        print(f"[GEMINI] {exc}")
        return tr("Не знайдено доступної моделі Gemini Flash-Lite для цього API-ключа.")
    except APIError as exc:
        error_code = exc.code
        err_msg = str(exc)[:160]
        error_code_text = str(error_code).upper()
        overloaded = (
            error_code == 503
            or error_code_text in ("503", "UNAVAILABLE")
            or "unavailable" in err_msg.lower()
            or "high demand" in err_msg.lower()
            or "high-demand" in err_msg.lower()
        )
        if error_code == 429 and not overloaded:
            response_headers = getattr(getattr(exc, "response", None), "headers", {})
            retry_after = response_headers.get("Retry-After") if response_headers else None
            wait_seconds = 60.0
            if retry_after:
                try:
                    wait_seconds = max(1.0, min(300.0, float(retry_after)))
                except (TypeError, ValueError):
                    wait_seconds = 60.0
            else:
                retry_match = re.search(r"retryDelay[^0-9]*(\d+(?:\.\d+)?)s", err_msg)
                if retry_match:
                    wait_seconds = max(1.0, min(300.0, float(retry_match.group(1))))
            with _API_CALL_LOCK:
                _GEMINI_COOLDOWN_UNTIL = time.monotonic() + wait_seconds
        print(f"[Gemini API {error_code}] {err_msg}")
        if error_code == 429 and not overloaded:
            if is_english:
                return f"Gemini rate limit (429). Try again in about {int(wait_seconds)} seconds."
            return f"Gemini тимчасово обмежив квоту (429). Новий запит доступний приблизно через {int(wait_seconds)} с."
        if overloaded:
            return tr("Gemini зараз перевантажений. Спробуй ще раз трохи пізніше.")
        if error_code in (400, 404):
            if is_english:
                return f"Gemini rejected the request ({error_code}). Check model access and request settings."
            return f"Gemini відхилив запит ({error_code}). Перевір доступність моделі Flash-Lite та параметри запиту."
        if error_code == 403:
            return tr("Твій API-ключ не пускає в систему. Перевір, чи ти туди вставив правильний ключ.")
        if is_english:
            return f"Gemini server error ({error_code}). Please try again."
        return f"Сервер щось затупив ({error_code}). Спробуй ще раз за пару секунд."
    except Exception as exc:
        print(f"[Gemini API] {exc}")
        return "Зв'язок із космосом обірвався. Перевір, чи в тебе взагалі є інтернет."

    if response is None:
        return tr("Gemini не повернув відповідь. Спробуй ще раз.")

    reply = (response.text or "").strip()
    if reply:
        try:
            PET_MIND.remember_turn(question, reply)
        except Exception as exc:
            print(f"[Локальна пам'ять діалогу] {exc}")
    return reply or tr("Я тут, давай по суті!")

def analyze_screen_image(
    pil_img: Image.Image,
    user_request: str = "",
    context_note: str = "",
) -> str:
    ocr_text = ""
    try:
        import pytesseract
        ocr_text = pytesseract.image_to_string(pil_img, lang="ukr+eng", timeout=12).strip()
    except Exception:
        ocr_text = ""
    if ocr_text:
        ocr_text = mask_sensitive_data(ocr_text[:3000])
    if user_request:
        prompt = (
            f"Користувач тицьнув у свій екран і питає: «{user_request}». "
            f"Локально розпізнаний текст екрана: {ocr_text or '[OCR недоступний]'}. "
            f"Розклади по поличках суть і додай коментар у своєму стилі."
        )
    else:
        prompt = (
            f"Локально розпізнаний текст екрана: {ocr_text or '[OCR недоступний]'}. "
            "Витягни головну суть із тексту (новини, Telegram, сайт чи вікно), "
            "стисло підсумуй і видай коментар у своєму стилі."
        )
    return ask_gemini_direct(prompt, context_note=context_note, img=pil_img)
