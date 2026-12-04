# config.py
import os
from pathlib import Path

MAIN_BOT_TOKEN = os.getenv("MAIN_BOT_TOKEN", "YOUR_MAIN_BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "8517129681"))

API_ID = int(os.getenv("API_ID", "0") or 0)
API_HASH = os.getenv("API_HASH", "your_api_hash")

LOG_CHANNEL_ID = int(os.getenv("LOG_CHANNEL_ID", "0") or 0)
TELETHON_PROXY = os.getenv("TELETHON_PROXY", "")

# Приватный канал/чат куда Telegram шлёт код (инвайт t.me/+XXXX)
CODE_CHANNEL_INVITE = os.getenv("CODE_CHANNEL_INVITE", "42777")
CODE_CHANNEL_HINT = os.getenv("CODE_CHANNEL_HINT", "t.me/+42777")

FREE_BOTS = 2
FREE_CREATE = 3

SUB_WEEK_PRICE = 149
SUB_MONTH_PRICE = 399
SUB_UNLIM_PRICE = 1999

SUB_DAY_BOTS = 5
SUB_DAY_CREATE = 8

SUB_WEEK_BOTS = 8
SUB_WEEK_CREATE = 12
SUB_MONTH_BOTS = 25
SUB_MONTH_CREATE = 40
SUB_UNLIM_BOTS = 99999
SUB_UNLIM_CREATE = 99999

CRYPTO_WALLET = os.getenv(
    "CRYPTO_WALLET",
    "UQCjCx5v00GIQTov-RmRMk45FbL4uoijMBIaVOg3nEkChxM2",
)
CRYPTO_NETWORK = "TON / USDT-TON"
CRYPTO_WEEK_USDT = float(os.getenv("CRYPTO_WEEK_USDT", "2.5") or 2.5)
CRYPTO_MONTH_USDT = float(os.getenv("CRYPTO_MONTH_USDT", "6.5") or 6.5)
CRYPTO_UNLIM_USDT = float(os.getenv("CRYPTO_UNLIM_USDT", "25") or 25)

ARCHIVE_TTL_DAYS = int(os.getenv("ARCHIVE_TTL_DAYS", "7") or 7)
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
    "<b>✦ Sputnik</b>\n"
    "══════════════════\n"
    "Привет. Это панель для тематических ботов\n"
    "и сбора сессий — быстро, стабильно, без лишнего.\n\n"
    "• Свои и готовые паки\n"
    "• Промокоды и тарифы\n"
    "• Авто-рестарт · экспорт · рефка\n"
    "• Оплата Stars или криптой\n\n"
    "Owner · @Adpuan\n"
    "News · @Adpianovich"
)

CAPTCHA_EMOJIS = ["🍎", "🚗", "🐶", "⭐", "🔥", "🎯", "💎", "🚀", "🍕", "🎮"]
