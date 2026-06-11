# menu/route.py
import os
from aiogram import Router, types, F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile
from config import logger

router = Router()

# === ПУТИ К МЕДИАФАЙЛАМ ===
# Убедитесь, что папка media лежит в корне проекта рядом с bot.py
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA_DIR = os.path.join(BASE_DIR, "media")

ROUTE_MAP_FILE = os.path.join(MEDIA_DIR, "route_map.jpg")  # Сюда положите карту маршрута
KRYL_VIDEO_FILE = os.path.join(MEDIA_DIR, "krylatskoe.mov")  # Ваше видео
SB3_PHOTO_FILE = os.path.join(MEDIA_DIR, "sb3.jpg")  # Фото СБ-3
NOVIKOVA_PHOTO_FILE = os.path.join(MEDIA_DIR, "novikova.jpg")  # Фото Новикова-Прибоя

# === ССЫЛКИ НА ЯНДЕКС.НАВИГАТОР ===
LINK_SB3 = "https://yandex.ru/navi/org/prichal_serebryany_bor_3/85832119068?si=fkeqyw77vdqehj9r8zyd64crg0"
LINK_NOVIKOVA = "https://yandex.ru/navi?whatshere%5Bzoom%5D=17&whatshere%5Bpoint%5D=37.447992,55.786207&si=fkeqyw77vdqehj9r8zyd64crg0"

# === ТЕКСТ МАРШРУТА ===
ROUTE_TEXT = (
    "<b>Маршрут нашего путешествия ⛵️</b>\n\n"
    "1️⃣ Выходим с якорной стоянки (против часовой стрелки Серебряного бора)\n"
    "2️⃣ Проходим под живописным мостом 🌉\n"
    "3️⃣ Идём в Речник к 9 шлюзу\n"
    "4️⃣ Затем 8 шлюз к «Алым парусам» ⛵\n"
    "5️⃣ Возвращаемся по тыльной стороне СБ в Большой Строгинский затон\n"
    "6️⃣ Открываем паруса и наслаждаемся сэйлингом 🌊\n"
    "7️⃣ Возвращаемся на якорную стоянку"
)


# === КЛАВИАТУРА ДЛЯ МАРШРУТА ===
def get_route_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🚗 Как добраться (видео/адреса)", callback_data="how_to_find")],
        # [InlineKeyboardButton(text="🗺 Открыть Яндекс.Карту", url="ВАША_ССЫЛКА_ЕСЛИ_БУДЕТ")], # Пока убрали, как просили
        [InlineKeyboardButton(text="◀ Назад", callback_data="main_menu")]
    ])


# === КЛАВИАТУРА ДЛЯ "КАК ДОБРАТЬСЯ" ===
def get_how_to_find_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🗺 Вернуться к маршруту", callback_data="route_info")],
        [InlineKeyboardButton(text="◀ Назад", callback_data="main_menu")]
    ])


# === ОБРАБОТЧИК: КНОПКА "[🗺️ Маршрут]" ===
@router.callback_query(F.data == "route")
async def show_route(callback: types.CallbackQuery):
    try:
        # Отправляем фото карты
        if os.path.exists(ROUTE_MAP_FILE):
            photo = FSInputFile(ROUTE_MAP_FILE)
            await callback.message.answer_photo(
                photo=photo,
                caption=ROUTE_TEXT,
                parse_mode="HTML",
                reply_markup=get_route_keyboard()
            )
        else:
            # Если фото нет, отправляем только текст
            await callback.message.answer(
                text=ROUTE_TEXT,
                parse_mode="HTML",
                reply_markup=get_route_keyboard()
            )
    except Exception as e:
        logger.error(f"Ошибка отправки маршрута: {e}")
        await callback.message.answer("❌ Не удалось загрузить карту. Попробуйте позже.")

    await callback.answer()


# === ОБРАБОТЧИК: КНОПКА "[🚗 Как добраться]" ===
@router.callback_query(F.data == "how_to_find")
async def show_how_to_find(callback: types.CallbackQuery):
    await callback.answer()

    # --- Сообщение 1: Крылатское (Видео + Текст) ---
    text_kryl = (
        "<b>📍 1. м. Крылатское (Основная точка)</b>\n\n"
        "🏠 Ориентир: ул. Крылатская, 33\n"
        "🎥 На видео выше показано, как дойти от этого адреса до яхты."
    )

    try:
        if os.path.exists(KRYL_VIDEO_FILE):
            video = FSInputFile(KRYL_VIDEO_FILE)
            await callback.message.answer_video(
                video=video,
                caption=text_kryl,
                parse_mode="HTML"
            )
        else:
            await callback.message.answer(text=text_kryl, parse_mode="HTML")
    except Exception as e:
        logger.error(f"Ошибка видео Крылатское: {e}")
        await callback.message.answer(text=text_kryl, parse_mode="HTML")

    # --- Сообщение 2: Серебряный Бор-3 (Ссылка + Фото) ---
    text_sb3 = (
        "<b>📍 2. Причал Серебряный Бор-3</b>\n\n"
        "Москва, остров Серебряный Бор\n"
        "👇 Нажмите на ссылку, чтобы открыть точку в навигаторе:"
    )

    kb_sb3 = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🗺 Открыть в Навигаторе", url=LINK_SB3)]
    ])

    try:
        if os.path.exists(SB3_PHOTO_FILE):
            photo = FSInputFile(SB3_PHOTO_FILE)
            await callback.message.answer_photo(
                photo=photo,
                caption=text_sb3,
                parse_mode="HTML",
                reply_markup=kb_sb3
            )
        else:
            await callback.message.answer(text=text_sb3, parse_mode="HTML", reply_markup=kb_sb3)
    except Exception as e:
        logger.error(f"Ошибка фото СБ3: {e}")
        await callback.message.answer(text=text_sb3, parse_mode="HTML", reply_markup=kb_sb3)

    # --- Сообщение 3: Новикова-Прибоя (Ссылка + Фото) ---
    text_nov = (
        "<b>📍 3. Наб. Новикова-Прибоя</b>\n\n"
        "🏠 Ориентир: дом Novikova-Priboya 7k2\n"
        "👇 Точка на карте для навигатора:"
    )

    kb_nov = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🗺 Открыть в Навигаторе", url=LINK_NOVIKOVA)]
    ])

    try:
        if os.path.exists(NOVIKOVA_PHOTO_FILE):
            photo = FSInputFile(NOVIKOVA_PHOTO_FILE)
            await callback.message.answer_photo(
                photo=photo,
                caption=text_nov,
                parse_mode="HTML",
                reply_markup=kb_nov
            )
        else:
            await callback.message.answer(text=text_nov, parse_mode="HTML", reply_markup=kb_nov)
    except Exception as e:
        logger.error(f"Ошибка фото Новикова: {e}")
        await callback.message.answer(text=text_nov, parse_mode="HTML", reply_markup=kb_nov)

    # --- Финальная кнопка возврата ---
    await callback.message.answer(
        text="Выберите действие:",
        reply_markup=get_how_to_find_keyboard()
    )


# === ОБРАБОТЧИК: КНОПКА "[🗺 Вернуться к маршруту]" ===
@router.callback_query(F.data == "route_info")
async def back_to_route_text(callback: types.CallbackQuery):
    await callback.message.answer(
        text=ROUTE_TEXT,
        parse_mode="HTML",
        reply_markup=get_route_keyboard()
    )
    await callback.answer()