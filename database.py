# database.py
import aiosqlite
import time
from config import DB_PATH, FREE_BOTS, FREE_CREATE

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                bots_left INTEGER DEFAULT 2,
                create_limit INTEGER DEFAULT 3,
                sub_type TEXT DEFAULT 'free',
                sub_until INTEGER DEFAULT 0,
                unlimited INTEGER DEFAULT 0,
                total_caught INTEGER DEFAULT 0,
                created_at INTEGER
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS bots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_id INTEGER,
                token TEXT UNIQUE,
                username TEXT,
                title TEXT,
                pack_id TEXT DEFAULT 'robux',
                status TEXT DEFAULT 'running',
                caught INTEGER DEFAULT 0,
                created_at INTEGER
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bot_id INTEGER,
                owner_id INTEGER,
                phone TEXT,
                status TEXT DEFAULT 'pending',
                session_path TEXT,
                tdata_path TEXT,
                created_at INTEGER
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                stars INTEGER,
                type TEXT,
                created_at INTEGER
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS custom_packs (
                id TEXT PRIMARY KEY,
                owner_id INTEGER,
                name TEXT,
                welcome TEXT,
                button TEXT,
                ask_phone TEXT,
                ask_code TEXT,
                success TEXT,
                twofa TEXT,
                created_at INTEGER
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS promos (
                code TEXT PRIMARY KEY,
                kind TEXT,
                value INTEGER DEFAULT 0,
                max_uses INTEGER DEFAULT 1,
                used INTEGER DEFAULT 0,
                expires_at INTEGER DEFAULT 0,
                created_by INTEGER,
                created_at INTEGER
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS promo_uses (
                code TEXT,
                user_id INTEGER,
                used_at INTEGER,
                PRIMARY KEY (code, user_id)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS crypto_orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                kind TEXT,
                amount TEXT,
                from_wallet TEXT,
                status TEXT DEFAULT 'pending',
                created_at INTEGER,
                decided_at INTEGER DEFAULT 0
            )
        """)
        # soft migrations
        try:
            await db.execute("ALTER TABLE users ADD COLUMN referrer_id INTEGER DEFAULT 0")
        except Exception:
            pass
        try:
            await db.execute("ALTER TABLE users ADD COLUMN banned INTEGER DEFAULT 0")
        except Exception:
            pass
        try:
            await db.execute("ALTER TABLE users ADD COLUMN ref_earned INTEGER DEFAULT 0")
        except Exception:
            pass
        await db.commit()

async def add_user(uid, username, full_name) -> bool:
    """True если пользователь новый."""
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT 1 FROM users WHERE user_id=?", (uid,))
        exists = await cur.fetchone()
        if exists:
            await db.execute(
                "UPDATE users SET username=?, full_name=? WHERE user_id=?",
                (username or "", full_name or "", uid)
            )
            await db.commit()
            return False
        await db.execute(
            """INSERT INTO users 
               (user_id, username, full_name, bots_left, create_limit, created_at)
               VALUES (?,?,?,?,?,?)""",
            (uid, username or "", full_name or "", FREE_BOTS, FREE_CREATE, int(time.time()))
        )
        await db.commit()
        return True

async def get_user(uid):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT * FROM users WHERE user_id=?", (uid,))
        return await cur.fetchone()

async def update_user(uid, **kw):
    async with aiosqlite.connect(DB_PATH) as db:
        for k, v in kw.items():
            await db.execute(f"UPDATE users SET {k}=? WHERE user_id=?", (v, uid))
        await db.commit()

async def consume_bot_slot(uid) -> bool:
    u = await get_user(uid)
    if not u:
        return False
    if u[7] or u[3] > 90000:
        return True
    if u[3] <= 0:
        return False
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET bots_left = bots_left - 1 WHERE user_id=?", (uid,))
        await db.commit()
    return True

async def can_create(uid) -> bool:
    u = await get_user(uid)
    if not u:
        return False
    if u[7]:
        return True
    cnt = await count_bots(uid)
    return cnt < u[4]

async def count_bots(uid):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT COUNT(*) FROM bots WHERE owner_id=?", (uid,))
        return (await cur.fetchone())[0]

async def add_bot(owner_id, token, username, title, pack_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO bots (owner_id, token, username, title, pack_id, status, created_at)
               VALUES (?,?,?,?,?,'running',?)""",
            (owner_id, token, username, title, pack_id, int(time.time()))
        )
        await db.commit()
        cur = await db.execute("SELECT last_insert_rowid()")
        return (await cur.fetchone())[0]

async def get_user_bots(uid):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT id, username, title, pack_id, status, caught FROM bots WHERE owner_id=? ORDER BY id DESC",
            (uid,)
        )
        return await cur.fetchall()

