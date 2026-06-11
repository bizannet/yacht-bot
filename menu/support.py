# menu/support.py
from aiogram import Router, types, F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

router = Router()

SUPPORT_TEXT = (
    "❓ <b>Есть вопросы?</b>\n\n"
    "Наш менеджер с удовольствием ответит на них и поможет с бронированием.\n\n"
    "👇 Нажмите на кнопку ниже, чтобы написать нам:"
)

def get_support_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💬 Написать менеджеру", url="https://t.me/vidi42")],
        [InlineKeyboardButton(text="◀ Назад", callback_data="main_menu")]
    ])

@router.callback_query(F.data == "support")
async def show_support(callback: types.CallbackQuery):
    await callback.message.edit_text(
        text=SUPPORT_TEXT,
        reply_markup=get_support_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()