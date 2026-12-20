from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters.command import Command
from database.db import cursor
from keyboards import *
from utils.values import *
from utils.contract_progress import record_contract_action

router = Router()

@router.message(Command("inventory", "inv"))
@router.message(F.text.lower().startswith("инвентарь"))
async def func(message: Message):
    user_id = message.from_user.id
    cursor.execute("SELECT id, name, emoji, count, usage, usage_max FROM items WHERE user_id = %s ORDER BY count DESC", (user_id,))
    rows = cursor.fetchall()
    record_contract_action(user_id, "inventory")

    if rows:
        text = ""
        inv = InlineKeyboardBuilder()
        button_max = 0

        for item_id, name, emoji, count, usage, max_usage in rows:
            if count <= 0:
                continue
            
            if usage > 0:
                pracent = int((usage / max_usage) * 100)
                text += f"{emoji} {name} {pracent}%\n"
            else:
                text += f"{emoji} {name} {count}\n"

        if button_max > 0:
            inv.adjust(2)
            inv = inv.as_markup()
        else:
            inv = None

    else:
        text = "Пусто."
        inv = None

    await message.reply(f"""
<b>🎒 Инвентарь</b>
<code>··············</code>
<i>{text}</i>""", reply_markup=inv)