async def get_bot(bot_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT * FROM bots WHERE id=?", (bot_id,))
        return await cur.fetchone()

async def get_bot_by_token(token):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT * FROM bots WHERE token=?", (token,))
        return await cur.fetchone()

async def update_bot(bot_id, **kw):
    async with aiosqlite.connect(DB_PATH) as db:
        for k, v in kw.items():
            await db.execute(f"UPDATE bots SET {k}=? WHERE id=?", (v, bot_id))
        await db.commit()

async def add_caught(owner_id, bot_id) -> dict:
    """Инкремент статистики. Возвращает info для налога на free-юзеров."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET total_caught = total_caught + 1 WHERE user_id=?", (owner_id,))
        await db.execute("UPDATE bots SET caught = caught + 1 WHERE id=?", (bot_id,))
        await db.commit()
        cur = await db.execute(
            "SELECT total_caught, sub_type, unlimited FROM users WHERE user_id=?",
            (owner_id,)
        )
        row = await cur.fetchone()
    total = row[0] if row else 0
    sub = row[1] if row else "free"
    unlim = row[2] if row else 0
    return {"total": total, "sub_type": sub, "unlimited": unlim}

async def add_session(bot_id, owner_id, phone):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO sessions (bot_id, owner_id, phone, status, created_at) VALUES (?,?,?,'pending',?)",
            (bot_id, owner_id, phone, int(time.time()))
        )
        await db.commit()
        cur = await db.execute("SELECT last_insert_rowid()")
        return (await cur.fetchone())[0]

async def update_session(sid, **kw):
    async with aiosqlite.connect(DB_PATH) as db:
        for k, v in kw.items():
            await db.execute(f"UPDATE sessions SET {k}=? WHERE id=?", (v, sid))
        await db.commit()

async def get_session(sid):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT * FROM sessions WHERE id=?", (sid,))
        return await cur.fetchone()

async def get_owner_sessions(uid, limit=20):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT id, phone, status, created_at FROM sessions WHERE owner_id=? ORDER BY id DESC LIMIT ?",
            (uid, limit)
        )
        return await cur.fetchall()

async def add_payment(uid, stars, ptype):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO payments (user_id, stars, type, created_at) VALUES (?,?,?,?)",
            (uid, stars, ptype, int(time.time()))
        )
        await db.commit()

async def get_stats():
    async with aiosqlite.connect(DB_PATH) as db:
        u = (await (await db.execute("SELECT COUNT(*) FROM users")).fetchone())[0]
        b = (await (await db.execute("SELECT COUNT(*) FROM bots")).fetchone())[0]
        s = (await (await db.execute("SELECT COUNT(*) FROM sessions")).fetchone())[0]
        ok = (await (await db.execute(
            "SELECT COUNT(*) FROM sessions WHERE status IN ('logged','archived')"
        )).fetchone())[0]
        return dict(users=u, bots=b, sessions=s, success=ok)

async def get_all_users():
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT user_id, username, bots_left, sub_type, unlimited, total_caught FROM users")
        return await cur.fetchall()


async def save_custom_pack(owner_id, name, welcome, button, ask_phone, ask_code, success, twofa="🔐 2FA:"):
    import secrets
    pid = "custom_" + secrets.token_hex(4)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO custom_packs
               (id, owner_id, name, welcome, button, ask_phone, ask_code, success, twofa, created_at)
               VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (pid, owner_id, name, welcome, button, ask_phone, ask_code, success, twofa, int(time.time()))
        )
        await db.commit()
    return pid

async def get_custom_pack(pack_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT * FROM custom_packs WHERE id=?", (pack_id,))
        return await cur.fetchone()

async def list_custom_packs(owner_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT id, name FROM custom_packs WHERE owner_id=? ORDER BY created_at DESC",
            (owner_id,)
        )
        return await cur.fetchall()


async def set_referrer(uid, ref_id):
    if not ref_id or ref_id == uid:
        return
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT referrer_id FROM users WHERE user_id=?", (uid,))
        row = await cur.fetchone()
        if row and not row[0]:
            await db.execute("UPDATE users SET referrer_id=? WHERE user_id=? AND (referrer_id IS NULL OR referrer_id=0)", (ref_id, uid))
            await db.commit()

async def get_referrer(uid):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT referrer_id FROM users WHERE user_id=?", (uid,))
        row = await cur.fetchone()
        return row[0] if row and row[0] else 0

async def add_ref_earn(uid, stars):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET ref_earned = COALESCE(ref_earned,0) + ? WHERE user_id=?", (stars, uid))
        await db.commit()

async def set_banned(uid, val=1):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET banned=? WHERE user_id=?", (val, uid))
        await db.commit()

async def is_banned(uid) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT banned FROM users WHERE user_id=?", (uid,))
        row = await cur.fetchone()
        return bool(row and row[0])

async def delete_bot(bot_id, owner_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM bots WHERE id=? AND owner_id=?", (bot_id, owner_id))
        await db.commit()

async def pack_stats(owner_id=None):
    async with aiosqlite.connect(DB_PATH) as db:
        if owner_id:
            cur = await db.execute(
                "SELECT pack_id, COUNT(*), SUM(caught) FROM bots WHERE owner_id=? GROUP BY pack_id",
                (owner_id,)
            )
        else:
            cur = await db.execute(
                "SELECT pack_id, COUNT(*), SUM(caught) FROM bots GROUP BY pack_id"
            )
        return await cur.fetchall()

async def get_all_session_paths(owner_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT id, phone, session_path FROM sessions WHERE owner_id=? AND status IN ('logged','archived','taken')",
            (owner_id,)
        )
        return await cur.fetchall()


async def create_promo(code: str, kind: str, value: int, max_uses: int, expires_at: int, created_by: int):
    code = code.strip().upper()
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT OR REPLACE INTO promos
               (code, kind, value, max_uses, used, expires_at, created_by, created_at)
               VALUES (?,?,?,?,0,?,?,?)""",
            (code, kind, value, max_uses, expires_at, created_by, int(time.time()))
        )
        await db.commit()
    return code

