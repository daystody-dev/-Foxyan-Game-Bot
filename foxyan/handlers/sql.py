import time
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters.command import Command
from database.db import cursor
from keyboards import *

router = Router()

@router.message(Command("sql"))
async def func(message: Message):
    user_id = message.from_user.id 

    if user_id != 6328498375:
        return await message.reply("<i>💩 Даже не пытайся</i>")

    q = message.text[5:].strip()
    if not q:
        return await message.reply("<b>⚠️ SQL-запрос не указан</b>\n<i>Пример: /sql SELECT * FROM users</i>")

    bot_msg = await message.reply("🔄 SQL-запрос выполняется...")
    try:
        a = time.perf_counter()
        if q.lower().startswith("select"):
            cursor.execute(q)
            rows = cursor.fetchall()
            text = "\n".join([str(row) for row in rows]) or "Нет данных."
            await bot_msg.edit_text(f"<b>🔍 Select</b>\n{text}")
        elif q.lower().startswith("update"):
            cursor.execute(q)
            b = time.perf_counter()
            await bot_msg.edit_text(f"<b>✏ Update</b>\n<i>⚡️ SQL-запрос выполнен за {round((b-a)*1000)} ms.</i>")
        else:
            cursor.execute(q)
            b = time.perf_counter()
            await bot_msg.edit_text(f"<i>⚡️ SQL-запрос выполнен за {round((b-a)*1000)} ms.</i>")
    except Exception as e:
        await bot_msg.edit_text(f"<b>⚠ Ошибочка:</b>\n<i>{e}</i>")