import asyncio
import logging
import os
from aiohttp import web
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

BOT_TOKEN = "8618861886:AAG3-h8XeyCOPAUOOLQA0GKKLpi2tx3qybs"
ADMIN_GROUP_ID = -5373375003

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

class Form(StatesGroup):
    direction = State()
    message = State()

# Клавиатура с выбором направления
direction_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="🎨 Художник", callback_data="dir_художник"),
         InlineKeyboardButton(text="✍️ Писатель", callback_data="dir_писатель")],
        [InlineKeyboardButton(text="💻 Кодер", callback_data="dir_кодер"),
         InlineKeyboardButton(text="🎵 Музыкант", callback_data="dir_музыкант")],
        [InlineKeyboardButton(text="📋 Менеджер", callback_data="dir_менеджер"),
         InlineKeyboardButton(text="🎙 Диктор", callback_data="dir_диктор")],
        [InlineKeyboardButton(text="📹 Арт-блогер", callback_data="dir_арт-блогер"),
         InlineKeyboardButton(text="✨ Другое", callback_data="dir_другое")],
    ]
)

start_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="📝 Оставить заявку", callback_data="start_form")]
    ]
)

@dp.message(Command("start"))
async def start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Привет! Это бот сообщества СПЛЕТЕНИЕ.\n"
        "Здесь можно оставить заявку: рассказать, чем ты можешь помочь, "
        "или написать, если тебе нужна помощь.\n\n"
        "Нажми кнопку ниже, чтобы начать:",
        reply_markup=start_keyboard
    )

@dp.callback_query(F.data == "start_form")
async def start_form(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "Какое у тебя направление? Выбери одно или несколько:",
        reply_markup=direction_keyboard
    )
    await state.set_state(Form.direction)
    await callback.answer()

@dp.callback_query(Form.direction, F.data.startswith("dir_"))
async def choose_direction(callback: CallbackQuery, state: FSMContext):
    direction = callback.data.replace("dir_", "")
    await state.update_data(direction=direction)
    await callback.message.answer(
        f"Направление: {direction}\n\n"
        "Теперь напиши сообщение: чем ты можешь помочь сообществу, какую роль хочешь взять, "
        "или какая помощь нужна тебе."
    )
    await state.set_state(Form.message)
    await callback.answer()

@dp.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Заявка отменена. Если захочешь начать заново — напиши /start.")

@dp.message(Form.message)
async def get_message(message: Message, state: FSMContext):
    data = await state.get_data()
    username = f"@{message.from_user.username}" if message.from_user.username else f"ID: {message.from_user.id}"
    text = (
        "📩 Новая заявка в СПЛЕТЕНИЕ\n\n"
        f"Ник: {username}\n"
        f"Направление: {data['direction']}\n"
        f"Сообщение: {message.text}"
    )
    try:
        await bot.send_message(ADMIN_GROUP_ID, text)
        await message.answer("Спасибо! Заявка отправлена. Мы свяжемся с тобой.")
    except Exception as e:
        logging.error(f"Ошибка отправки в группу: {e}")
        await message.answer("Не удалось отправить заявку. Попробуй позже или напиши напрямую @aver_ba.")
    await state.clear()

async def handle(request):
    return web.Response(text="Bot is running")

async def main():
    app = web.Application()
    app.router.add_get("/", handle)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", int(os.environ.get("PORT", 8080)))
    await site.start()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