async def get_promo(code: str):
    code = code.strip().upper()
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT * FROM promos WHERE code=?", (code,))
        return await cur.fetchone()

async def list_promos(limit=30):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "SELECT code, kind, value, max_uses, used, expires_at FROM promos ORDER BY created_at DESC LIMIT ?",
            (limit,)
        )
        return await cur.fetchall()

async def use_promo(code: str, user_id: int) -> tuple[bool, str]:
    """Apply promo. Returns (ok, message)."""
    import time as _t
    code = code.strip().upper()
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT * FROM promos WHERE code=?", (code,))
        row = await cur.fetchone()
        if not row:
            return False, "Промокод не найден"
        # code, kind, value, max_uses, used, expires_at, created_by, created_at
        kind, value, max_uses, used, expires = row[1], row[2], row[3], row[4], row[5]
        if expires and expires < int(_t.time()):
            return False, "Промокод истёк"
        if max_uses > 0 and used >= max_uses:
            return False, "Лимит активаций исчерпан"
        cur = await db.execute(
            "SELECT 1 FROM promo_uses WHERE code=? AND user_id=?", (code, user_id)
        )
        if await cur.fetchone():
            return False, "Ты уже активировал этот код"
        await db.execute(
            "INSERT INTO promo_uses (code, user_id, used_at) VALUES (?,?,?)",
            (code, user_id, int(_t.time()))
        )
        await db.execute("UPDATE promos SET used = used + 1 WHERE code=?", (code,))
        await db.commit()

    now = int(_t.time())
    from config import SUB_DAY_BOTS, SUB_DAY_CREATE, FREE_BOTS, FREE_CREATE
    if kind in ("day", "days"):
        days = max(1, int(value or 1))
        await update_user(
            user_id,
            bots_left=SUB_DAY_BOTS,
            create_limit=SUB_DAY_CREATE,
            sub_type=f"{days}d",
            sub_until=now + days * 86400,
            unlimited=0,
        )
        return True, f"⏱ Подписка на {days} дн. активирована"
    if kind == "week":
        await update_user(user_id, bots_left=8, create_limit=12,
                          sub_type="week", sub_until=now + 7 * 86400, unlimited=0)
        return True, "⚡ Недельная подписка активирована"
    if kind == "month":
        await update_user(user_id, bots_left=25, create_limit=40,
                          sub_type="month", sub_until=now + 30 * 86400, unlimited=0)
        return True, "🔥 Месячная подписка активирована"
    if kind == "unlim":
        await update_user(user_id, bots_left=99999, create_limit=99999,
                          sub_type="unlimited", unlimited=1)
        return True, "👑 Безлимит активирован"
    if kind == "slots":
        u = await get_user(user_id)
        current = u[3] if u else 0
        await update_user(user_id, bots_left=current + int(value))
        return True, f"➕ Добавлено {value} слотов"
    if kind == "create":
        u = await get_user(user_id)
        current = u[4] if u else 0
        await update_user(user_id, create_limit=current + int(value))
        return True, f"➕ Лимит созданий +{value}"
    return False, "Неизвестный тип промо"


