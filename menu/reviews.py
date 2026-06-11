# menu/reviews.py
from aiogram import Router, types, F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

router = Router()

# === ТЕКСТ ОТЗЫВОВ И СОЦСЕТЕЙ ===
REVIEWS_TEXT = (
    "⭐️ <b>Отзывы наших гостей</b>\n\n"
    "Мы ценим ваше мнение! Вы можете найти честные отзывы и оставить свои впечатления в нашей группе:\n\n"
    "👉 https://t.me/progulkanayahte\n\n"
    "📱 <b>А также следите за нами в соцсетях:</b>\n\n"
    "📸 <b>Instagram:</b>\n"
    "👉 https://www.instagram.com/yacht_msc\n\n"
    "🧵 <b>Threads:</b>\n"
    "👉 https://www.threads.com/@yacht_msc\n\n"
    "✈️ <b>Telegram канал:</b>\n"
    "👉 https://t.me/progulkinayahte"
)

def get_reviews_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀ Назад", callback_data="main_menu")]
    ])

# === ОБРАБОТЧИК: КНОПКА "[⭐ Отзывы]" ===
@router.callback_query(F.data == "reviews")
async def show_reviews(callback: types.CallbackQuery):
    await callback.message.edit_text(
        text=REVIEWS_TEXT,
        reply_markup=get_reviews_keyboard(),
        parse_mode="HTML",
        disable_web_page_preview=False
    )
    await callback.answer()