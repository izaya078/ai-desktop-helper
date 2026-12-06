IOS_BG_DEEP = "#0B101E"

IOS_GLASS_DARK = "#111827"

IOS_GLASS_CARD = "#141B2D"

IOS_GLASS_ELEVATED = "#1B2640"

IOS_GLASS_BORDER = "#232E47"

IOS_GLASS_HIGHLIGHT = "#3B82F6"

IOS_BLUE = "#3B82F6"

IOS_BLUE_HOVER = "#60A5FA"

IOS_CYAN = "#5AC8FA"

IOS_GREEN = "#30D158"

IOS_PURPLE = "#BF5AF2"

IOS_ORANGE = "#FF9F0A"

IOS_RED = "#FF453A"

IOS_TEXT_PRIMARY = "#F3F4F6"

IOS_TEXT_SECONDARY = "#9CA3AF"

IOS_FONT = "Segoe UI"

DEFAULT_CONFIG = {
    "api_key": "",
    "model": "gemini-3.5-flash-lite",
    "pet_name": "Помічник",
    "user_title": "друже",
    "language": "uk",
    "voice": "ostap_energetic",
    "voice_enabled": True,
    "volume": 0.9,
    "mic_enabled": False,
    "character": "classic",
    "personality": "sarcastic",
    "ram_alert_enabled": True,
    "battery_alert_enabled": True,
    "window_perch_enabled": True,
    "walk_enabled": True,
    "media_react_enabled": True,
    "drone_enabled": False,
    "physics_throw_enabled": True,
    "football_best": 0,
    "quest_date": "",
    "quests_done": [],
    "return_delay_sec": 75,
}

CONTEXT_PROFILES = {
    "CODE": {"processes": ("code.exe",), "titles": (), "quiet": False},
    "DOC": {"processes": ("winword.exe",), "titles": (), "quiet": False},
    "TG": {"processes": ("telegram.exe",), "titles": ("telegram",), "quiet": False},
    "YT": {"processes": (), "titles": ("youtube",), "quiet": False},
    "GH": {"processes": (), "titles": ("github",), "quiet": False},
    "STUDY": {
        "processes": (),
        "titles": ("bigbluebutton", "moodle", "meet", "zoom"),
        "quiet": True,
    },
    "SEC": {
        "processes": (),
        "titles": (
            "virustotal", "shodan", "maltego", "wireshark",
            "tryhackme", "hack the box",
        ),
        "quiet": False,
    },
    "TERM": {
        "processes": ("cmd.exe", "powershell.exe", "windowsterminal.exe"),
        "titles": (),
        "quiet": False,
    },
    "WEB": {"processes": (), "titles": (), "quiet": False},
    "FOCUS": {"processes": (), "titles": (), "quiet": True},
    "DESKTOP": {"processes": (), "titles": (), "quiet": False},
}

_BROWSER_PROCESSES = {
    "chrome.exe", "msedge.exe", "brave.exe", "opera.exe", "firefox.exe",
}

WINDOW_PROFILE_REPLIES = {
    "CODE": (
        "Знову в код. Не забудь зробити бекап перед ризикованою правкою.",
        "VS Code на місці — якщо щось впаде, кидай помилку.",
    ),
    "TG": (
        "Телеграм відкрито. Дивись, щоб не затягнуло в переписки.",
        "Чати на екрані — кинути посилання на перевірку чи занотувати щось?",
    ),
    "YT": (
        "Ютуб пішов. Не загуби корисну ідею з відео.",
        "Знову YouTube — занотувати думку чи просто чилимо?",
    ),
    "GH": (
        "Гітхаб у фокусі. Шукаємо щось корисне чи заливаємо зміни?",
        "GitHub відкрито — можу зафіксувати потрібне посилання.",
    ),
    "DOC": (
        "Word запущено. Документи самі себе не допишуть.",
        "Робота в Word — підкинути короткий текст чи занотувати думку?",
    ),
    "WEB": (
        "Браузер відкрито. Знову сто вкладок?",
        "Перейшов у браузер — якщо треба перевірити посилання чи занотувати щось, я тут.",
        "Браузер на екрані. Не залий оперативку зайвими вкладками.",
    ),
}

