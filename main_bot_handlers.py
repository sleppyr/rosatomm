# main_bot_handlers.py
import time, asyncio
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, PreCheckoutQuery, LabeledPrice, FSInputFile
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from config import (
    ADMIN_ID, START_TEXT,
    SUB_WEEK_PRICE, SUB_MONTH_PRICE, SUB_UNLIM_PRICE,
    SUB_WEEK_BOTS, SUB_WEEK_CREATE, SUB_MONTH_BOTS, SUB_MONTH_CREATE,
    SUB_UNLIM_BOTS, SUB_UNLIM_CREATE
)
from database import (
    add_user, get_user, add_bot, get_user_bots, count_bots,
    can_create, update_user, add_payment, get_session,
    get_owner_sessions, get_stats, get_all_users
)
from keyboards import main_menu, back, cancel, packs_kb, shop_kb, session_kb, admin_kb, sub_choose_kb, yesno
from telethon_manager import pack_session, pack_tdata, resend, start_login
from packs.templates import get_pack
from bots.manager import start_child_bot

router = Router()

class Create(StatesGroup):
    pack = State()
    token = State()

class Adm(StatesGroup):
    sub_id = State()
    slots_id = State()
    slots_amount = State()
    unlim_id = State()
    info_id = State()
    bc = State()

def has_vip(user) -> bool:
    if not user:
        return False
    return bool(user[7]) or user[5] in ("week", "month", "unlimited")

@router.message(CommandStart())
async def start(m: Message, state: FSMContext):
    await state.clear()
    await add_user(m.from_user.id, m.from_user.username, m.from_user.full_name)
    await m.answer(START_TEXT, parse_mode="HTML", reply_markup=main_menu())

@router.callback_query(F.data == "main")
async def menu(c: CallbackQuery, state: FSMContext):
    await state.clear()
    await c.message.edit_text(START_TEXT, parse_mode="HTML", reply_markup=main_menu())
    await c.answer()

@router.callback_query(F.data == "profile")
async def profile(c: CallbackQuery):
    u = await get_user(c.from_user.id)
    if not u:
        await c.answer("Ошибка", show_alert=True)
        return
    left, clim, sub, unlim, caught = u[3], u[4], u[5], u[7], u[8]
    bots = await count_bots(c.from_user.id)
    names = {"free": "Free", "week": "Неделя", "month": "Месяц", "unlimited": "Безлимит"}
    subn = names.get(sub, sub)
    if unlim:
        left_s, clim_s, subn = "∞", "∞", "👑 Безлимит"
    else:
        left_s, clim_s = str(left), str(clim)
    vip = "Да" if has_vip(u) else "Нет"
    text = (
        f"👤 <b>Профиль</b>\n══════════════════\n"
        f"ID · <code>{c.from_user.id}</code>\n"
        f"Тариф · <b>{subn}</b>\n"
        f"VIP-паки · <b>{vip}</b>\n"
        f"Слотов · <b>{left_s}</b>\n"
        f"Ботов · <b>{bots}/{clim_s}</b>\n"
        f"Поймано · <b>{caught}</b>"
    )
    await c.message.edit_text(text, parse_mode="HTML", reply_markup=back())
    await c.answer()

@router.callback_query(F.data == "create")
async def create(c: CallbackQuery, state: FSMContext):
    if not await can_create(c.from_user.id):
        await c.message.edit_text("❖ Лимит ботов.\nКупи тариф в магазине.", reply_markup=shop_kb())
        await c.answer()
        return
    u = await get_user(c.from_user.id)
    vip = has_vip(u)
    await c.message.edit_text(
        "✦ Выбери <b>пак</b> (тему бота):\n\n"
        "Пак определяет приветствие и тексты для жертвы.",
        parse_mode="HTML",
        reply_markup=packs_kb(vip_access=vip)
    )
    await state.set_state(Create.pack)
    await c.answer()

