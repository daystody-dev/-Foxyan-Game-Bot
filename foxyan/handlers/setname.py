from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters.command import Command
from database.db import cursor
from keyboards import *
from utils.contract_progress import record_contract_action

router = Router()

@router.message(Command("setname", ignore_mention=True, ignore_case=True))
async def func(message: Message):
    new_nick = message.text[9:].strip()

    if new_nick is None:
        return

    if 3 <= len(new_nick) <= 12:

        new_nick = new_nick.replace("@", "").replace("/", "")

        cursor.execute("UPDATE users SET nick = %s WHERE user_id = %s", (new_nick, message.from_user.id))
        record_contract_action(message.from_user.id, "name")
        await message.reply(f"<i>✏️ Ник изменен на «{new_nick}»</i>")
    else:
        await message.reply("<i>🫟 Длина ника не та (3-12 символов)</i>")