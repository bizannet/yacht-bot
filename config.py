import os
import logging
from pathlib import Path
from typing import List, Optional
from dotenv import load_dotenv

load_dotenv()

# === БОТ ===
BOT_TOKEN: str = os.getenv("BOT_TOKEN", "").strip()
if not BOT_TOKEN:
    raise ValueError("❌ BOT_TOKEN не указан в .env!")

DEBUG: bool = os.getenv("DEBUG", "False").lower() in ("true", "1", "yes")
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").upper()

# === АДМИНИСТРИРОВАНИЕ ===
def _parse_int_list(value: str) -> List[int]:
    if not value: return []
    return [int(x.strip()) for x in value.split(",") if x.strip().isdigit()]

ADMIN_GROUP_ID: Optional[int] = (
    int(os.getenv("ADMIN_GROUP_ID", "0"))
    if os.getenv("ADMIN_GROUP_ID", "0").lstrip("-").isdigit() else None
)

ADMIN_USER_IDS: List[int] = _parse_int_list(os.getenv("ADMIN_USER_IDS", ""))

# === КАНАЛ И ПОДДЕРЖКА ===
CHANNEL_USERNAME: str = os.getenv("CHANNEL_USERNAME", "progulkinayahte").lstrip("@")
SUPPORT_CONTACT: str = os.getenv("SUPPORT_CONTACT", "@support").strip()

# === ПУТИ ===
BASE_DIR = Path(__file__).parent
DATA_DIR: Path = BASE_DIR / "data"
LOGS_DIR: Path = BASE_DIR / "logs"

DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# 🔥 ПУТЬ К БАЗЕ ДАННЫХ SQLITE
DATABASE_FILE: Path = DATA_DIR / "bot.db"

# === ЛОГИРОВАНИЕ ===
def setup_logging():
    log_file = LOGS_DIR / "bot.log"
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL),
        format="%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8", mode="a"),
            logging.StreamHandler()
        ]
    )
    logging.getLogger("aiogram").setLevel(logging.WARNING if not DEBUG else logging.INFO)
    return logging.getLogger("bot")

logger = setup_logging()

def validate_config():
    errors = []
    if not BOT_TOKEN: errors.append("BOT_TOKEN не указан")
    if ADMIN_GROUP_ID is None or ADMIN_GROUP_ID == 0: errors.append("ADMIN_GROUP_ID не указан")
    if errors:
        for err in errors: logger.error(f"❌ Ошибка конфигурации: {err}")
        raise ValueError("Конфигурация невалидна. Проверьте .env")
    logger.info("✅ Конфигурация загружена успешно")