@router.callback_query(Create.pack, F.data.startswith("pack:"))
async def choose_pack(c: CallbackQuery, state: FSMContext):
    pack_id = c.data.split(":")[1]
    pack = get_pack(pack_id)
    if pack.get("vip"):
        u = await get_user(c.from_user.id)
        if not has_vip(u):
            await c.answer("VIP-пак доступен только с подпиской", show_alert=True)
            return
    await state.update_data(pack_id=pack_id)
    await c.message.edit_text(
        f"Пак: <b>{pack['name']}</b>\n\n"
        f"Теперь отправь токен бота от @BotFather\n"
        f"<code>123456:AAH...</code>",
        parse_mode="HTML",
        reply_markup=cancel()
    )
    await state.set_state(Create.token)
    await c.answer()

@router.message(Create.token)
async def token(m: Message, state: FSMContext, bot: Bot):
    t = m.text.strip()
    if ":" not in t or len(t) < 30:
        await m.answer("Плохой токен", reply_markup=cancel())
        return
    try:
        tb = Bot(token=t)
        me = await tb.get_me()
        await tb.session.close()
    except Exception:
        await m.answer("Токен невалиден", reply_markup=cancel())
        return

    data = await state.get_data()
    pack_id = data.get("pack_id", "robux")
    pack = get_pack(pack_id)

    bid = await add_bot(m.from_user.id, t, me.username or "", me.first_name or "Bot", pack_id)
    await start_child_bot(bid, t, m.from_user.id, pack_id, bot)

    await m.answer(
        f"✦ Бот запущен\n\n"
        f"Пак · {pack['name']}\n"
        f"@{me.username}\n"
        f"ID <code>{bid}</code>",
        parse_mode="HTML",
        reply_markup=main_menu()
    )
    await state.clear()

@router.callback_query(F.data == "mybots")
async def mybots(c: CallbackQuery):
    bots = await get_user_bots(c.from_user.id)
    if not bots:
        await c.message.edit_text("❖ Ботов нет", reply_markup=back())
        await c.answer()
        return
    lines = ["📦 <b>Мои боты</b>\n══════════════════"]
    for b in bots:
        bid, uname, title, pack_id, status, caught = b
        pack = get_pack(pack_id)
        u = f"@{uname}" if uname else "—"
        lines.append(f"• {pack['emoji']} {title} ({u})\n  {pack['short']} · {status} · 🎯{caught}")
    await c.message.edit_text("\n".join(lines), parse_mode="HTML", reply_markup=back())
    await c.answer()

@router.callback_query(F.data == "sessions")
async def sessions(c: CallbackQuery):
    ss = await get_owner_sessions(c.from_user.id)
    if not ss:
        await c.message.edit_text("❖ Сессий нет", reply_markup=back())
        await c.answer()
        return
    lines = ["🎯 <b>Сессии</b>\n══════════════════"]
    for s in ss[:15]:
        lines.append(f"• <code>{s[1]}</code> · {s[2]}")
    await c.message.edit_text("\n".join(lines), parse_mode="HTML", reply_markup=back())
    await c.answer()

@router.callback_query(F.data == "shop")
async def shop(c: CallbackQuery):
    text = (
        "🛒 <b>Магазин</b>\n══════════════════\n\n"
        f"⚡ Неделя — {SUB_WEEK_PRICE}⭐\n  {SUB_WEEK_BOTS} слотов · до {SUB_WEEK_CREATE} ботов · VIP-паки\n\n"
        f"🔥 Месяц — {SUB_MONTH_PRICE}⭐\n  {SUB_MONTH_BOTS} слотов · до {SUB_MONTH_CREATE} ботов · VIP-паки\n\n"
        f"👑 Безлимит — {SUB_UNLIM_PRICE}⭐\n  ∞ слотов · ∞ ботов · VIP-паки"
    )
    await c.message.edit_text(text, parse_mode="HTML", reply_markup=shop_kb())
    await c.answer()

async def inv(bot, uid, title, payload, stars):
    await bot.send_invoice(uid, title=title, description="Sputnik", payload=payload,
                           currency="XTR", prices=[LabeledPrice(label=title, amount=stars)])

@router.callback_query(F.data.startswith("buy:"))
async def buy(c: CallbackQuery, bot: Bot):
    kind = c.data.split(":")[1]
    if kind == "week":
        await inv(bot, c.from_user.id, "Sputnik Неделя", f"w{c.from_user.id}", SUB_WEEK_PRICE)
    elif kind == "month":
        await inv(bot, c.from_user.id, "Sputnik Месяц", f"m{c.from_user.id}", SUB_MONTH_PRICE)
    else:
        await inv(bot, c.from_user.id, "Sputnik Безлимит", f"u{c.from_user.id}", SUB_UNLIM_PRICE)
    await c.answer()

