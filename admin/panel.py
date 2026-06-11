# admin/panel.py
import asyncio
from datetime import datetime, timedelta
from aiogram import Router, types, F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile
from config import ADMIN_USER_IDS, ADMIN_GROUP_ID, DATABASE_FILE, logger
from utils.database import get_all_bookings, get_bookings_by_date, get_bookings_by_month
from menu.start import get_main_menu_keyboard

router = Router()


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_USER_IDS


def get_admin_panel_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 Статистика (Сегодня)", callback_data="stats_today")],
        [InlineKeyboardButton(text="📅 Статистика (Месяц)", callback_data="stats_month")],
        [InlineKeyboardButton(text="🔗 Создать ссылку", callback_data="create_link")],
        [InlineKeyboardButton(text="📥 Скачать базу", callback_data="export_db")],
        [InlineKeyboardButton(text="◀ В главное меню", callback_data="main_menu")]
    ])


@router.callback_query(F.data == "admin_panel")
async def open_admin_panel(callback: types.CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("🔒 Доступ запрещен", show_alert=True)
        return
    await callback.message.edit_text("⚙️ <b>Админ-панель</b>\nВыберите действие:",
                                     reply_markup=get_admin_panel_keyboard(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "stats_today")
async def stats_today(callback: types.CallbackQuery):
    if not is_admin(callback.from_user.id): return
    today_str = datetime.now().strftime("%Y-%m-%d")
    bookings = get_bookings_by_date(today_str)
    all_bookings = get_all_bookings()

    text = f"📊 <b>Статистика за сегодня ({today_str})</b>\n\n🆕 Новых заявок: <b>{len(bookings)}</b>\n👥 Всего в базе: <b>{len(all_bookings)}</b>"
    await callback.message.edit_text(text=text, reply_markup=get_admin_panel_keyboard(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "stats_month")
async def stats_month(callback: types.CallbackQuery):
    if not is_admin(callback.from_user.id): return
    now = datetime.now()
    month_str = now.strftime("%Y-%m")
    bookings = get_bookings_by_month(month_str)

    days_count = {}
    for b in bookings:
        day = b.get("day_of_week", "неизвестно")
        days_count[day] = days_count.get(day, 0) + 1
    days_text = "\n".join([f"• {k}: {v}" for k, v in sorted(days_count.items(), key=lambda x: x[1], reverse=True)])

    text = f"📅 <b>Статистика за {now.strftime('%B %Y')}</b>\n\n🆕 Заявок: <b>{len(bookings)}</b>\n\n<b>Популярные дни:</b>\n{days_text if days_text else 'Нет данных'}"
    await callback.message.edit_text(text=text, reply_markup=get_admin_panel_keyboard(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "create_link")
async def create_link_step1(callback: types.CallbackQuery):
    if not is_admin(callback.from_user.id): return
    text = "🔗 <b>Генератор ссылок</b>\n\nИспользуйте формат:\n<code>t.me/bot?start=source</code>"
    await callback.message.edit_text(text=text, reply_markup=get_admin_panel_keyboard(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "export_db")
async def export_db(callback: types.CallbackQuery):
    if not is_admin(callback.from_user.id): return
    try:
        await callback.message.answer_document(document=FSInputFile(DATABASE_FILE), caption="📥 База данных (bot.db)")
    except Exception as e:
        await callback.answer(f"Ошибка: {e}", show_alert=True)
    await callback.answer()


# Шедулер остается таким же, но использует новые функции БД
async def start_scheduler(bot):
    logger.info("⏰ Шедулер запущен")
    while True:
        now = datetime.now()
        if now.hour == 10 and now.minute == 0:
            await send_daily_report(bot)
        if now.weekday() == 0 and now.hour == 10 and now.minute == 0:
            await send_weekly_report(bot)
        if now.day == 1 and now.hour == 10 and now.minute == 0:
            await send_monthly_report(bot)
        await asyncio.sleep(60)


async def send_daily_report(bot):
    today_str = datetime.now().strftime("%Y-%m-%d")
    count = len(get_bookings_by_date(today_str))
    text = f"📊 <b>Ежедневный отчет ({today_str})</b>\n🆕 Заявок: {count}"
    try:
        await bot.send_message(chat_id=ADMIN_GROUP_ID, text=text, parse_mode="HTML")
    except:
        pass


async def send_weekly_report(bot):
    # Упрощенная логика для примера
    text = "📈 <b>Еженедельный отчет</b>\nФункция в разработке"
    try:
        await bot.send_message(chat_id=ADMIN_GROUP_ID, text=text, parse_mode="HTML")
    except:
        pass


async def send_monthly_report(bot):
    month_str = datetime.now().strftime("%Y-%m")
    count = len(get_bookings_by_month(month_str))
    text = f"🏆 <b>Ежемесячный отчет</b>\n📅 {datetime.now().strftime('%B %Y')}:\n🆕 Всего заявок: {count}"
    try:
        await bot.send_message(chat_id=ADMIN_GROUP_ID, text=text, parse_mode="HTML")
    except:
        pass