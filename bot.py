import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.enums import ParseMode
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

API_TOKEN = "8081836992:AAFo_F3naS1SyrbM-HL0QKJU9AKlGaYYUfo"
ADMIN_ID = 7810887250

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# --- Состояния ---
class SuggestGame(StatesGroup):
    waiting_for_game = State()

class AnswerUser(StatesGroup):
    waiting_for_answer = State()

# --- База скриптов ---
scripts_db = {
    "blox_fruits": [
        'loadstring(game:HttpGet("https://raw.githubusercontent.com/WhiteX1208/Scripts/refs/heads/main/BF-Beta.lua"))()',
        'local Settings = {\n  JoinTeam = "Pirates"; -- Pirates/Marines\n  Translator = true; -- true/false\n}\nloadstring(game:HttpGet("https://raw.githubusercontent.com/newredzv3/Scripts/refs/heads/main/main.luau"))(Settings)',
        'loadstring(game:HttpGet("https://raw.githubusercontent.com/flazhy/QuantumOnyx/refs/heads/main/QuantumOnyx.lua"))()',
        'local Settings = {\n  JoinTeam = "Pirates"; -- Pirates/Marines\n  Translator = true; -- true/false\n}\nloadstring(game:HttpGet("https://raw.githubusercontent.com/PlockScripts/newredz/refs/heads/main/Remake-version.luau"))(Settings)',
        'loadstring(game:HttpGet("https://raw.githubusercontent.com/Huylovemy/Bearhudz/refs/heads/main/Bearhud.lua"))()',
        'loadstring(game:HttpGet("https://raw.githubusercontent.com/HieuDepTrai-Z/Dev_Orange/refs/heads/main/OrangeHub.lua"))()'
    ],
    "blade_ball": [
        'loadstring(game:HttpGet("https://raw.githubusercontent.com/2xrW/return/refs/heads/main/hub"))()'
    ],
    "steal_brainrot": [
        'loadstring(game:HttpGet("https://api.luarmor.net/files/v3/loaders/a305d4fe821c1e02b8fdb34aa06c7408.lua"))()',
        'loadstring(game:HttpGet("https://api.luarmor.net/files/v3/loaders/26a720688fde4907da845a1314a1ce5e.lua"))()',
        "loadstring(game:HttpGet('https://raw.githubusercontent.com/nootmaus/IceInvisible/refs/heads/main/ХУЙ'))()",
        "loadstring(game:HttpGet('https://raw.githubusercontent.com/nootmaus/zerohub/refs/heads/main/%3D'))()"
    ],
    "escape_tsunami": [
        'loadstring(game:HttpGet("https://raw.githubusercontent.com/gumanba/Scripts/main/EscapeTsunamiForBrainrots"))()',
        'loadstring(game:HttpGet("https://api.luarmor.net/files/v4/loaders/d8185b175524d935b4a6026c784375fc.lua"))()',
        'loadstring(game:HttpGet("https://api.luarmor.net/files/v4/loaders/8ad57247c984da7cc88517bca6a5a36d.lua"))()',
        'loadstring(game:HttpGet("https://api.luarmor.net/files/v4/loaders/b70fbb41faf57b2198946dba81a23428.lua"))()'
    ],
    "doors": [
        'loadstring(game:HttpGet("https://api.jnkie.com/api/v1/luascripts/public/ef9b5a30ec84e201b585c3ef1850d264b216441eab77257f0e9184de826cc47e/download"))()'
    ],
    "mm2": [
        'loadstring(game:HttpGet("https://raw.githubusercontent.com/beconscript/MM2FARM/refs/heads/main/.lua",true))()',
        'loadstring(game:HttpGet("https://raw.githubusercontent.com/nootmaus/IceHubMM2/refs/heads/main/.lua", true))()',
        'loadstring(game:HttpGet("https://raw.githubusercontent.com/nootmaus/IceHubMM2/refs/heads/main/FARM", true))()'
    ],
    "build_boat": [
        'loadstring(game:HttpGet("https://raw.githubusercontent.com/XRoLLu/Rolly_Hub/main/open-source-trash-loader.exe.yeah"))()',
        'loadstring(game:HttpGet("https://raw.githubusercontent.com/Theo985/AetherX-Hub/refs/heads/main/BABFT"))()',
        "loadstring(game:HttpGet('https://raw.githubusercontent.com/TheRealAsu/BABFT/refs/heads/main/Source.lua'))()"
    ]
}