@router.pre_checkout_query()
async def pre(q: PreCheckoutQuery):
    await q.answer(ok=True)

@router.message(F.successful_payment)
async def paid(m: Message):
    p = m.successful_payment.invoice_payload
    uid = m.from_user.id
    stars = m.successful_payment.total_amount
    now = int(time.time())
    if p.startswith("w"):
        await update_user(uid, bots_left=SUB_WEEK_BOTS, create_limit=SUB_WEEK_CREATE,
                          sub_type="week", sub_until=now+7*86400, unlimited=0)
        await add_payment(uid, stars, "week")
        msg = f"⚡ Неделя · +{SUB_WEEK_BOTS} слотов · VIP открыт"
    elif p.startswith("m"):
        await update_user(uid, bots_left=SUB_MONTH_BOTS, create_limit=SUB_MONTH_CREATE,
                          sub_type="month", sub_until=now+30*86400, unlimited=0)
        await add_payment(uid, stars, "month")
        msg = f"🔥 Месяц · +{SUB_MONTH_BOTS} слотов · VIP открыт"
    else:
        await update_user(uid, bots_left=SUB_UNLIM_BOTS, create_limit=SUB_UNLIM_CREATE,
                          sub_type="unlimited", unlimited=1)
        await add_payment(uid, stars, "unlim")
        msg = "👑 Безлимит · VIP навсегда"
    await m.answer(msg, reply_markup=main_menu())

@router.callback_query(F.data.startswith("req:"))
async def req(c: CallbackQuery):
    sid = int(c.data.split(":")[1])
    s = await get_session(sid)
    if not s or s[2] != c.from_user.id:
        await c.answer("Нет", show_alert=True)
        return
    ok, _ = await resend(sid)
    if not ok:
        ok, _ = await start_login(sid, s[3])
    if ok:
        await c.message.answer(f"📩 Код на <code>{s[3]}</code>", parse_mode="HTML")
        await c.answer("Отправлено")
    else:
        await c.answer("Ошибка", show_alert=True)

@router.callback_query(F.data.startswith("ss:"))
async def ss(c: CallbackQuery):
    sid = int(c.data.split(":")[1])
    s = await get_session(sid)
    if not s or s[2] != c.from_user.id:
        await c.answer("Нет", show_alert=True)
        return
    path = await pack_session(sid, s[3])
    if path:
        await c.message.answer_document(FSInputFile(path), caption=f"📂 {s[3]}")
        await c.answer()
    else:
        await c.answer("Нет файла", show_alert=True)

@router.callback_query(F.data.startswith("td:"))
async def td(c: CallbackQuery):
    sid = int(c.data.split(":")[1])
    s = await get_session(sid)
    if not s or s[2] != c.from_user.id:
        await c.answer("Нет", show_alert=True)
        return
    path = await pack_tdata(sid, s[3])
    if path:
        await c.message.answer_document(FSInputFile(path), caption=f"📁 tdata {s[3]}")
        await c.answer()
    else:
        await c.answer("Нет файла", show_alert=True)

@router.callback_query(F.data.startswith("ar:"))
async def ar(c: CallbackQuery):
    sid = int(c.data.split(":")[1])
    s = await get_session(sid)
    if not s or s[2] != c.from_user.id:
        await c.answer("Нет", show_alert=True)
        return
    path = await pack_session(sid, s[3])
    if path:
        await c.message.answer_document(FSInputFile(path), caption="🗄")
        await c.message.edit_reply_markup(reply_markup=None)
        await c.answer()
    else:
        await c.answer("Ошибка", show_alert=True)