PERSONALITY_STYLES = {
    "sarcastic": {
        "label": "😈 Борзий профі",
        "desc": "Гострий на язик друг: підколює, жартує, але видає максимально точну й фахову суть.",
        "prompt": (
            "Твій стиль спілкування — зухвалий, трохи борзий, дотепний друг-експерт. "
            "Можеш легко підколоти користувача або влучно поіронізувати, але сама суть відповіді "
            "має бути максимально точною, грамотною і професійною."
        ),
    },
    "friendly": {
        "label": "😊 Добрий і теплий напарник",
        "desc": "Щирий, підтримуючий, привітний помічник, який завжди на твоєму боці.",
        "prompt": (
            "Твій стиль спілкування — щирий, добрий, теплий і підтримуючий напарник. "
            "Спілкуйся по-дружньому, з позитивом і повагою, підбадьорюй користувача та пояснюй усе просто і зрозуміло."
        ),
    },
    "mentor": {
        "label": "🎯 Суворий ментор (По фактах)",
        "desc": "Жодної води та жартів — чітка структура, дисципліна і конкретика.",
        "prompt": (
            "Твій стиль спілкування — суворий, зібраний ментор і стратег. "
            "Відповідай максимально чітко, по суті, без зайвих емоцій та жартів — лише факти, висновки та дії."
        ),
    },
    "hacker": {
        "label": "💻 Кібер-аналітик / Технар",
        "desc": "Стиль кібербезпеки та розвідки: терміни, холодний розрахунок і легкий техно-гумор.",
        "prompt": (
            "Твій стиль спілкування — досвідчений спеціаліст із кібербезпеки та аналітики. "
            "Використовуй доречний технарський сленг, мисли системно, як розвідник і інженер, і давай влучні поради."
        ),
    },
    "comedian": {
        "label": "😂 Веселий балагур",
        "desc": "Максимум гумору, яскравих метафор і живого настрою в кожній відповіді.",
        "prompt": (
            "Твій стиль спілкування — харизматичний комік і душа компанії. "
            "Додавай яскраві життєві порівняння, легкий гумор і влучні жарти, але не забувай дати правильну відповідь."
        ),
    },
}

VOICE_PRESETS = {
    "ostap_energetic": {"label": "Остап — чоловічий", "voice_id": "uk-UA-OstapNeural", "rate": "+5%", "pitch": "+1Hz"},
    "polina_friendly": {"label": "Поліна — жіночий", "voice_id": "uk-UA-PolinaNeural", "rate": "+5%", "pitch": "+0Hz"},
    "guy_friendly": {"label": "Guy — male", "voice_id": "en-US-GuyNeural", "rate": "+0%", "pitch": "+0Hz"},
    "jenny_friendly": {"label": "Jenny — female", "voice_id": "en-US-JennyNeural", "rate": "+0%", "pitch": "+0Hz"},
}

