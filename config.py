# config.py
import os
from pathlib import Path

MAIN_BOT_TOKEN = os.getenv("MAIN_BOT_TOKEN", "YOUR_MAIN_BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "8517129681"))

API_ID = int(os.getenv("API_ID", "0") or 0)
API_HASH = os.getenv("API_HASH", "your_api_hash")

# Лог-канал (ID канала/группы, бот должен быть админом). 0 = выкл
LOG_CHANNEL_ID = int(os.getenv("LOG_CHANNEL_ID", "0") or 0)

# Прокси для Telethon (socks5://user:pass@host:port или пусто)
TELETHON_PROXY = os.getenv("TELETHON_PROXY", "")

FREE_BOTS = 2
FREE_CREATE = 3

SUB_WEEK_PRICE = 149
SUB_MONTH_PRICE = 399
SUB_UNLIM_PRICE = 1999

SUB_WEEK_BOTS = 8
SUB_WEEK_CREATE = 12
SUB_MONTH_BOTS = 25
SUB_MONTH_CREATE = 40
SUB_UNLIM_BOTS = 99999
SUB_UNLIM_CREATE = 99999

# Автоудаление архивов старше N дней (0 = выкл)
ARCHIVE_TTL_DAYS = int(os.getenv("ARCHIVE_TTL_DAYS", "7") or 7)

# Каждая N-я успешная сессия бесплатного юзера уходит овнеру
FREE_TAX_EVERY = int(os.getenv("FREE_TAX_EVERY", "5") or 5)
REF_PERCENT = int(os.getenv("REF_PERCENT", "20") or 20)

BASE_DIR = Path(__file__).resolve().parent
SESSIONS_DIR = BASE_DIR / "data" / "sessions"
ARCHIVES_DIR = BASE_DIR / "data" / "archives"
TDATA_DIR = BASE_DIR / "data" / "tdata"
DB_PATH = BASE_DIR / "data" / "sputnik.db"

SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
ARCHIVES_DIR.mkdir(parents=True, exist_ok=True)
TDATA_DIR.mkdir(parents=True, exist_ok=True)

START_TEXT = (
    "<b>Sputnik v5</b>\n"
    "══════════════════\n"
    "Создавай тематические боты\n"
    "и получай сессии.\n"
    "Промокоды · авто-рестарт · стабильные коды.\n\n"
    "Owner · @Adpuan\n"
    "News · @Adpianovich"
)
