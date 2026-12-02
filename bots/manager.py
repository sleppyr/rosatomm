# bots/manager.py
import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from phish_bot_handlers import get_phish_router
from database import update_bot

_running = {}

async def start_child_bot(bot_id, token, owner_id, pack_id, main_bot):
    if bot_id in _running:
        return
    bot = Bot(token=token)
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(get_phish_router(token, bot_id, owner_id, pack_id, main_bot))

    async def run():
        try:
            await dp.start_polling(bot)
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
    _running[bot_id] = (bot, task, token, owner_id, pack_id)
    await update_bot(bot_id, status="running")

async def stop_child_bot(bot_id):
    data = _running.pop(bot_id, None)
    if not data:
        await update_bot(bot_id, status="stopped")
        return
    bot, task, *_ = data
    task.cancel()
    try:
        await task
    except Exception:
        pass
    try:
        await bot.session.close()
    except Exception:
        pass
    await update_bot(bot_id, status="stopped")

async def restart_child_bot(bot_id, main_bot):
    data = _running.get(bot_id)
    token = owner_id = pack_id = None
    if data:
        bot, task, token, owner_id, pack_id = data
        await stop_child_bot(bot_id)
    else:
        from database import get_bot
        row = await get_bot(bot_id)
        if not row:
            return False
        # id, owner_id, token, username, title, pack_id, status, caught, created
        token, owner_id, pack_id = row[2], row[1], row[5]
    await start_child_bot(bot_id, token, owner_id, pack_id, main_bot)
    return True

async def stop_all():
    for bid in list(_running.keys()):
        await stop_child_bot(bid)