game_names = {
    "blox_fruits": "Блокс фрукт",
    "blade_ball": "Блейд балл",
    "steal_brainrot": "Укради брейнрот",
    "escape_tsunami": "Убеги от тсунами",
    "doors": "Doors",
    "mm2": "MM2",
    "build_boat": "Build a boat"
}

# Хранилище состояний страниц и ожидания ответа админа
user_pages = {}
pending_answers = {}  # {user_id: admin_message_id}

# --- Клавиатуры ---
def main_menu():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="📝 Скрипты", callback_data="scripts"))
    builder.row(InlineKeyboardButton(text="👍 Посоветовать игру", callback_data="suggest_game"))
    builder.row(InlineKeyboardButton(text="🤖 Инфо о боте", callback_data="info"))
    return builder.as_markup()

def games_menu():
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="Блокс фрукт", callback_data="game_blox_fruits"),
        InlineKeyboardButton(text="Блейд балл", callback_data="game_blade_ball")
    )
    builder.row(
        InlineKeyboardButton(text="Укради брейнрот", callback_data="game_steal_brainrot"),
        InlineKeyboardButton(text="Убеги от тсунами", callback_data="game_escape_tsunami")
    )
    builder.row(
        InlineKeyboardButton(text="Doors", callback_data="game_doors"),
        InlineKeyboardButton(text="MM2", callback_data="game_mm2")
    )
    builder.row(InlineKeyboardButton(text="Build a boat", callback_data="game_build_boat"))
    builder.row(InlineKeyboardButton(text="Назад", callback_data="back_to_main"))
    return builder.as_markup()

def script_nav_keyboard(game_key: str, page: int, total: int):
    builder = InlineKeyboardBuilder()
    row = []
    if page > 0:
        row.append(InlineKeyboardButton(text="<", callback_data=f"page_{game_key}_{page-1}"))
    else:
        row.append(InlineKeyboardButton(text="<", callback_data="noop"))
    if page < total - 1:
        row.append(InlineKeyboardButton(text=">", callback_data=f"page_{game_key}_{page+1}"))
    else:
        row.append(InlineKeyboardButton(text=">", callback_data="noop"))
    builder.row(*row)
    builder.row(InlineKeyboardButton(text="Назад", callback_data="scripts"))
    return builder.as_markup()

def back_to_main_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="Назад", callback_data="back_to_main"))
    return builder.as_markup()

# --- /start ---
@dp.message(Command("start"))
async def start_command(message: Message):
    await message.answer(
        f"{message.from_user.first_name}, Добро пожаловать в нашего бота\n"
        "• нажимай старт выбирай игру\n"
        "• выбирай скрипт\n"
        "• играй с кайфом\n"
        "• тролль нубасов\n"
        "• прокачивай акк с читами",
        reply_markup=main_menu()
    )

# --- Инфо ---
@dp.callback_query(F.data == "info")
async def info_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        "Этот бот создан для того чтобы можно было быстро и эффективно брать скрипты и играть в роблокс ✅",
        reply_markup=back_to_main_keyboard()
    )
    await callback.answer()

# --- Посоветовать игру ---
@dp.callback_query(F.data == "suggest_game")
async def suggest_game_callback(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "Напиши какую игру добавить в бота\nМы подумаем и добавим",
        reply_markup=back_to_main_keyboard()
    )
    await state.set_state(SuggestGame.waiting_for_game)
    await callback.answer()

@dp.message(SuggestGame.waiting_for_game)
async def receive_suggestion(message: Message, state: FSMContext):
    user = message.from_user
    suggestion = message.text

    # Сообщение админу
    admin_kb = InlineKeyboardBuilder()
    admin_kb.row(
        InlineKeyboardButton(text="Одобрить", callback_data=f"approve_{user.id}_{message.message_id}"),
        InlineKeyboardButton(text="Отказать", callback_data=f"reject_{user.id}_{message.message_id}")
    )
    admin_kb.row(InlineKeyboardButton(text="Ответить", callback_data=f"answer_{user.id}"))

    await bot.send_message(
        ADMIN_ID,
        f"Новый совет\n{suggestion}",
        reply_markup=admin_kb.as_markup()
    )

    await message.answer("Ваша идея обдумывается", reply_markup=back_to_main_keyboard())
    await state.clear()

# --- Админ: Одобрить ---
@dp.callback_query(F.data.startswith("approve_"))
async def approve_callback(callback: CallbackQuery):
    parts = callback.data.split("_")
    user_id = int(parts[1])
    await callback.message.edit_text("Вы одобрили")
    try:
        await bot.send_message(user_id, "Админ одобрил игру и добавит ее в скором времени")
    except:
        pass
    await callback.answer()

