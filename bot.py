import json
import os
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, BotCommand
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
import asyncio


TOKEN = "7500212968:AAH-EwzGaBfqdMOGZjphkbSa3aYGzUqr-ZQ"


CIGARETTES = {
    "Parliament Agua Blue": 153.40,
    "Parlament Silver Blue": 153.40,
    "Parlament Soho Compact Blue": 134.60,
    "Parliament Soho Compact Silver": 134.60,
    "Parliament Soho Compact Mix": 134.60,
    "Parlament Super Slims": 142.60,
    "Parliament Super Slims Winter Fuse": 142.60,
    "Parliament Super Sims Fuse": 148.40,
    "Marlboro Red": 139.50,
    "Marlboro Touch": 139.50,
    "Marlboro Fine Touch": 139.50,
    "Marlboro Vista Garden Breeze": 124.70,
    "L&M Loft Blue": 127.40,
    "L&M Loft Mix": 127.40,
    "L&M Lounge Blue": 124.70,
    "L&M Loft Sea Blue": 127.40,
    "L&M Lounge Mix": 131.00,
    "Bond Street Red": 131.00,
    "Bond Street Blue": 131.00,
    "Bond Street Compact Blue": 131.00,
    "Bond Street Compact Silver": 131.00,
    "Bond Street Premium Mix": 134.00
}


bot = Bot(token=TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)


class AddRecord(StatesGroup):
    waiting_for_cigarette = State()
    waiting_for_packs = State()


def load_history():
    if os.path.exists('sales_history.json'):
        try:
            with open('sales_history.json', 'r') as file:
                return json.load(file)
        except:
            return []
    return []

def save_history(history):
    with open('sales_history.json', 'w') as file:
        json.dump(history, file)


def create_cigarette_keyboard():
    buttons = [
        InlineKeyboardButton(text=cigarette, callback_data=f"cig_{cigarette}")
        for cigarette in CIGARETTES.keys()
    ]

    inline_keyboard = [buttons[i:i+2] for i in range(0, len(buttons), 2)]
    return InlineKeyboardMarkup(inline_keyboard=inline_keyboard)


async def set_bot_commands():
    commands = [
        BotCommand(command="/start", description="Запустить бота"),
        BotCommand(command="/add", description="Добавить запись"),
        BotCommand(command="/history", description="Посмотреть историю"),
        BotCommand(command="/clear", description="Очистить историю")
    ]
    await bot.set_my_commands(commands)


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "👋 Добро пожаловать в *Cigarette Sales Bot*! 🚬\n\n"
        "Я помогу учитывать продажи сигарет. Используйте меню команд:\n"
        "- `/add` — добавить новую запись\n"
        "- `/history` — посмотреть историю и сумму\n"
        "- `/clear` — очистить историю\n",
        parse_mode="Markdown"
    )


@dp.message(Command("add"))
async def cmd_add(message: types.Message, state: FSMContext):
    await message.answer(
        "Выберите сигарету:",
        reply_markup=create_cigarette_keyboard()
    )
    await state.set_state(AddRecord.waiting_for_cigarette)


@dp.callback_query(lambda c: c.data.startswith("cig_"))
async def process_cigarette(callback: types.CallbackQuery, state: FSMContext):
    cigarette = callback.data.replace("cig_", "")
    if cigarette not in CIGARETTES:
        await callback.message.answer("Ошибка: сигарета не найдена.")
        await state.clear()
        return

    await state.update_data(cigarette=cigarette)
    await callback.message.answer(f"Вы выбрали *{cigarette}*. Введите количество пачек:", parse_mode="Markdown")
    await state.set_state(AddRecord.waiting_for_packs)
    await callback.answer()


@dp.message(AddRecord.waiting_for_packs)
async def process_packs(message: types.Message, state: FSMContext):
    try:
        packs = int(message.text.strip())
        if packs <= 0:
            await message.answer("Количество пачек должно быть больше 0.")
            return
    except ValueError:
        await message.answer("Пожалуйста, введите целое число.")
        return

    data = await state.get_data()
    cigarette = data["cigarette"]
    amount = CIGARETTES[cigarette] * packs

    history = load_history()
    record = {"cigarette": cigarette, "packs": packs, "amount": amount}
    history.append(record)
    save_history(history)

    await message.answer(
        f"Запись добавлена:\n*{cigarette}* - {packs} пачек - *{amount:.2f} руб.*\n"
        f"Общая сумма: *{sum(r['amount'] for r in history):.2f} руб.*",
        parse_mode="Markdown"
    )
    await state.clear()


@dp.message(Command("history"))
async def cmd_history(message: types.Message):
    history = load_history()
    if not history:
        await message.answer("История пуста.")
        return

    total = sum(record["amount"] for record in history)
    response = "*История продаж:*\n\n"
    for record in history:
        response += f"- {record['cigarette']} - {record['packs']} пачек - {record['amount']:.2f} руб.\n"
    response += f"\n*Общая сумма:* {total:.2f} руб."
    await message.answer(response, parse_mode="Markdown")


@dp.message(Command("clear"))
async def cmd_clear(message: types.Message):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Да", callback_data="clear_yes")],
        [InlineKeyboardButton(text="Нет", callback_data="clear_no")]
    ])
    await message.answer(
        "Вы уверены, что хотите очистить всю историю?",
        reply_markup=keyboard
    )


@dp.callback_query(lambda c: c.data in ["clear_yes", "clear_no"])
async def process_clear(callback: types.CallbackQuery):
    if callback.data == "clear_yes":
        save_history([])
        await callback.message.answer("История очищена.")
    else:
        await callback.message.answer("Очистка отменена.")
    await callback.message.delete()
    await callback.answer()


async def main():
    await set_bot_commands()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())