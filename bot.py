# bot.py
import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from config import BOT_TOKEN, validate_config, logger
from utils.database import init_db

from menu.start import router as start_router
from menu.prices import router as prices_router
from menu.booking import router as booking_router
from menu.route import router as route_router
from menu.reviews import router as reviews_router
from menu.support import router as support_router
from admin.panel import router as admin_router
from admin.panel import start_scheduler


async def main():
    try:
        validate_config()
    except ValueError as e:
        logger.error(f"❌ Ошибка конфигурации: {e}")
        return

    # 🔥 Инициализация базы данных (создаст файл bot.db, если нет)
    init_db()

    bot = Bot(token=BOT_TOKEN)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    dp.include_router(start_router)
    dp.include_router(prices_router)
    dp.include_router(booking_router)
    dp.include_router(route_router)
    dp.include_router(reviews_router)
    dp.include_router(support_router)
    dp.include_router(admin_router)

    logger.info("🚀 Бот успешно запущен и готов к работе!")

    scheduler_task = asyncio.create_task(start_scheduler(bot))
    try:
        await dp.start_polling(bot)
    finally:
        scheduler_task.cancel()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 Бот остановлен пользователем")