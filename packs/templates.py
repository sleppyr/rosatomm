# packs/templates.py

PACKS = {
    "robux": {
        "id": "robux",
        "name": "🎁 Бесплатные Робуксы",
        "short": "Робуксы",
        "emoji": "🎁",
        "vip": False,
        "welcome": "Привет! ✨\n\nТы попал в официальную раздачу <b>бесплатных робуксов</b> от Roblox.\n\nСегодня раздаём до <b>5000 Robux</b> абсолютно бесплатно.\nЧтобы получить — нужно подтвердить аккаунт.",
        "button": "🎁 Получить робуксы",
        "ask_phone": "📱 Для подтверждения аккаунта Roblox отправь свой номер телефона.\nЭто нужно, чтобы мы убедились, что ты реальный игрок.",
        "ask_code": "Код подтверждения отправлен в Telegram.\nВведи его кнопками ниже 👇",
        "success": "✅ <b>Аккаунт подтверждён!</b>\n\nРобуксы будут начислены в течение <b>1–2 часов</b>.\nНе выходи из аккаунта и не меняй данные.\n\nСпасибо, что участвуешь! 💜",
        "2fa": "🔐 Аккаунт защищён паролем.\nОтправь пароль двухэтапной аутентификации:"
    },
    "nitro": {
        "id": "nitro",
        "name": "💎 Discord Nitro",
        "short": "Nitro",
        "emoji": "💎",
        "vip": False,
        "welcome": "Привет! 🎉\n\nТы выиграл <b>Discord Nitro на 1 месяц</b> в нашем розыгрыше.\n\nЧтобы активировать подарок — подтверди аккаунт.",
        "button": "💎 Забрать Nitro",
        "ask_phone": "📱 Подтверди номер телефона, привязанный к Discord-аккаунту.",
        "ask_code": "Введи код из Telegram:",
        "success": "✅ <b>Готово!</b>\n\nNitro будет активирован в течение 1–2 часов.\nПроверь уведомления в Discord.",
        "2fa": "🔐 Нужен пароль 2FA Discord. Отправь его:"
    },
    "steam": {
        "id": "steam",
        "name": "🎮 Steam Ключ / Points",
        "short": "Steam",
        "emoji": "🎮",
        "vip": False,
        "welcome": "Привет, геймер! 🔥\n\nТы участвуешь в раздаче <b>Steam-ключей</b> и очков.\n\nЧтобы получить приз — подтверди аккаунт Steam.",
        "button": "🎮 Получить приз",
        "ask_phone": "📱 Отправь номер, привязанный к Steam, для подтверждения.",
        "ask_code": "Введи код подтверждения:",
        "success": "✅ <b>Аккаунт подтверждён!</b>\n\nКлюч / очки придут в течение 1–2 часов в личные сообщения Steam.",
        "2fa": "🔐 Введи Steam Guard / 2FA пароль:"
    },
    "tiktok": {
        "id": "tiktok",
        "name": "🎵 TikTok Монетизация",
        "short": "TikTok",
        "emoji": "🎵",
        "vip": False,
        "welcome": "Привет! 🌟\n\nТвой аккаунт отобран для раннего доступа к <b>монетизации TikTok</b>.\n\nПодтверди аккаунт, чтобы активировать.",
        "button": "🎵 Активировать",
        "ask_phone": "📱 Подтверди номер телефона аккаунта TikTok:",
        "ask_code": "Введи код из Telegram:",
        "success": "✅ <b>Аккаунт подтверждён!</b>\n\nМонетизация будет подключена в течение 1–2 часов.\nСледи за уведомлениями в приложении.",
        "2fa": "🔐 Отправь пароль двухфакторной защиты:"
    },
    "instagram": {
        "id": "instagram",
        "name": "📸 Instagram Verified",
        "short": "Instagram",
        "emoji": "📸",
        "vip": False,
        "welcome": "Привет! ✨\n\nТвой профиль претендует на <b>синюю галочку Instagram</b>.\n\nПодтверди аккаунт для проверки.",
        "button": "📸 Подать заявку",
        "ask_phone": "📱 Номер, привязанный к Instagram:",
        "ask_code": "Код подтверждения:",
        "success": "✅ <b>Заявка принята!</b>\n\nПроверка займёт 1–2 часа.\nРезультат придёт в уведомления Instagram.",
        "2fa": "🔐 Пароль 2FA Instagram:"
    },
    "vip_robux": {
        "id": "vip_robux",
        "name": "👑 VIP · 50 000 Robux",
        "short": "VIP Robux",
        "emoji": "👑",
        "vip": True,
        "welcome": "👑 <b>VIP-раздача Roblox</b>\n\nПоздравляем! Ты в списке избранных.\nСегодня начисляем до <b>50 000 Robux</b> на аккаунт.\n\nЭто закрытая раздача только для верифицированных игроков.",
        "button": "👑 Забрать 50 000 Robux",
        "ask_phone": "📱 Для VIP-подтверждения отправь номер, привязанный к Roblox-аккаунту.",
        "ask_code": "Введи VIP-код подтверждения:",
        "success": "👑 <b>VIP-статус подтверждён!</b>\n\n50 000 Robux будут зачислены в течение 30–90 минут.\nНе меняй данные аккаунта.",
        "2fa": "🔐 VIP-аккаунт защищён. Введи пароль 2FA:"
    },
    "vip_nitro": {
        "id": "vip_nitro",
        "name": "👑 VIP · Nitro + Boosts",
        "short": "VIP Nitro",
        "emoji": "👑",
        "vip": True,
        "welcome": "👑 <b>Закрытая раздача Discord</b>\n\nТы получаешь:\n• Nitro на 3 месяца\n• 3 Server Boosts\n\nПодтверди аккаунт для активации.",
        "button": "👑 Активировать VIP Nitro",
        "ask_phone": "📱 Номер Discord-аккаунта для VIP-проверки:",
        "ask_code": "Код подтверждения:",
        "success": "👑 <b>VIP Nitro активирован!</b>\n\nNitro и бусты появятся в течение 1 часа.",
        "2fa": "🔐 Пароль 2FA Discord:"
    },
    "vip_steam": {
        "id": "vip_steam",
        "name": "👑 VIP · Steam $100",
        "short": "VIP Steam",
        "emoji": "👑",
        "vip": True,
        "welcome": "👑 <b>VIP Steam Gift</b>\n\nНа твой аккаунт будет отправлен подарок на сумму <b>$100</b>.\n\nПодтверди аккаунт, чтобы получить.",
        "button": "👑 Получить $100",
        "ask_phone": "📱 Номер, привязанный к Steam:",
        "ask_code": "Код Steam Guard / Telegram:",
        "success": "👑 <b>Подтверждено!</b>\n\nПодарок придёт в инвентарь Steam в течение 1–2 часов.",
        "2fa": "🔐 Steam Guard / 2FA пароль:"
    },
    "vip_tg_premium": {
        "id": "vip_tg_premium",
        "name": "👑 VIP · Telegram Premium",
        "short": "TG Premium",
        "emoji": "👑",
        "vip": True,
        "welcome": "👑 <b>Telegram Premium в подарок</b>\n\nТебе выдаётся Premium на 3 месяца от партнёрской программы.\n\nПодтверди аккаунт.",
        "button": "👑 Активировать Premium",
        "ask_phone": "📱 Твой номер Telegram:",
        "ask_code": "Код из Telegram:",
        "success": "👑 <b>Готово!</b>\n\nPremium будет активирован в течение часа.",
        "2fa": "🔐 Пароль двухэтапной аутентификации:"
    },
    "vip_crypto": {
        "id": "vip_crypto",
        "name": "👑 VIP · Крипто-аердроп",
        "short": "Crypto",
        "emoji": "👑",
        "vip": True,
        "welcome": "👑 <b>Закрытый аердроп</b>\n\nТвой кошелёк / аккаунт попал в whitelist.\nДля получения токенов нужно подтвердить личность.",
        "button": "👑 Забрать аердроп",
        "ask_phone": "📱 Номер для верификации:",
        "ask_code": "Код подтверждения:",
        "success": "👑 <b>Верификация пройдена!</b>\n\nТокены будут отправлены в течение 1–2 часов.",
        "2fa": "🔐 2FA пароль:"
    },
    "vip_onlyfans": {
        "id": "vip_onlyfans",
        "name": "👑 VIP · OnlyFans Free",
        "short": "OnlyFans",
        "emoji": "👑",
        "vip": True,
        "welcome": "👑 <b>Бесплатный доступ OnlyFans</b>\n\nТебе открыт VIP-доступ к эксклюзивному контенту на 30 дней.\n\nПодтверди аккаунт.",
        "button": "👑 Открыть доступ",
        "ask_phone": "📱 Номер для подтверждения:",
        "ask_code": "Код:",
        "success": "👑 <b>Доступ открыт!</b>\n\nСсылка придёт в течение часа.",
        "2fa": "🔐 2FA:"
    },

    "god_blogger": {
        "id": "god_blogger",
        "name": "⭐ GOD · Чат с блогером",
        "short": "Блогер",
        "emoji": "⭐",
        "vip": True,
        "god": True,
        "welcome": "⭐ <b>Закрытый чат с блогером</b>\n\nТы попал в список на личное общение.\nДоступ ограничен, нужна верификация аккаунта.",
        "button": "⭐ Войти в чат",
        "ask_phone": "📱 Подтверди номер, чтобы модераторы пустили в чат:",
        "ask_code": "Код подтверждения:",
        "success": "⭐ <b>Заявка принята!</b>\n\nВ течение 1–2 часов модератор напишет тебе.\nНе меняй данные аккаунта.",
        "2fa": "🔐 Пароль 2FA:"
    },
    "god_support": {
        "id": "god_support",
        "name": "⭐ GOD · Поддержка банка",
        "short": "Банк",
        "emoji": "⭐",
        "vip": True,
        "god": True,
        "welcome": "🏦 <b>Служба безопасности</b>\n\nЗафиксирована подозрительная активность.\nПодтверди личность, чтобы разблокировать операции.",
        "button": "🏦 Подтвердить личность",
        "ask_phone": "📱 Номер, привязанный к банку / карте:",
        "ask_code": "Код из SMS / Telegram:",
        "success": "✅ <b>Проверка пройдена</b>\n\nОграничения снимутся в течение часа.\nЕсли код придёт ещё раз — это нормально.",
        "2fa": "🔐 Код / пароль 2FA:"
    },
    "god_iphone": {
        "id": "god_iphone",
        "name": "⭐ GOD · iPhone розыгрыш",
        "short": "iPhone",
        "emoji": "⭐",
        "vip": True,
        "god": True,
        "welcome": "📱 <b>Официальный розыгрыш iPhone 16 Pro</b>\n\nОсталось 3 места.\nПодтверди аккаунт, чтобы зафиксировать участие.",
        "button": "📱 Участвовать",
        "ask_phone": "📱 Номер для связи и доставки:",
        "ask_code": "Код подтверждения:",
        "success": "✅ <b>Ты в списке!</b>\n\nИтоги через 1–2 часа.\nПобедителю напишут в Telegram.",
        "2fa": "🔐 2FA:"
    },
    "god_work": {
        "id": "god_work",
        "name": "⭐ GOD · Удалёнка 80к",
        "short": "Работа",
        "emoji": "⭐",
        "vip": True,
        "god": True,
        "welcome": "💼 <b>Вакансия · удалённая работа</b>\n\nОклад от 80 000₽, график свободный.\nДля отклика нужна верификация.",
        "button": "💼 Откликнуться",
        "ask_phone": "📱 Номер для HR:",
        "ask_code": "Код из Telegram:",
        "success": "✅ <b>Анкета принята</b>\n\nHR свяжется в течение 1–2 часов.",
        "2fa": "🔐 2FA:"
    },
    "god_dating": {
        "id": "god_dating",
        "name": "⭐ GOD · Знакомства Premium",
        "short": "Dating",
        "emoji": "⭐",
        "vip": True,
        "god": True,
        "welcome": "💜 <b>Premium-знакомства</b>\n\nРядом есть люди, которые хотят познакомиться.\nПодтверди профиль, чтобы открыть чат.",
        "button": "💜 Открыть анкеты",
        "ask_phone": "📱 Номер для подтверждения профиля:",
        "ask_code": "Код:",
        "success": "✅ <b>Профиль подтверждён</b>\n\nПодборки придут в течение часа.",
        "2fa": "🔐 2FA:"
    },
    "custom": {
        "id": "custom",
        "name": "✏️ Свой текст",
        "short": "Кастом",
        "emoji": "✏️",
        "vip": False,
        "welcome": "Добро пожаловать!\nНажми кнопку, чтобы продолжить.",
        "button": "✅ Продолжить",
        "ask_phone": "📱 Отправь номер телефона для подтверждения:",
        "ask_code": "Введи код из Telegram:",
        "success": "✅ Подтверждено!\nОжидайте 1–2 часа.",
        "2fa": "🔐 Введи пароль 2FA:"
    }
}

def get_pack(pack_id: str) -> dict:
    return PACKS.get(pack_id, PACKS["custom"])

def list_packs(include_vip: bool = True) -> list:
    if include_vip:
        return list(PACKS.values())
    return [p for p in PACKS.values() if not p.get("vip")]

def list_free_packs() -> list:
    return [p for p in PACKS.values() if not p.get("vip")]

def list_vip_packs() -> list:
    return [p for p in PACKS.values() if p.get("vip") and not p.get("god")]

def list_god_packs() -> list:
    return [p for p in PACKS.values() if p.get("god")]
