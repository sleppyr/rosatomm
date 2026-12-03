# bots/manager.py
import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from phish_bot_handlers import get_phish_router
from database import update_bot, get_bot

_running = {}
_watch_task = None

async def start_child_bot(bot_id, token, owner_id, pack_id, main_bot):
    if bot_id in _running:
        return
    bot = Bot(token=token)
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(get_phish_router(token, bot_id, owner_id, pack_id, main_bot))

    async def run():
        try:
            await dp.start_polling(bot, handle_signals=False)
        except asyncio.CancelledError:
            pass
        except Exception:
            pass
        finally:
            try:
                await bot.session.close()
            except Exception:
                pass

    task = asyncio.create_task(run())
    _running[bot_id] = {
        "bot": bot,
        "task": task,
        "token": token,
        "owner_id": owner_id,
        "pack_id": pack_id,
        "main_bot": main_bot,
        "fails": 0,
    }
    await update_bot(bot_id, status="running")

async def stop_child_bot(bot_id):
    data = _running.pop(bot_id, None)
    if not data:
        await update_bot(bot_id, status="stopped")
        return
    task = data["task"]
    bot = data["bot"]
    task.cancel()
    try:
        await asyncio.wait_for(task, timeout=3)
    except Exception:
        pass
    try:
        await bot.session.close()
    except Exception:
        pass
    await update_bot(bot_id, status="stopped")

async def restart_child_bot(bot_id, main_bot=None):
    data = _running.get(bot_id)
    token = owner_id = pack_id = None
    if data:
        token = data["token"]
        owner_id = data["owner_id"]
        pack_id = data["pack_id"]
        main_bot = main_bot or data.get("main_bot")
        await stop_child_bot(bot_id)
    else:
        row = await get_bot(bot_id)
        if not row:
            return False
        token, owner_id, pack_id = row[2], row[1], row[5]
    if not main_bot:
        return False
    await start_child_bot(bot_id, token, owner_id, pack_id, main_bot)
    return True

async def stop_all():
    global _watch_task
    if _watch_task:
        _watch_task.cancel()
        _watch_task = None
    for bid in list(_running.keys()):
        await stop_child_bot(bid)

async def restart_all(main_bot):
    ids = list(_running.keys())
    for bid in ids:
        await restart_child_bot(bid, main_bot)
    return len(ids)

async def _watchdog():
    while True:
        await asyncio.sleep(45)
        for bid, data in list(_running.items()):
            task = data["task"]
            if task.done():
                data["fails"] = data.get("fails", 0) + 1
                if data["fails"] > 8:
                    continue
                try:
                    await restart_child_bot(bid, data.get("main_bot"))
                except Exception:
                    pass

def ensure_watchdog():
    global _watch_task
    if _watch_task is None or _watch_task.done():
        _watch_task = asyncio.create_task(_watchdog())

def running_count():
    return len(_running)