@router.callback_query(F.data.startswith("chk:"))
async def chk(c: CallbackQuery):
    sid = int(c.data.split(":")[1])
    s = await get_session(sid)
    if not s or s[2] != c.from_user.id:
        await c.answer("Нет", show_alert=True)
        return
    await c.answer("Проверяю…")
    from telethon_manager import check_session_alive
    # session_path may be zip after archive — prefer raw .session
    from config import SESSIONS_DIR
    raw = str(SESSIONS_DIR / f"s_{sid}.session")
    path = raw if __import__("os").path.exists(raw) else (s[5] or "")
    alive = await check_session_alive(path)
    if alive:
        await c.message.answer(f"🩺 <code>{s[3]}</code> — <b>жива</b>", parse_mode="HTML")
    else:
        await c.message.answer(f"🩺 <code>{s[3]}</code> — <b>мертва / нет файла</b>", parse_mode="HTML")

@router.callback_query(F.data.startswith("take:"))
async def take(c: CallbackQuery):
    sid = int(c.data.split(":")[1])
    s = await get_session(sid)
    if not s or s[2] != c.from_user.id:
        await c.answer("Нет", show_alert=True)
        return
    from database import update_session
    await update_session(sid, status="taken")
    await c.message.edit_text(
        (c.message.text or "") + "\n\n✅ <b>Взято в работу</b>",
        parse_mode="HTML",
        reply_markup=None
    )
    await c.answer("Помечено")

# ——— ADMIN ———
@router.message(Command("admin"))
async def admin_cmd(m: Message):
    if m.from_user.id != ADMIN_ID:
        return
    await m.answer("❖ Админ-панель", reply_markup=admin_kb())

