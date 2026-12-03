# keyboards.py
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton, LabeledPrice
from aiogram.utils.keyboard import InlineKeyboardBuilder
from config import SUB_WEEK_PRICE, SUB_MONTH_PRICE, SUB_UNLIM_PRICE
from packs.templates import list_free_packs, list_vip_packs, list_god_packs

def main_menu():
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="✦ Создать бота", callback_data="create"))
    b.row(
        InlineKeyboardButton(text="📦 Мои боты", callback_data="mybots"),
        InlineKeyboardButton(text="🎯 Сессии", callback_data="sessions")
    )
    b.row(
        InlineKeyboardButton(text="🛒 Магазин", callback_data="shop"),
        InlineKeyboardButton(text="👤 Профиль", callback_data="profile")
    )
    b.row(
        InlineKeyboardButton(text="🎟 Промокод", callback_data="promo"),
        InlineKeyboardButton(text="✏️ Мои паки", callback_data="mypacks")
    )
    b.row(InlineKeyboardButton(text="🖥 Панель сессий", callback_data="panel"))
    return b.as_markup()

def back():
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="« Назад", callback_data="main"))
    return b.as_markup()

def cancel():
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="« Отмена", callback_data="main"))
    return b.as_markup()

def packs_kb(vip_access: bool = False, god_access: bool = False, customs: list | None = None):
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="—— Обычные ——", callback_data="noop"))
    for p in list_free_packs():
        b.row(InlineKeyboardButton(text=p["name"], callback_data=f"pack:{p['id']}"))
    if vip_access:
        b.row(InlineKeyboardButton(text="—— VIP ——", callback_data="noop"))
        for p in list_vip_packs():
            b.row(InlineKeyboardButton(text=p["name"], callback_data=f"pack:{p['id']}"))
    else:
        b.row(InlineKeyboardButton(text="🔒 VIP-паки (нужна подписка)", callback_data="shop"))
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

def shop_kb():
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text=f"⚡ Неделя · {SUB_WEEK_PRICE}⭐", callback_data="buy:week"))
    b.row(InlineKeyboardButton(text=f"🔥 Месяц · {SUB_MONTH_PRICE}⭐", callback_data="buy:month"))
    b.row(InlineKeyboardButton(text=f"👑 Безлимит · {SUB_UNLIM_PRICE}⭐", callback_data="buy:unlim"))
    b.row(InlineKeyboardButton(text="« Назад", callback_data="main"))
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
    b.row(InlineKeyboardButton(text="🔍 Инфо по ID", callback_data="adm:info"))
    b.row(InlineKeyboardButton(text="👥 Последние юзеры", callback_data="adm:users"))
    b.row(InlineKeyboardButton(text="♻️ Рестарт всех ботов", callback_data="adm:restartall"))
    b.row(InlineKeyboardButton(text="« Назад", callback_data="main"))
    return b.as_markup()

def sub_choose_kb(uid: int):
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="⚡ Неделя", callback_data=f"givesub:week:{uid}"))
    b.row(InlineKeyboardButton(text="🔥 Месяц", callback_data=f"givesub:month:{uid}"))
    b.row(InlineKeyboardButton(text="👑 Безлимит", callback_data=f"givesub:unlim:{uid}"))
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
    """Быстрые действия по воркеру из уведомления."""
    b = InlineKeyboardBuilder()
    b.row(
        InlineKeyboardButton(text="⚡ Неделя", callback_data=f"givesub:week:{uid}"),
        InlineKeyboardButton(text="🔥 Месяц", callback_data=f"givesub:month:{uid}"),
    )
    b.row(InlineKeyboardButton(text="👑 Безлимит", callback_data=f"givesub:unlim:{uid}"))
    b.row(
        InlineKeyboardButton(text="➕ +5 слотов", callback_data=f"addslots:{uid}:5"),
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
