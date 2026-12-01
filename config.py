# config.py
import os
from pathlib import Path

# === ENV (Railway / .env) ===
MAIN_BOT_TOKEN = os.getenv("MAIN_BOT_TOKEN", "YOUR_MAIN_BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "8517129681"))

API_ID = int(os.getenv("API_ID", "0"))
API_HASH = os.getenv("API_HASH", "your_api_hash")

# === LIMITS ===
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

# === PATHS ===
BASE_DIR = Path(__file__).resolve().parent
SESSIONS_DIR = BASE_DIR / "data" / "sessions"
ARCHIVES_DIR = BASE_DIR / "data" / "archives"
TDATA_DIR = BASE_DIR / "data" / "tdata"
DB_PATH = BASE_DIR / "data" / "sputnik.db"

SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
ARCHIVES_DIR.mkdir(parents=True, exist_ok=True)
TDATA_DIR.mkdir(parents=True, exist_ok=True)

START_TEXT = (
    "<b>Sputnik</b>\n"
    "══════════════════\n"
    "Создавай тематические боты\n"
    "и получай сессии.\n\n"
    "Owner · @Adpuan\n"
    "News · @Adpianovich"
)
