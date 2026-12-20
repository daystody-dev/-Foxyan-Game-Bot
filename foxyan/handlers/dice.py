import asyncio
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters.command import Command
from database.db import cursor
from keyboards import *
from utils.values import *

router = Router()

@router.message(Command("dice"))
@router.message(F.text.lower().startswith("кубик"))
async def func(message: Message):
    user_id = message.from_user.id
    global is_dice
    my_value = int(message.text.split()[1])
    stavka = int(message.text.split()[2])
    cursor.execute("SELECT balance FROM users WHERE user_id = %s", (user_id,))
    balance = cursor.fetchone()[0]
    if 6 < my_value <= 0:
        return await message.reply("<i>🙅‍♂️ Выбери цифру от 1 до 6</i>")
    
    if balance < stavka:
        return await message.reply("<i>💰 У тебя мало мани</i>")

    if is_dice:
        dice_msg = await message.reply_dice()
        dice_value = dice_msg.dice.value
        multi = 1.0 + dice_value*0.2
        win = int(stavka * multi)
        is_dice = False
        chance = [1, 2]
        await asyncio.sleep(4)

        if my_value == dice_value:
            cursor.execute(f"UPDATE users SET balance = balance + %s WHERE user_id = %s", (win, user_id))
            await message.reply(f"""
<b>Удача 💪 {multi}</b>
<i><code>+{win}</code> 💰 мани</i>""",
message_effect_id="5046509860389126442")
        else:
            cursor.execute(f"UPDATE users SET balance = balance - %s WHERE user_id = %s", (stavka, user_id))
            await message.reply(f"""
<b>Невезуха 😦</b>
<i><code>-{stavka}</code> 💰 мани</i>""",
message_effect_id="5046589136895476101")
        is_dice = True
    else:
        await message.reply("<i>🙅 Закончи прошлую игру</i>")