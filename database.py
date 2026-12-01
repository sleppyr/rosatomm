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
        await db.commit()

async def add_user(uid, username, full_name):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT OR IGNORE INTO users 
               (user_id, username, full_name, bots_left, create_limit, created_at)
               VALUES (?,?,?,?,?,?)""",
            (uid, username or "", full_name or "", FREE_BOTS, FREE_CREATE, int(time.time()))
        )
        await db.commit()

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

async def add_caught(owner_id, bot_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET total_caught = total_caught + 1 WHERE user_id=?", (owner_id,))
        await db.execute("UPDATE bots SET caught = caught + 1 WHERE id=?", (bot_id,))
        await db.commit()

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
