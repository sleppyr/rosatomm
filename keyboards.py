# keyboards.py
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from config import (
    SUB_WEEK_PRICE, SUB_MONTH_PRICE, SUB_UNLIM_PRICE,
)

def main_menu():
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="➕ Создать бота", callback_data="create"))
    b.row(InlineKeyboardButton(text="📦 Мои боты", callback_data="mybots"))
    b.row(
        InlineKeyboardButton(text="🛒 Магазин", callback_data="shop"),
        InlineKeyboardButton(text="🎟 Промокод", callback_data="promo"),
    )
    b.row(
        InlineKeyboardButton(text="👤 Профиль", callback_data="profile"),
        InlineKeyboardButton(text="ℹ️ Помощь", callback_data="help"),
    )
    return b.as_markup()

def back(to="main"):
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="« Назад", callback_data=to))
    return b.as_markup()

def cancel():
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="« Отмена", callback_data="main"))
    return b.as_markup()

def captcha_kb(options: list[str], correct: str):
    b = InlineKeyboardBuilder()
    row = []
    for i, em in enumerate(options):
        row.append(InlineKeyboardButton(text=em, callback_data=f"cap:{em}"))
        if len(row) == 3:
            b.row(*row)
            row = []
    if row:
        b.row(*row)
    return b.as_markup()

def packs_kb(vip_access=False, god_access=False, customs=None):
    from packs.templates import list_free_packs, list_vip_packs, list_god_packs
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="—— Free ——", callback_data="noop"))
    for p in list_free_packs():
        b.row(InlineKeyboardButton(text=p["name"], callback_data=f"pack:{p['id']}"))
    if vip_access:
        b.row(InlineKeyboardButton(text="—— ⭐ VIP ——", callback_data="noop"))
        for p in list_vip_packs():
            b.row(InlineKeyboardButton(text=p["name"], callback_data=f"pack:{p['id']}"))
    if god_access:
        b.row(InlineKeyboardButton(text="—— ⭐ GOD (безлимит) ——", callback_data="noop"))
        for p in list_god_packs():
            b.row(InlineKeyboardButton(text=p["name"], callback_data=f"pack:{p['id']}"))
    if customs:
        b.row(InlineKeyboardButton(text="—— Кастом ——", callback_data="noop"))
        for pid, name in customs[:20]:
            b.row(InlineKeyboardButton(text=f"✏️ {name}", callback_data=f"pack:{pid}"))
    b.row(InlineKeyboardButton(text="✏️ Создать свой пак", callback_data="pack:__newcustom__"))
    b.row(InlineKeyboardButton(text="« Отмена", callback_data="main"))
    return b.as_markup()

def shop_kb(prices: dict | None = None):
    prices = prices or {
        "week": SUB_WEEK_PRICE,
        "month": SUB_MONTH_PRICE,
        "unlim": SUB_UNLIM_PRICE,
    }
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text=f"⚡ Неделя · {prices['week']}⭐", callback_data="buy:week"))
    b.row(InlineKeyboardButton(text=f"🔥 Месяц · {prices['month']}⭐", callback_data="buy:month"))
    b.row(InlineKeyboardButton(text=f"👑 Безлимит · {prices['unlim']}⭐", callback_data="buy:unlim"))
    b.row(InlineKeyboardButton(text="💎 Оплатить криптой", callback_data="crypto:menu"))
    b.row(InlineKeyboardButton(text="« Назад", callback_data="main"))
    return b.as_markup()

def crypto_menu_kb():
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="⚡ Неделя (крипта)", callback_data="crypto:week"))
    b.row(InlineKeyboardButton(text="🔥 Месяц (крипта)", callback_data="crypto:month"))
    b.row(InlineKeyboardButton(text="👑 Безлимит (крипта)", callback_data="crypto:unlim"))
    b.row(InlineKeyboardButton(text="« В магазин", callback_data="shop"))
    return b.as_markup()

def crypto_sent_kb(kind: str):
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="✅ Отправил!", callback_data=f"cryptosent:{kind}"))
    b.row(InlineKeyboardButton(text="« Отмена", callback_data="shop"))
    return b.as_markup()

def crypto_admin_kb(oid: int):
    b = InlineKeyboardBuilder()
    b.row(
        InlineKeyboardButton(text="✅ Подтвердить", callback_data=f"cryptook:{oid}"),
        InlineKeyboardButton(text="❌ Отклонить", callback_data=f"cryptono:{oid}"),
    )
    return b.as_markup()

def session_kb(sid):
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="📩 Запросить код снова", callback_data=f"req:{sid}"))
    b.row(InlineKeyboardButton(text="🩺 Проверить сессию", callback_data=f"chk:{sid}"))
    b.row(
        InlineKeyboardButton(text="📂 .session", callback_data=f"ss:{sid}"),
        InlineKeyboardButton(text="📁 tdata", callback_data=f"td:{sid}")
    )
    b.row(InlineKeyboardButton(text="🗄 Скачать архив", callback_data=f"ar:{sid}"))
    b.row(InlineKeyboardButton(text="✅ Пометить взятым", callback_data=f"take:{sid}"))
    return b.as_markup()

def phone_kb():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📱 Отправить номер", request_contact=True)]],
        resize_keyboard=True, one_time_keyboard=True
    )

def code_kb(cur=""):
    b = InlineKeyboardBuilder()
    shown = (cur + "······")[:6]
    b.row(InlineKeyboardButton(text=f"  {shown}  ", callback_data="noop"))
    for r in range(3):
        row = [InlineKeyboardButton(text=str(r*3+c+1), callback_data=f"d:{r*3+c+1}") for c in range(3)]
        b.row(*row)
    b.row(
        InlineKeyboardButton(text="⌫", callback_data="bs"),
        InlineKeyboardButton(text="0", callback_data="d:0"),
        InlineKeyboardButton(text="✓", callback_data="go")
    )
    return b.as_markup()