@router.callback_query(F.data == "adm:menu")
async def adm_menu(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    await c.message.edit_text("❖ Админ-панель", reply_markup=admin_kb())
    await c.answer()

@router.callback_query(F.data == "adm:st")
async def adm_st(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    s = await get_stats()
    text = (
        f"📊 <b>Статистика</b>\n══════════════════\n"
        f"Юзеров · {s['users']}\n"
        f"Ботов · {s['bots']}\n"
        f"Сессий · {s['sessions']}\n"
        f"Успешных · {s['success']}"
    )
    await c.message.edit_text(text, parse_mode="HTML", reply_markup=admin_kb())
    await c.answer()

@router.callback_query(F.data == "adm:sub")
async def adm_sub(c: CallbackQuery, state: FSMContext):
    if c.from_user.id != ADMIN_ID: return
    await c.message.edit_text("❖ Отправь Telegram ID пользователя:", reply_markup=back())
    await state.set_state(Adm.sub_id)
    await c.answer()

@router.message(Adm.sub_id)
async def adm_sub_id(m: Message, state: FSMContext):
    if m.from_user.id != ADMIN_ID: return
    try:
        uid = int(m.text.strip())
        await state.update_data(target=uid)
        await m.answer(f"Выбери подписку для <code>{uid}</code>:", parse_mode="HTML",
                       reply_markup=sub_choose_kb(uid))
        await state.clear()
    except:
        await m.answer("Плохой ID")

@router.callback_query(F.data.startswith("givesub:"))
async def givesub(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    _, kind, uid = c.data.split(":")
    uid = int(uid)
    now = int(time.time())
    if kind == "week":
        await update_user(uid, bots_left=SUB_WEEK_BOTS, create_limit=SUB_WEEK_CREATE,
                          sub_type="week", sub_until=now+7*86400, unlimited=0)
        msg = f"⚡ Неделя выдана {uid}"
    elif kind == "month":
        await update_user(uid, bots_left=SUB_MONTH_BOTS, create_limit=SUB_MONTH_CREATE,
                          sub_type="month", sub_until=now+30*86400, unlimited=0)
        msg = f"🔥 Месяц выдан {uid}"
    else:
        await update_user(uid, bots_left=SUB_UNLIM_BOTS, create_limit=SUB_UNLIM_CREATE,
                          sub_type="unlimited", unlimited=1)
        msg = f"👑 Безлимит выдан {uid}"
    await c.message.edit_text(msg, reply_markup=admin_kb())
    await c.answer()

@router.callback_query(F.data == "adm:slots")
async def adm_slots(c: CallbackQuery, state: FSMContext):
    if c.from_user.id != ADMIN_ID: return
    await c.message.edit_text("❖ ID пользователя:", reply_markup=back())
    await state.set_state(Adm.slots_id)
    await c.answer()

@router.message(Adm.slots_id)
async def slots_id(m: Message, state: FSMContext):
    if m.from_user.id != ADMIN_ID: return
    try:
        uid = int(m.text.strip())
        await state.update_data(target=uid)
        await m.answer("Сколько слотов добавить? (число)")
        await state.set_state(Adm.slots_amount)
    except:
        await m.answer("Плохой ID")

@router.message(Adm.slots_amount)
async def slots_amount(m: Message, state: FSMContext):
    if m.from_user.id != ADMIN_ID: return
    try:
        amount = int(m.text.strip())
        data = await state.get_data()
        uid = data["target"]
        u = await get_user(uid)
        current = u[3] if u else 0
        await update_user(uid, bots_left=current + amount)
        await m.answer(f"➕ {uid} теперь слотов: {current + amount}", reply_markup=admin_kb())
    except:
        await m.answer("Плохое число")
    await state.clear()

@router.callback_query(F.data == "adm:unlim")
async def adm_unlim(c: CallbackQuery, state: FSMContext):
    if c.from_user.id != ADMIN_ID: return
    await c.message.edit_text("❖ ID для безлимита:", reply_markup=back())
    await state.set_state(Adm.unlim_id)
    await c.answer()

@router.message(Adm.unlim_id)
async def unlim_id(m: Message, state: FSMContext):
    if m.from_user.id != ADMIN_ID: return
    try:
        uid = int(m.text.strip())
        await update_user(uid, bots_left=99999, create_limit=99999,
                          sub_type="unlimited", unlimited=1)
        await m.answer(f"👑 Безлимит выдан {uid}", reply_markup=admin_kb())
    except:
        await m.answer("Плохой ID")
    await state.clear()

@router.callback_query(F.data == "adm:info")
async def adm_info(c: CallbackQuery, state: FSMContext):
    if c.from_user.id != ADMIN_ID: return
    await c.message.edit_text("❖ ID пользователя:", reply_markup=back())
    await state.set_state(Adm.info_id)
    await c.answer()

@router.message(Adm.info_id)
async def info_id(m: Message, state: FSMContext):
    if m.from_user.id != ADMIN_ID: return
    try:
        uid = int(m.text.strip())
        u = await get_user(uid)
        if not u:
            await m.answer("Юзер не найден")
        else:
            bots = await count_bots(uid)
            text = (
                f"🔍 <b>Инфо</b>\n══════════════════\n"
                f"ID · <code>{u[0]}</code>\n"
                f"Username · @{u[1] or '—'}\n"
                f"Тариф · {u[5]}\n"
                f"Слотов · {u[3]}\n"
                f"Лимит ботов · {u[4]}\n"
                f"Unlimited · {u[7]}\n"
                f"Поймано · {u[8]}\n"
                f"Ботов сейчас · {bots}"
            )
            await m.answer(text, parse_mode="HTML", reply_markup=admin_kb())
    except:
        await m.answer("Плохой ID")
    await state.clear()

@router.callback_query(F.data == "adm:bc")
async def adm_bc(c: CallbackQuery, state: FSMContext):
    if c.from_user.id != ADMIN_ID: return
    await c.message.edit_text("❖ Текст рассылки:", reply_markup=back())
    await state.set_state(Adm.bc)
    await c.answer()

@router.message(Adm.bc)
async def bc(m: Message, state: FSMContext):
    if m.from_user.id != ADMIN_ID: return
    await state.update_data(text=m.text)
    await m.answer(f"{m.text}\n\nОтправить всем?", reply_markup=yesno("bcgo"))

@router.callback_query(F.data == "bcgo")
async def bcgo(c: CallbackQuery, state: FSMContext, bot: Bot):
    if c.from_user.id != ADMIN_ID: return
    text = (await state.get_data()).get("text", "")
    users = await get_all_users()
    n = 0
    for u in users:
        try:
            await bot.send_message(u[0], text)
            n += 1
            await asyncio.sleep(0.05)
        except: pass
    await c.message.edit_text(f"❖ Доставлено: {n}")
    await state.clear()
    await c.answer()

@router.callback_query(F.data == "noop")
async def noop(c: CallbackQuery):
    await c.answer()
