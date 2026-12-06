"""Small runtime catalog for user-facing interface text."""

import re

_LANGUAGE = "uk"

_ENGLISH = {
    "Панель керування асистентом": "Assistant settings",
    "Модель і ШІ  •  Голос і Мікрофон  •  Інтерфейс  •  Система": "AI • Voice & microphone • Interface • System",
    "Персональні налаштування асистента": "Assistant preferences",
    "Зберегти зміни": "Save changes",
    "Скасувати": "Cancel",
    "🧠 Модель і ШІ": "🧠 AI model",
    "🎙️ Голос і Мікрофон": "🎙️ Voice & microphone",
    "🎨 Інтерфейс": "🎨 Interface",
    "⚙️ Система": "⚙️ System",
    "ЖИВЕ ПРЕВ'Ю": "LIVE PREVIEW",
    "Дія: Набиває м'яч": "Action: Juggling a ball",
    "🎬 Наступна дія": "🎬 Next action",
    "🔊 Перевірити голос": "🔊 Test voice",
    "Активна модель Gemini": "Active Gemini model",
    "Автовизначення Flash-Lite за API-ключем": "Flash-Lite is selected automatically",
    "Озвучувати відповіді вголос": "Read replies aloud",
    "Тембр голосу (16 варіантів):": "Voice (male and female options):",
    "Гучність:": "Volume:",
    "Стиль персонажа (20 образів)": "Character style (20 looks)",
    "Персоналізація імен": "Assistant name",
    "Ім'я асистента:": "Assistant name:",
    "Як звертатися до тебе:": "How to address you:",
    "Характер спілкування (5 стилів)": "Conversation style",
    "Нове нагадування": "New reminder",
    "Зробити важливу справу": "Complete an important task",
    "Вкажи час (ГГ:ХХ):": "Set time (HH:MM):",
    "Активні завдання:": "Active reminders:",
    "Немає запланованих нагадувань": "No scheduled reminders",
    "Жива фізика та міні-дрон": "Physics and mini-drone",
    "⚽ Матчі (Реал / Барса / АПЛ)": "⚽ Football matches",
    "🏆 Міні-квести дня:": "🏆 Daily mini quests:",
    "ПІДКЛЮЧЕННЯ GEMINI": "GEMINI CONNECTION",
    "Встав API-ключ із буфера або введи його вручну. Ключ зберігається локально.": "Paste or type your API key. It is stored locally on this device.",
    "Вставити ключ": "Paste key",
    "📋 Вставити ключ": "📋 Paste key",
    "Показати": "Show",
    "Сховати": "Hide",
    "Ctrl+V також вставляє ключ у поле.": "You can also paste with Ctrl+V.",
    "Буфер обміну порожній або недоступний.": "Clipboard is empty or unavailable.",
    "У буфері немає тексту для вставлення.": "There is no text to paste.",
    "Ключ вставлено. Натисни «Зберегти зміни».": "Key pasted. Select Save changes.",
    "Мова інтерфейсу та відповідей:": "Interface and response language:",
    "Українська (UA)": "Українська (UA)",
    "English (EN)": "English (EN)",
    "Остап — чоловічий": "Ostap — male",
    "Поліна — жіночий": "Polina — female",
    "Помічник — Класичний костюм": "Assistant — Classic suit",
    "💬  Історія діалогу": "💬  Conversation history",
    "💬  Запитати AI / Калькулятор": "💬  Ask AI / Calculator",
    "🪟  Застрибнути на верх вікна": "🪟  Jump onto active window",
    "👁️  Сканувати та прочитати екран": "👁️  Read screen content",
    "📋  Пояснити / декодувати буфер": "📋  Explain / decode clipboard",
    "🔄  Виправити розкладку (EN↔UA)": "🔄  Fix keyboard layout (EN↔UA)",
    "📑  Історія буфера (5 останніх)": "📑  Clipboard history (last 5)",
    "📱  Згенерувати QR-код із буфера": "📱  Create QR code from clipboard",
    "🔐  Згенерувати надійний пароль": "🔐  Generate a strong password",
    "⚽  Міні-гра: Пенальті / Матчі": "⚽  Mini-game: penalties / matches",
    "🛸  Увімк./Вимк. Дрона-розвідника": "🛸  Toggle companion drone",
    "🛡️  Режим охоронця столу": "🛡️  Desktop guard mode",
    "⚙️  Студія налаштувань iOS 27": "⚙️  Assistant settings",
    "✕   Закрити помічника": "✕   Quit assistant",
    "ІСТОРІЯ ДІАЛОГУ": "CONVERSATION HISTORY",
    "📱 Скануй камерою iPhone": "📱 Scan with your phone camera",
    "Локальний QR-модуль\nнедоступний": "Local QR module\nunavailable",
    "Готово": "Done",
    "Через 5 хв": "In 5 min",
    "Через 15 хв": "In 15 min",
    "Через 30 хв": "In 30 min",
    "Через 1 год": "In 1 hour",
    "Через 2 год": "In 2 hours",
    "Кожні 45 хв": "Every 45 min",
    "Точний час (ГГ:ХХ)": "Specific time (HH:MM)",
    "+ Додати": "+ Add",
    "🪟 Автоматично застрибувати на верх відкритих вікон": "🪟 Automatically perch on open windows",
    "🚶 Прогулюватися вздовж панелі завдань": "🚶 Walk along the taskbar",
    "🛸 Міні-дрон розвідник поруч із персонажем": "🛸 Companion drone",
    "🎯 Жива фізика кидання та відскоків від країв екрана (інерція)": "🎯 Throwing physics and screen-edge bounce",
    "🔋 Попереджати голосом, якщо заряд батареї нижче 20%": "🔋 Voice alert when battery is below 20%",
    "🧠 Попереджати голосом, якщо RAM завантажена понад 88%": "🧠 Voice alert when RAM use exceeds 88%",
    "🎙️ Слухати голосові команди з мікрофона": "🎙️ Listen for voice commands",
    "Перевіряю стан системи й мережі локально...": "Checking system and network locally...",
    "Запит уже обробляється. Почекай хвильку.": "A request is already in progress. Please wait.",
    "API-ключ Gemini не налаштовано. Відкрий налаштування помічника та встав ключ у розділі підключення Gemini.": "Gemini API key is not set. Open Assistant Settings and paste your key in the Gemini connection section.",
    "Ей, руки прибрав! Костюм помнеш!": "Careful! You'll wrinkle my suit!",
    "Фух, приземлився. Непоганий кидок, {user}!": "That was quite a throw, {user}!",
    "ℹ️": "ℹ️",
    "Taskbar Helper": "Taskbar Helper",
    "Ти": "You",
    "Асистент": "Assistant",
    "Помічник": "Assistant",
    "друже": "friend",
    "👁️ Екран": "👁️ Screen",
    "📋 Буфер": "📋 Clipboard",
    "📱 QR-код": "📱 QR code",
    "Виділити все": "Select all",
    "Ключ не налаштовано": "API key is not configured",
    "У буфері обміну зараз порожньо. Скопіюй якийсь текст!": "The clipboard is empty. Copy some text first.",
    "Історія буфера обміну поки порожня.": "Clipboard history is empty.",
    "Скопіюй текст із неправильною розкладкою в буфер!": "Copy the text with the wrong keyboard layout first.",
    "Спочатку скопіюй посилання чи текст у буфер обміну!": "Copy a link or text to the clipboard first.",
    "Макрос локально почато записувати.": "Macro recording started locally.",
    "Макрос зупинено і збережено лише на цьому пристрої.": "Macro recording stopped and saved on this device.",
    "Рутину додано до локального планувальника.": "Routine added to the local scheduler.",
    "Сканую, що ти там наклацав...": "Reading the screen...",
    "Вмикаю мізки на повну...": "Thinking...",
    "😈 Борзий профі": "😈 Witty expert",
    "Гострий на язик друг: підколює, жартує, але видає максимально точну й фахову суть.": "A witty friend who jokes occasionally while keeping answers accurate and useful.",
    "😊 Добрий і теплий напарник": "😊 Warm and friendly",
    "Щирий, підтримуючий, привітний помічник, який завжди на твоєму боці.": "A kind, supportive, and approachable assistant.",
    "🎯 Суворий ментор (По фактах)": "🎯 Focused mentor",
    "Жодної води та жартів — чітка структура, дисципліна і конкретика.": "Direct and structured, focused on facts and clear next steps.",
    "💻 Кібер-аналітик / Технар": "💻 Cyber analyst",
    "Стиль кібербезпеки та розвідки: терміни, холодний розрахунок і легкий техно-гумор.": "A technical cybersecurity style with precise terminology and light tech humor.",
    "😂 Веселий балагур": "😂 Comedian",
    "Максимум гумору, яскравих метафор і живого настрою в кожній відповіді.": "Humorous, lively, and fond of colorful metaphors.",
    "Твій стиль спілкування — зухвалий, трохи борзий, дотепний друг-експерт. Можеш легко підколоти користувача або влучно поіронізувати, але сама суть відповіді має бути максимально точною, грамотною і професійною.": "Use a witty, confident expert-friend style. Light humor is fine, but keep the answer accurate, clear, and professional.",
    "Твій стиль спілкування — щирий, добрий, теплий і підтримуючий напарник. Спілкуйся по-дружньому, з позитивом і повагою, підбадьорюй користувача та пояснюй усе просто і зрозуміло.": "Be kind, warm, supportive, and respectful. Encourage the user and explain things simply.",
    "Твій стиль спілкування — суворий, зібраний ментор і стратег. Відповідай максимально чітко, по суті, без зайвих емоцій та жартів — лише факти, висновки та дії.": "Be a focused mentor. Give concise facts, conclusions, and practical steps without jokes.",
    "Твій стиль спілкування — досвідчений спеціаліст із кібербезпеки та аналітики. Використовуй доречний технарський сленг, мисли системно, як розвідник і інженер, і давай влучні поради.": "Use the voice of an experienced cybersecurity and analytics professional. Think systematically and give practical technical advice.",
    "Твій стиль спілкування — харизматичний комік і душа компанії. Додавай яскраві життєві порівняння, легкий гумор і влучні жарти, але не забувай дати правильну відповідь.": "Be a charismatic comedian. Use light humor and vivid analogies while still answering correctly.",
    "Кібер-агент — Неоновий візор": "Cyber agent — Neon visor",
    "Смарагдовий Хакер — Матриця": "Emerald hacker — Matrix",
    "Золотий Бос — Люкс": "Golden boss — Luxury",
    "Детектив Нуар — Тренч": "Noir detective — Trench coat",
    "Свій у худі — Кежуал": "Hoodie — Casual",
    "Ретровейв 80-х — Неон": "80s retrowave — Neon",
    "Арктичний Спец — Білий": "Arctic specialist — White",
    "Червоний Барон — Еліта": "Red baron — Elite",
    "Професор — Білий халат": "Professor — Lab coat",
    "Тіньовий Ніндзя — Степ": "Shadow ninja — Stealth",
    "Тактичний Оліва — Спец": "Tactical olive — Special",
    "Кобальт Шторм — Ультра": "Cobalt storm — Ultra",
    "Захід Сонця — Бурштин": "Sunset — Amber",
    "Токсик Лайм — Кислота": "Toxic lime — Acid",
    "Королівський Пурпур": "Royal purple",
    "Глибокий Океан — Бірюза": "Deep ocean — Turquoise",
    "Привид Коду — Платина": "Code ghost — Platinum",
    "Кібер-Самурай — Рубін": "Cyber samurai — Ruby",
    "Деус Екс — Чорне Золото": "Deus Ex — Black gold",
    "Спокійне очікування": "Waiting calmly",
    "Прогулянка по панелі": "Walking along the taskbar",
    "Сидить на рамці вікна": "Sitting on a window",
    "Читає книгу": "Reading a book",
    "Гортає смартфон": "Browsing a phone",
    "Набиває футбольний м'яч": "Juggling a football",
    "П'є гарячу каву": "Drinking hot coffee",
    "Хакерство за ноутбуком": "Working at a laptop",
    "Качає біцепс гантелею": "Lifting a dumbbell",
    "Танцює під музику": "Dancing to music",
    "Грає на геймпаді": "Playing a game",
    "Слухає треки в навушниках": "Listening to music",
    "Веде спостереження в бінокль": "Watching with binoculars",
    "Бій з тінню в рукавичках": "Shadowboxing",
    "Левітує в позі дзен": "Meditating",
    "Їсть соковитий бургер": "Eating a burger",
    "Дрімає (Zzz)": "Napping (Zzz)",
    "Сканує ліхтариком": "Scanning with a flashlight",
    "Робить фото зі спалахом": "Taking a photo",
    "Крутить енергосферу": "Spinning an energy orb",
    "Віддає честь": "Saluting",
    "Махає рукою": "Waving",
    "💧 Випити склянку чистої води": "💧 Drink a glass of water",
    "🤸 Зробити 2-хвилинну розминку спини": "🤸 Stretch your back for two minutes",
    "📚 Закрити 1 навчальне завдання або конспект": "📚 Finish one study task or set of notes",
    "🧹 Прибрати зайві вкладки й сміття на екрані": "🧹 Close extra tabs and tidy the desktop",
    "👀 Дати очам 3 хвилини відпочити від монітора": "👀 Give your eyes a three-minute screen break",
    "Виправив розкладку і поклав у буфер: {fixed}": "Fixed the keyboard layout and copied it: {fixed}",
    "Згенерував надійний 16-символьний пароль і скопіював у буфер обміну!": "Generated a strong 16-character password and copied it to the clipboard.",
    "Не вдалося отримати показники RAM через Windows API.": "Could not read RAM usage from Windows.",
    "Заряд": "Charge",
    "Батарея": "Battery",
    "ГБ": "GB",
    "мережа": "plugged in",
    "батарея": "battery",
    "📊 Система": "📊 System",
    "Система": "System",
    "Дія:": "Action:",
    "Остап — Жвавий природний голос (Чоловічий)": "Ostap — Ukrainian male voice",
    "Guy — male": "Guy — English male voice",
    "Jenny — female": "Jenny — English female voice",
    "Живе прев'ю": "Live preview",
    "Доброго ранку, {u}! {pname} на зв'язку, кава вже гаряча.": "Good morning, {u}! {pname} is here and ready.",
    "Привіт, {u}! {pname} на посту, панель асистента активована.": "Hello, {u}! {pname} is ready at your desktop.",
    "Вечір добрий, {u}! Продовжуємо вечірню зміну.": "Good evening, {u}! Ready when you are.",
    "Ого, {u}, вже глибока ніч... Не засиджуйся до ранку!": "It's late, {u}. Remember to get some rest.",
    "🛡️ Режим охоронця вимкнено.": "🛡️ Desktop guard mode is off.",
    "🛸 Міні-дрон розвідник активований!": "🛸 Companion drone activated!",
    "🛸 Дрон повернувся на базу.": "🛸 The drone has returned.",
    "Не вдалося прочитати буфер обміну.": "Could not read the clipboard.",
    "Буфер обміну порожній.": "Clipboard is empty.",
    "Відкрив посилання у браузері.": "Opened the link in your browser.",
    "Не вдалося завершити локальну перевірку системи й мережі.": "Could not complete the local system and network check.",
    "Не вдалося завершити аналіз екрана.": "Could not complete the screen analysis.",
    "Що саме занотувати? Додай текст ідеї після команди.": "What should I note? Add the idea after the command.",
    "Занотував ідею локально разом із контекстом.": "Saved the note locally with its context.",
    "Не знайдено доступної моделі Gemini Flash-Lite для цього API-ключа.": "No available Gemini Flash-Lite model was found for this API key.",
    "Gemini не повернув відповідь. Спробуй ще раз.": "Gemini did not return a response. Please try again.",
    "Gemini зараз перевантажений. Спробуй ще раз трохи пізніше.": "Gemini is busy right now. Please try again shortly.",
    "Твій API-ключ не пускає в систему. Перевір, чи ти туди вставив правильний ключ.": "The API key was rejected. Check that you entered the correct key.",
    "Зв'язок із космосом обірвався. Перевір, чи в тебе взагалі є інтернет.": "The connection was lost. Check your internet connection.",
    "У буфері є посилання на {hostname}. Можу відкрити або пояснити його за твоїм запитом.": "There is a link to {hostname} in the clipboard. I can open it or explain it.",
    "Знайшов IPv{version}-адресу {address}. Можу допомогти з її перевіркою.": "Found IPv{version} address {address}. I can help check it.",
    "Схоже на хеш {kind} ({length} символів). Можу підказати локальну дію для нього.": "This looks like a {kind} hash ({length} characters). I can suggest a local way to inspect it.",
    "Зробив локальну резервну копію вихідного коду: {filename}.": "Created a local source-code backup: {filename}.",
    "Відновив код із {filename}. Перезапусти асистента, щоб завантажити відновлену версію.": "Restored code from {filename}. Restart the assistant to load it.",
    "Знайшов IPv4-адресу": "Found an IPv address",
    "Оперативка": "RAM",
    "Оперативна пам’ять": "RAM",
    "Заряд батареї впав до": "Battery is down to",
    "Оперативка забита на": "RAM use is",
    "План рутини:": "Routine plan:",
    "ТРИВОГА!": "ALERT!",
    "Ей, {user}, відірвись від екрана! Ти просив нагадати:": "Hey, {user}, take a break from the screen. You asked me to remind you:",
    "Дзень-дзелень! Час настав, не відкладай на потім:": "It's time. Don't put it off:",
    "Слухай сюди, {user}, по графіку в тебе зараз:": "Hey, {user}, your schedule says:",
    "Знову в код. Не забудь зробити бекап перед ризикованою правкою.": "Back to coding. Remember to back up before a risky change.",
    "VS Code на місці — якщо щось впаде, кидай помилку.": "VS Code is open. If something breaks, show me the error.",
    "Телеграм відкрито. Дивись, щоб не затягнуло в переписки.": "Telegram is open. Don't get lost in the chats.",
    "Чати на екрані — кинути посилання на перевірку чи занотувати щось?": "Chats are open. Want me to check a link or save a note?",
    "Ютуб пішов. Не загуби корисну ідею з відео.": "YouTube is open. Save any useful ideas you find.",
    "Знову YouTube — занотувати думку чи просто чилимо?": "YouTube again. Want to save a thought or just relax?",
    "Гітхаб у фокусі. Шукаємо щось корисне чи заливаємо зміни?": "GitHub is open. Looking for something or pushing changes?",
    "GitHub відкрито — можу зафіксувати потрібне посилання.": "GitHub is open. I can save a useful link.",
    "Word запущено. Документи самі себе не допишуть.": "Word is open. Those documents won't finish themselves.",
    "Робота в Word — підкинути короткий текст чи занотувати думку?": "Working in Word? Want help with a short text or a note?",
    "Браузер відкрито. Знову сто вкладок?": "The browser is open. How many tabs are we up to?",
    "Перейшов у браузер — якщо треба перевірити посилання чи занотувати щось, я тут.": "You're in the browser. I can check a link or save a note.",
    "Браузер на екрані. Не залий оперативку зайвими вкладками.": "The browser is open. Avoid keeping too many tabs around.",
    "Опа, полетів! Тільки не в Кошик, я ще потрібен!": "Whoa, I'm flying! Just don't drop me in the recycle bin.",
    "Ти що, курсором на мене полюєш? Постав на місце!": "Chasing me with the cursor? Put me back!",
    "Висота нормальна, політ стабільний. Куди тягнеш, {user}?": "Altitude is good, flight is stable. Where are we going, {user}?",
    "Дякую за безкоштовне таксі, {user}.": "Thanks for the free ride, {user}.",
    "М'яка посадка! Тепер давай до справи.": "Smooth landing! Now, back to it.",
}


