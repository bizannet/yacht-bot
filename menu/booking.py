# menu/booking.py
from datetime import datetime
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import ADMIN_GROUP_ID, logger
from utils.database import add_booking, get_all_bookings

router = Router()


class BookingForm(StatesGroup):
    waiting_for_date = State()
    waiting_for_name = State()
    waiting_for_phone = State()


def get_back_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀ Назад", callback_data="main_menu")]
    ])


@router.callback_query(F.data == "booking_start")
async def booking_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "📅 На какую дату планируете прогулку?\n(формат: ДД.ММ или «завтра», «в субботу»)",
        reply_markup=get_back_keyboard()
    )
    await state.set_state(BookingForm.waiting_for_date)
    await callback.answer()


@router.message(BookingForm.waiting_for_date)
async def process_date(message: types.Message, state: FSMContext):
    user_input = message.text.strip()
    if len(user_input) < 3:
        await message.answer("❌ Введите дату в формате ДД.ММ или словами", reply_markup=get_back_keyboard())
        return
    day_of_week = get_day_of_week(user_input)
    await state.update_data(date=user_input, day_of_week=day_of_week)
    await message.answer(f"✅ Дата: {user_input} ({day_of_week})\n\n👤 Напишите ваше имя:",
                         reply_markup=get_back_keyboard())
    await state.set_state(BookingForm.waiting_for_name)


@router.message(BookingForm.waiting_for_name)
async def process_name(message: types.Message, state: FSMContext):
    name = message.text.strip()
    if len(name) < 2:
        await message.answer("❌ Введите корректное имя", reply_markup=get_back_keyboard())
        return
    await state.update_data(name=name)
    await message.answer(f"✅ Имя: {name}\n\n📱 Ваш номер для связи:\n🔒 Только для подтверждения заявки",
                         reply_markup=get_back_keyboard())
    await state.set_state(BookingForm.waiting_for_phone)


@router.message(BookingForm.waiting_for_phone)
async def process_phone(message: types.Message, state: FSMContext, bot: types.Bot):
    phone = message.text.strip()
    if not phone.startswith("+"):
        await message.answer("❌ Телефон должен начинаться с +7...", reply_markup=get_back_keyboard())
        return

    data = await state.get_data()

    # Формируем данные для БД
    booking_data = {
        "user_id": message.from_user.id,
        "username": message.from_user.username or "NoUsername",
        "full_name": f"{message.from_user.first_name} {message.from_user.last_name or ''}".strip(),
        "date": data["date"],
        "day_of_week": data["day_of_week"],
        "name": data["name"],
        "phone": phone,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "new"
    }

    # Сохраняем в SQLite
    new_id = add_booking(booking_data)
    booking_data['id'] = new_id  # Добавляем ID для уведомления

    await notify_admins(bot, booking_data)

    await message.answer(
        f"✅ Заявка принята!\n\n"
        f"📋 Ваши данные:\n"
        f"Имя: {booking_data['name']}\n"
        f"Телефон: {booking_data['phone']}\n"
        f"Дата: {booking_data['date']} ({booking_data['day_of_week']})\n\n"
        f"👨‍✈️ Капитан скоро свяжется с вами.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🏠 В главное меню", callback_data="main_menu")]
        ])
    )
    await state.clear()
    logger.info(f"📩 Заявка #{new_id} от @{booking_data['username']}")


def get_day_of_week(date_str: str) -> str:
    days_ru = {0: "понедельник", 1: "вторник", 2: "среда", 3: "четверг", 4: "пятница", 5: "суббота", 6: "воскресенье"}
    try:
        if "." in date_str:
            d, m = map(int, date_str.split("."))
            year = datetime.now().year
            if m < datetime.now().month or (m == datetime.now().month and d < datetime.now().day): year += 1
            return days_ru[datetime(year, m, d).weekday()]
        return "не определено"
    except:
        return "не определено"


async def notify_admins(bot: types.Bot, booking: dict):
    user_link = f"tg://user?id={booking['user_id']}"
    text = (
        f"🚨 <b>НОВАЯ ЗАЯВКА #{booking['id']}</b>\n\n"
        f"👤 <b>Клиент:</b> <a href='{user_link}'>{booking['username']}</a>\n"
        f"🆔 <b>ID:</b> <code>{booking['user_id']}</code>\n"
        f"📛 <b>Имя:</b> {booking['name']}\n\n"
        f"📅 <b>Дата:</b> {booking['date']} ({booking['day_of_week']})\n"
        f"📱 <b>Телефон:</b> {booking['phone']}\n\n"
        f"⏰ <b>Получено:</b> {booking['created_at']}"
    )
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📞 Написать клиенту", url=user_link)]
    ])
    await bot.send_message(chat_id=ADMIN_GROUP_ID, text=text, reply_markup=keyboard, parse_mode="HTML")