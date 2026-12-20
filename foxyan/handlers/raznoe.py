import time
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters.command import Command
from database.db import cursor
from keyboards import *

router = Router()

@router.message(Command("id", ignore_mention=True, ignore_case=True))
async def func(message: Message):
    reply = message.reply_to_message
    if reply:
        await message.answer(f"""
🆔 User id - <code>{reply.from_user.id}</code>
💭 Chat id - <code>{message.chat.id}</code>""")
    else:
        await message.answer(f"""
🆔 User id - <code>{message.from_user.id}</code>
💭 Chat id - <code>{message.chat.id}</code>""")
        
# @router.message(Command("ping", ignore_mention=True, ignore_case=True))
# async def func(message: Message):
#     start = time.monotonic()
#     msg = await message.answer("<i>⚡️ Замеряем...</i>")
#     end = time.monotonic()
#     latency = (end - start) * 1000
#     await msg.edit_text(f"<i>⚡️ Скорость отклика - <code>{latency:.2f}</code> ms</i>")

@router.message(Command("version", ignore_mention=True, ignore_case=True))
async def func(message: Message):
    await message.reply("""
<i>🦊 Версия - 1
Создан - 32-12-2027</i>""")

# @router.message(Command("rand"))
# async def func(message: Message):
#     user_id = message.from_user.id
#     try:
#         a = int(message.text.split()[1])
#         b = int(message.text.split()[2])
#     except:
#         await message.reply("<i>🤷‍♂️ Неверно\nПример: /rand Число1 Число2</i>")
#     num = randint(a, b)
#     await message.reply(f"<i>🎲 Твое рандомное число - {num}</i>")

# @router.message(Command("foxyan"))
# async def func(message: Message):
#     await message.reply_sticker("CAACAgEAAxkBAAEQmMNpnE8yZPE-ktYAAYAy-O3yved8nqAAApUCAALUaHhFjjtCH5Yl9FU6BA")