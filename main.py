# main.py
import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from config import MAIN_BOT_TOKEN
from database import init_db
from main_bot_handlers import router
from bots.manager import stop_all

async def main():
    await init_db()
    bot = Bot(token=MAIN_BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)
    print("Sputnik v4 online")
    try:
        await dp.start_polling(bot)
    finally:
        await stop_all()
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