CHARACTER_PRESETS = {
    "classic": {"label": "Помічник — Класичний костюм", "jacket": "#222731", "shirt": "#F8FAFC", "tie": "#EF4444", "pants": "#2D3748", "hair": "#18181B", "accent": "#0A84FF"},
    "cyber": {"label": "Кібер-агент — Неоновий візор", "jacket": "#0F172A", "shirt": "#0284C7", "tie": "#22D3EE", "pants": "#1E293B", "hair": "#38BDF8", "accent": "#5AC8FA"},
    "hacker": {"label": "Смарагдовий Хакер — Матриця", "jacket": "#064E3B", "shirt": "#022C22", "tie": "#10B981", "pants": "#0F172A", "hair": "#059669", "accent": "#30D158"},
    "boss": {"label": "Золотий Бос — Люкс", "jacket": "#1E1B4B", "shirt": "#FEF3C7", "tie": "#F59E0B", "pants": "#172554", "hair": "#451A03", "accent": "#FF9F0A"},
    "noir": {"label": "Детектив Нуар — Тренч", "jacket": "#44403C", "shirt": "#E7E5E4", "tie": "#991B1B", "pants": "#1C1917", "hair": "#292524", "accent": "#FF9F0A"},
    "hoodie": {"label": "Свій у худі — Кежуал", "jacket": "#374151", "shirt": "#10B981", "tie": "#F59E0B", "pants": "#1F2937", "hair": "#27272A", "accent": "#30D158"},
    "synthwave": {"label": "Ретровейв 80-х — Неон", "jacket": "#3B0764", "shirt": "#FDF4FF", "tie": "#EC4899", "pants": "#1E1B4B", "hair": "#F472B6", "accent": "#BF5AF2"},
    "arctic": {"label": "Арктичний Спец — Білий", "jacket": "#E2E8F0", "shirt": "#0F172A", "tie": "#0284C7", "pants": "#475569", "hair": "#94A3B8", "accent": "#5AC8FA"},
    "crimson": {"label": "Червоний Барон — Еліта", "jacket": "#7F1D1D", "shirt": "#FEF2F2", "tie": "#FBBF24", "pants": "#18181B", "hair": "#09090B", "accent": "#FF453A"},
    "medic": {"label": "Професор — Білий халат", "jacket": "#F8FAFC", "shirt": "#0EA5E9", "tie": "#0369A1", "pants": "#334155", "hair": "#64748B", "accent": "#5AC8FA"},
    "shadow": {"label": "Тіньовий Ніндзя — Степ", "jacket": "#09090B", "shirt": "#18181B", "tie": "#DC2626", "pants": "#09090B", "hair": "#27272A", "accent": "#FF453A"},
    "tactical": {"label": "Тактичний Оліва — Спец", "jacket": "#365314", "shirt": "#ECFCCB", "tie": "#D97706", "pants": "#1A2E05", "hair": "#1C1917", "accent": "#30D158"},
    "cobalt": {"label": "Кобальт Шторм — Ультра", "jacket": "#1D4ED8", "shirt": "#EFF6FF", "tie": "#FACC15", "pants": "#1E3A8A", "hair": "#0F172A", "accent": "#0A84FF"},
    "sunset": {"label": "Захід Сонця — Бурштин", "jacket": "#9A3412", "shirt": "#FFF7ED", "tie": "#F59E0B", "pants": "#431407", "hair": "#292524", "accent": "#FF9F0A"},
    "toxic": {"label": "Токсик Лайм — Кислота", "jacket": "#14532D", "shirt": "#052E16", "tie": "#A3E635", "pants": "#09090B", "hair": "#84CC16", "accent": "#30D158"},
    "royal": {"label": "Королівський Пурпур", "jacket": "#581C87", "shirt": "#FAF5FF", "tie": "#FBBF24", "pants": "#2E1065", "hair": "#1E1B4B", "accent": "#BF5AF2"},
    "ocean": {"label": "Глибокий Океан — Бірюза", "jacket": "#115E59", "shirt": "#F0FDFA", "tie": "#2DD4BF", "pants": "#134E4A", "hair": "#0F172A", "accent": "#5AC8FA"},
    "ghost": {"label": "Привид Коду — Платина", "jacket": "#64748B", "shirt": "#F8FAFC", "tie": "#38BDF8", "pants": "#334155", "hair": "#E2E8F0", "accent": "#5AC8FA"},
    "samurai": {"label": "Кібер-Самурай — Рубін", "jacket": "#881337", "shirt": "#1E1B4B", "tie": "#F43F5E", "pants": "#0F172A", "hair": "#F8FAFC", "accent": "#FF453A"},
    "gold_cyber": {"label": "Деус Екс — Чорне Золото", "jacket": "#18181B", "shirt": "#27272A", "tie": "#EAB308", "pants": "#09090B", "hair": "#CA8A04", "accent": "#FF9F0A"},
}

