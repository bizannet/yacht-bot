# menu/start.py
from aiogram import Router, types, F
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import ADMIN_USER_IDS, CHANNEL_USERNAME, SUPPORT_CONTACT

router = Router()

# === ТЕКСТ ГЛАВНОГО МЕНЮ ===

MAIN_MENU_TEXT = (
    "🛥️ Прогулки на яхте по Москве-реке\n\n"
    "⛵️ Парусно-моторная яхта | До 6 гостей | От 3 часов\n"
    "📍 Маршрут: Крылатское • Серебряный бор • Строгино\n"
    "🚤 Посадка: Крылатское, Серебряный бор-3 или наб. Новикова-Прибоя\n"
    "🍷 Свой алкоголь можно | 📸 Идеально для фото\n\n"
    "💰 От 3 000₽ с человека\n\n"
    "📢 Наш канал: https://t.me/progulkinayahte\n\n"
    "👇 Выберите раздел:"
)

# === КЛАВИАТУРА ГЛАВНОГО МЕНЮ ===
def get_main_menu_keyboard(user_id: int) -> InlineKeyboardMarkup:
    support_handle = SUPPORT_CONTACT.lstrip("@")
    channel_handle = CHANNEL_USERNAME.lstrip("@")

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📅 Записаться на прогулку", callback_data="booking_start")],
        [
            InlineKeyboardButton(text="💰 Цены", callback_data="prices"),
            InlineKeyboardButton(text="🗺️ Маршрут", callback_data="route")
        ],
        [InlineKeyboardButton(text="⭐ Отзывы", callback_data="reviews")],
        [InlineKeyboardButton(text="❓ Поддержка", url=f"https://t.me/{support_handle}")],
    ])

    if user_id in ADMIN_USER_IDS:
        kb.inline_keyboard.append(
            [InlineKeyboardButton(text="⚙️ Админ-панель", callback_data="admin_panel")]
        )

    kb.inline_keyboard.append(
        [InlineKeyboardButton(text=f"📢 Наш канал @{channel_handle}", url=f"https://t.me/{channel_handle}")]
    )
    return kb

# === ПОКАЗАТЬ ГЛАВНОЕ МЕНЮ (функция для импорта) ===
async def show_main_menu(message: types.Message | types.CallbackQuery, user_id: int):
    """Универсальная функция показа главного меню"""
    if isinstance(message, types.CallbackQuery):
        await message.message.edit_text(text=MAIN_MENU_TEXT, reply_markup=get_main_menu_keyboard(user_id))
        await message.answer()
    else:
        await message.answer(text=MAIN_MENU_TEXT, reply_markup=get_main_menu_keyboard(user_id))

# === ОБРАБОТЧИК: /start ===
@router.message(CommandStart())
async def cmd_start(message: types.Message):
    await show_main_menu(message, message.from_user.id)

# === ОБРАБОТЧИК: КНОПКА "НАЗАД" → ГЛАВНОЕ МЕНЮ (центральный хаб) ===
@router.callback_query(F.data == "main_menu")
async def handle_main_menu(callback: types.CallbackQuery):
    await show_main_menu(callback, callback.from_user.id)