def set_language(language: str) -> None:
    global _LANGUAGE
    _LANGUAGE = "en" if language == "en" else "uk"


def speech_locale(language: str) -> str:
    return "en-US" if language == "en" else "uk-UA"


def tr(text: str, language: str | None = None) -> str:
    selected_language = language or _LANGUAGE
    if selected_language == "en":
        match = re.fullmatch(r"У буфері є посилання на (.+?)\. Можу відкрити або пояснити його за твоїм запитом\.", text)
        if match:
            return f"There is a link to {match.group(1)} in the clipboard. I can open it or explain it."
        match = re.fullmatch(r"Знайшов IPv([46])-адресу (.+?)\. Можу допомогти з її перевіркою\.", text)
        if match:
            return f"Found IPv{match.group(1)} address {match.group(2)}. I can help check it."
        match = re.fullmatch(r"Схоже на хеш (.+?) \((\d+) символів\)\. Можу підказати локальну дію для нього\.", text)
        if match:
            return f"This looks like a {match.group(1)} hash ({match.group(2)} characters). I can suggest a local way to inspect it."
        match = re.fullmatch(r"Заряд батареї впав до (\d+)%! Підключи зарядний пристрій до ноутбука!", text)
        if match:
            return f"Battery is down to {match.group(1)}%. Connect the charger."
        match = re.fullmatch(r"Оперативка забита на (\d+)% \(([^)]+)\)\. Закрий зайві вкладки!", text)
        if match:
            return f"RAM use is {match.group(1)}% ({match.group(2)}). Close unused apps or tabs."
        match = re.fullmatch(r"Зробив локальну резервну копію вихідного коду: (.+)\.", text)
        if match:
            return f"Created a local source-code backup: {match.group(1)}."
        match = re.fullmatch(r"Відновив код із (.+)\. Перезапусти асистента, щоб завантажити відновлену версію\.", text)
        if match:
            return f"Restored code from {match.group(1)}. Restart the assistant to load it."
        if text.startswith("У буфері текст (") and "): " in text:
            count, snippet = text[len("У буфері текст ("):].split("): ", 1)
            snippet = snippet.rsplit("». ", 1)[0].strip("«")
            return f"Clipboard text ({count} characters): “{snippet}”. I can explain or translate it."
        match = re.fullmatch(r"Перевірив локально: RAM (\d+)% \(([^)]+)\), зараз на передньому плані (.+)\.", text)
        if match:
            return f"Local check: RAM {match.group(1)}% ({match.group(2)}), foreground app: {match.group(3)}."
        match = re.fullmatch(r"Оперативна пам’ять зайнята на (\d+)% \(([^)]+)\)\. Активна програма: (.+)\.", text)
        if match:
            return f"RAM use is {match.group(1)}% ({match.group(2)}). Active application: {match.group(3)}."
        match = re.fullmatch(r"Оперативна пам’ять зайнята на (\d+)% \(([^)]+)\), зараз на передньому плані (.+)\.", text)
        if match:
            return f"RAM use is {match.group(1)}% ({match.group(2)}), foreground app: {match.group(3)}."
        if text.startswith("Виправив розкладку і поклав у буфер: "):
            return "Fixed the keyboard layout and copied it: " + text.split(": ", 1)[1]
        if text.startswith("Не вийшло зняти екран: "):
            return "Could not capture the screen: " + text.split(": ", 1)[1]
        return _ENGLISH.get(text, text)
    if text == "Ostap — male":
        return "Остап — чоловічий"
    if text == "Polina — female":
        return "Поліна — жіночий"
    return text
