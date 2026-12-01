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
            try: await bot.session.close()
            except: pass

    task = asyncio.create_task(run())
    _running[bot_id] = (bot, task)
    await update_bot(bot_id, status="running")

async def stop_all():
    for bid, (bot, task) in list(_running.items()):
        task.cancel()
        try: await task
        except: pass
        try: await bot.session.close()
        except: pass
    _running.clear()