def admin_kb():
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="📊 Статистика", callback_data="adm:st"))
    b.row(InlineKeyboardButton(text="📢 Рассылка", callback_data="adm:bc"))
    b.row(InlineKeyboardButton(text="🎁 Выдать подписку", callback_data="adm:sub"))
    b.row(
        InlineKeyboardButton(text="➕ Слоты", callback_data="adm:slots"),
        InlineKeyboardButton(text="👑 Безлимит", callback_data="adm:unlim"),
    )
    b.row(
        InlineKeyboardButton(text="🎟 Создать промо", callback_data="adm:promo"),
        InlineKeyboardButton(text="📋 Список промо", callback_data="adm:promolist"),
    )
    b.row(InlineKeyboardButton(text="🏷 Скидки / цены", callback_data="adm:discount"))
    b.row(InlineKeyboardButton(text="💎 Крипто-заявки", callback_data="adm:crypto"))
    b.row(InlineKeyboardButton(text="🔍 Инфо по ID", callback_data="adm:info"))
    b.row(InlineKeyboardButton(text="👥 Последние юзеры", callback_data="adm:users"))
    b.row(InlineKeyboardButton(text="♻️ Рестарт всех ботов", callback_data="adm:restartall"))
    b.row(InlineKeyboardButton(text="« Назад", callback_data="main"))
    return b.as_markup()

def discount_kb(prices: dict):
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text=f"Неделя сейчас {prices['week']}⭐", callback_data="setprice:week"))
    b.row(InlineKeyboardButton(text=f"Месяц сейчас {prices['month']}⭐", callback_data="setprice:month"))
    b.row(InlineKeyboardButton(text=f"Безлимит сейчас {prices['unlim']}⭐", callback_data="setprice:unlim"))
    b.row(InlineKeyboardButton(text="↺ Сбросить к базовым", callback_data="setprice:reset"))
    b.row(InlineKeyboardButton(text="« Админ", callback_data="adm:menu"))
    return b.as_markup()

def sub_choose_kb(uid: int):
    b = InlineKeyboardBuilder()
    b.row(
        InlineKeyboardButton(text="⏱ 1 день", callback_data=f"givesub:day1:{uid}"),
        InlineKeyboardButton(text="⏱ 2 дня", callback_data=f"givesub:day2:{uid}"),
        InlineKeyboardButton(text="⏱ 3 дня", callback_data=f"givesub:day3:{uid}"),
    )
    b.row(InlineKeyboardButton(text="⚡ Неделя", callback_data=f"givesub:week:{uid}"))
    b.row(InlineKeyboardButton(text="🔥 Месяц", callback_data=f"givesub:month:{uid}"))
    b.row(InlineKeyboardButton(text="👑 Безлимит", callback_data=f"givesub:unlim:{uid}"))
    b.row(InlineKeyboardButton(text="🚫 Забрать подписку", callback_data=f"takesub:{uid}"))
    b.row(InlineKeyboardButton(text="« Назад", callback_data="adm:menu"))
    return b.as_markup()

def yesno(yes, no="main"):
    b = InlineKeyboardBuilder()
    b.row(
        InlineKeyboardButton(text="✓ Да", callback_data=yes),
        InlineKeyboardButton(text="✗ Нет", callback_data=no)
    )
    return b.as_markup()

def admin_user_kb(uid: int):
    b = InlineKeyboardBuilder()
    b.row(
        InlineKeyboardButton(text="⏱ 1д", callback_data=f"givesub:day1:{uid}"),
        InlineKeyboardButton(text="⏱ 2д", callback_data=f"givesub:day2:{uid}"),
        InlineKeyboardButton(text="⏱ 3д", callback_data=f"givesub:day3:{uid}"),
    )
    b.row(
        InlineKeyboardButton(text="⚡ Неделя", callback_data=f"givesub:week:{uid}"),
        InlineKeyboardButton(text="🔥 Месяц", callback_data=f"givesub:month:{uid}"),
    )
    b.row(InlineKeyboardButton(text="👑 Безлимит", callback_data=f"givesub:unlim:{uid}"))
    b.row(
        InlineKeyboardButton(text="➕ +5 слотов", callback_data=f"addslots:{uid}:5"),
        InlineKeyboardButton(text="➖ −5 слотов", callback_data=f"takeslots:{uid}:5"),
    )
    b.row(
        InlineKeyboardButton(text="🚫 Забрать подписку", callback_data=f"takesub:{uid}"),
        InlineKeyboardButton(text="🔍 Инфо", callback_data=f"uinfo:{uid}"),
    )
    b.row(InlineKeyboardButton(text="🚫 Бан", callback_data=f"banuser:{uid}"))
    return b.as_markup()

def bot_manage_kb(bot_id: int):
    b = InlineKeyboardBuilder()
    b.row(
        InlineKeyboardButton(text="⏸ Стоп", callback_data=f"botstop:{bot_id}"),
        InlineKeyboardButton(text="▶️ Старт", callback_data=f"botstart:{bot_id}"),
    )
    b.row(InlineKeyboardButton(text="🗑 Удалить", callback_data=f"botdel:{bot_id}"))
    b.row(InlineKeyboardButton(text="« К списку", callback_data="mybots"))
    return b.as_markup()

def profile_kb():
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="🔗 Рефка", callback_data="ref"))
    b.row(InlineKeyboardButton(text="📦 Экспорт сессий", callback_data="export_all"))
    b.row(InlineKeyboardButton(text="📊 Стата паков", callback_data="packstats"))
    b.row(InlineKeyboardButton(text="« Назад", callback_data="main"))
    return b.as_markup()