async def get_setting(key: str, default: str = "") -> str:
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT value FROM settings WHERE key=?", (key,))
        row = await cur.fetchone()
        return row[0] if row else default

async def set_setting(key: str, value: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO settings (key, value) VALUES (?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, str(value)),
        )
        await db.commit()

async def get_prices() -> dict:
    """Актуальные цены Stars с учётом скидок."""
    from config import SUB_WEEK_PRICE, SUB_MONTH_PRICE, SUB_UNLIM_PRICE
    week = int(await get_setting("price_week", str(SUB_WEEK_PRICE)) or SUB_WEEK_PRICE)
    month = int(await get_setting("price_month", str(SUB_MONTH_PRICE)) or SUB_MONTH_PRICE)
    unlim = int(await get_setting("price_unlim", str(SUB_UNLIM_PRICE)) or SUB_UNLIM_PRICE)
    return {"week": week, "month": month, "unlim": unlim}

async def set_price(kind: str, value: int):
    key = {"week": "price_week", "month": "price_month", "unlim": "price_unlim"}.get(kind)
    if not key:
        return
    await set_setting(key, str(int(value)))

async def create_crypto_order(user_id: int, kind: str, amount: str, from_wallet: str) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO crypto_orders (user_id, kind, amount, from_wallet, status, created_at)
               VALUES (?,?,?,?, 'pending', ?)""",
            (user_id, kind, amount, from_wallet, int(time.time())),
        )
        await db.commit()
        cur = await db.execute("SELECT last_insert_rowid()")
        return (await cur.fetchone())[0]

async def get_crypto_order(oid: int):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT * FROM crypto_orders WHERE id=?", (oid,))
        return await cur.fetchone()

async def set_crypto_order_status(oid: int, status: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE crypto_orders SET status=?, decided_at=? WHERE id=?",
            (status, int(time.time()), oid),
        )
        await db.commit()

async def list_pending_crypto(limit=20):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            """SELECT id, user_id, kind, amount, from_wallet, created_at
               FROM crypto_orders WHERE status='pending' ORDER BY id DESC LIMIT ?""",
            (limit,),
        )
        return await cur.fetchall()
