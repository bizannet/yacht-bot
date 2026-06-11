# menu/prices.py
from aiogram import Router, types, F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

router = Router()

# === ТЕКСТ С ЦЕНАМИ (красивое оформление) ===
PRICES_TEXT = (
    "🥂 <b>Ваше путешествие начинается здесь</b>\n\n"
    "🛥 <i>Приватная аренда яхты</i> (до 6 гостей)\n"
    "• Будни, от 3 ч: 13 000 ₽\n"
    "• Выходные, от 3 ч: 15 000 ₽\n\n"
    "🎫 <i>Присоединиться к компании</i> (билет на 1 чел)\n"
    "• Будни, от 3 ч: 3 000 ₽\n"
    "• Выходные, от 3 ч: 4 000 ₽\n\n"
    "🌞 <i>Полный день на воде</i> — по договорённости\n"
    "📩 Напишите нам — подберём идеальный вариант!"
)


# === КЛАВИАТУРА ДЛЯ РАЗДЕЛА "ЦЕНЫ" ===
def get_prices_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📅 Записаться", callback_data="booking_start")],
        [InlineKeyboardButton(text="◀ Назад", callback_data="main_menu")]
    ])


# === ОБРАБОТЧИК: КНОПКА "ЦЕНЫ" ===
@router.callback_query(F.data == "prices")
async def show_prices(callback: types.CallbackQuery):
    await callback.message.edit_text(
        text=PRICES_TEXT,
        reply_markup=get_prices_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()