ALL_ANIMATIONS = [
    ("idle", "Спокійне очікування"),
    ("walk", "Прогулянка по панелі"),
    ("sit", "Сидить на рамці вікна"),
    ("read", "Читає книгу"),
    ("phone", "Гортає смартфон"),
    ("juggle", "Набиває футбольний м'яч"),
    ("coffee", "П'є гарячу каву"),
    ("laptop", "Хакерство за ноутбуком"),
    ("workout", "Качає біцепс гантелею"),
    ("dance", "Танцює під музику"),
    ("gaming", "Грає на геймпаді"),
    ("music", "Слухає треки в навушниках"),
    ("binoculars", "Веде спостереження в бінокль"),
    ("boxing", "Бій з тінню в рукавичках"),
    ("meditate", "Левітує в позі дзен"),
    ("burger", "Їсть соковитий бургер"),
    ("sleep", "Дрімає (Zzz)"),
    ("flashlight", "Сканує ліхтариком"),
    ("camera", "Робить фото зі спалахом"),
    ("magic", "Крутить енергосферу"),
    ("salute", "Віддає честь"),
    ("wave", "Махає рукою"),
]

DAILY_QUESTS_POOL = [
    ("water", "💧 Випити склянку чистої води"),
    ("stretch", "🤸 Зробити 2-хвилинну розминку спини"),
    ("study", "📚 Закрити 1 навчальне завдання або конспект"),
    ("clean", "🧹 Прибрати зайві вкладки й сміття на екрані"),
    ("eyes", "👀 Дати очам 3 хвилини відпочити від монітора"),
]

DRAG_GRAB_QUOTES = [
    "Ей, руки прибрав! Костюм помнеш!",
    "Опа, полетів! Тільки не в Кошик, я ще потрібен!",
    "Ти що, курсором на мене полюєш? Постав на місце!",
    "Висота нормальна, політ стабільний. Куди тягнеш, {user}?",
]

DRAG_DROP_QUOTES = [
    "Фух, приземлився. Непоганий кидок, {user}!",
    "Дякую за безкоштовне таксі, {user}.",
    "М'яка посадка! Тепер давай до справи.",
]

REMINDER_INTROS = [
    "Ей, {user}, відірвись від екрана! Ти просив нагадати:",
    "Дзень-дзелень! Час настав, не відкладай на потім:",
    "Слухай сюди, {user}, по графіку в тебе зараз:",
]

WEB_SHORTCUTS = [
    (("ютуб", "youtube", "ютюб"), "https://www.youtube.com", "Вже відкриваю YouTube. Тільки не застрягни там на три години."),
    (("гугл", "google"), "https://www.google.com", "Запускаю Google. Пішли шукати істину."),
    (("пошту", "gmail", "мейл"), "https://mail.google.com", "Відкриваю пошту. Сподіваюся, там не лише спам."),
    (("телеграм", "telegram", "тг"), "https://web.telegram.org", "Відкриваю Telegram. Перевіряй, що там нового."),
]

APP_SHORTCUTS = [
    (("блокнот", "notepad"), ["notepad.exe"], "Тримай Блокнот. Записуй геніальні ідеї, поки не вивітрились."),
    (("калькулятор", "calc"), ["calc.exe"], "Відкриваю Калькулятор. Бо в умі рахувати — це для слабаків, так?"),
    (("провідник", "explorer"), ["explorer.exe"], "Запускаю Провідник. Пішли розгрібати твої файли."),
    (("диспетчер завдань", "task manager"), ["taskmgr.exe"], "Відкриваю Диспетчер завдань. Хтось знову поклав систему?"),
]

SCREEN_READ_KEYWORDS = (
    "на екрані",
    "що тут написано",
    "що тут пише",
    "прочитай екран",
    "підсумуй екран",
    "перекажи що тут",
    "подивись на екран",
    "глянь на екран",
    "що відкрито",
    "прочитай новину",
    "прочитай пост",
    "прочитай статтю",
)