# --- Админ: Отказать ---
@dp.callback_query(F.data.startswith("reject_"))
async def reject_callback(callback: CallbackQuery):
    parts = callback.data.split("_")
    user_id = int(parts[1])
    await callback.message.edit_text("Вы отказали")
    try:
        await bot.send_message(user_id, "Админ отказал попробуй еще раз или другую игру")
    except:
        pass
    await callback.answer()

# --- Админ: Ответить ---
@dp.callback_query(F.data.startswith("answer_"))
async def answer_callback(callback: CallbackQuery, state: FSMContext):
    user_id = int(callback.data.split("_")[1])
    await callback.message.edit_text("Напиши сообщение пользователю")
    await state.set_state(AnswerUser.waiting_for_answer)
    await state.update_data(answer_user_id=user_id)
    pending_answers[user_id] = callback.message.message_id
    await callback.answer()

@dp.message(AnswerUser.waiting_for_answer)
async def send_answer_to_user(message: Message, state: FSMContext):
    data = await state.get_data()
    user_id = data["answer_user_id"]
    admin_text = message.text

    # Отправляем игроку
    user_kb = InlineKeyboardBuilder()
    user_kb.row(InlineKeyboardButton(text="Открыть", callback_data=f"open_msg_{message.message_id}"))
    user_kb.row(InlineKeyboardButton(text="Назад", callback_data="back_to_main"))

    try:
        await bot.send_message(
            user_id,
            "Админ не принял и не одобрил ну написал письмо",
            reply_markup=user_kb.as_markup()
        )
    except:
        pass

    await message.answer("Сообщение отправлено")
    await state.clear()

# --- Игрок: Открыть сообщение админа ---
@dp.callback_query(F.data.startswith("open_msg_"))
async def open_msg_callback(callback: CallbackQuery):
    msg_id = int(callback.data.split("_")[2])
    # Получаем текст админа (ограничение: бот должен иметь доступ к сообщению админа)
    # Поскольку сообщение админа в другом чате, сохраним текст в памяти
    # Упрощаем: просто редактируем текущее сообщение
    await callback.answer("Функция в разработке", show_alert=True)

# --- Скрипты (меню игр) ---
@dp.callback_query(F.data == "scripts")
async def scripts_callback(callback: CallbackQuery):
    await callback.message.edit_text("Выбери игру", reply_markup=games_menu())
    await callback.answer()

# --- Обработка выбора игры ---
@dp.callback_query(F.data.startswith("game_"))
async def game_selected(callback: CallbackQuery):
    game_key = callback.data.replace("game_", "")
    user_id = callback.from_user.id
    user_pages[user_id] = {game_key: 0}
    await show_script_page(callback.message, game_key, 0)
    await callback.answer()

# --- Показ страницы скрипта ---
async def show_script_page(message: Message, game_key: str, page: int):
    scripts = scripts_db.get(game_key, [])
    game_name = game_names.get(game_key, game_key)
    total = len(scripts)

    if total == 0:
        await message.edit_text(
            f"{game_name} — пока скриптов нет",
            reply_markup=back_to_main_keyboard()
        )
        return

    script = scripts[page]
    text = f"{game_name} — #{page+1} скрипт"

    await message.edit_text(
        text,
        reply_markup=script_nav_keyboard(game_key, page, total)
    )
    # Отправляем скрипт цитируемым сообщением
    try:
        await message.answer(f"`{script}`", parse_mode=ParseMode.MARKDOWN)
    except:
        await message.answer(script)

# --- Перелистывание ---
@dp.callback_query(F.data.startswith("page_"))
async def page_callback(callback: CallbackQuery):
    parts = callback.data.split("_")
    game_key = parts[1]
    page = int(parts[2])
    user_id = callback.from_user.id

    if user_id not in user_pages:
        user_pages[user_id] = {}
    user_pages[user_id][game_key] = page

    await show_script_page(callback.message, game_key, page)
    await callback.answer()

# --- Назад в главное меню ---
@dp.callback_query(F.data == "back_to_main")
async def back_to_main_callback(callback: CallbackQuery):
    await callback.message.edit_text(
        f"{callback.from_user.first_name}, Добро пожаловать в нашего бота\n"
        "• нажимай старт выбирай игру\n"
        "• выбирай скрипт\n"
        "• играй с кайфом\n"
        "• тролль нубасов\n"
        "• прокачивай акк с читами",
        reply_markup=main_menu()
    )
    await callback.answer()

# --- Заглушка для неактивных кнопок ---
@dp.callback_query(F.data == "noop")
async def noop_callback(callback: CallbackQuery):
    await callback.answer()

# --- Запуск ---
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())