from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters.command import Command
from database.db import cursor
from keyboards import *
from utils.contract_progress import record_contract_action

router = Router()

@router.message(Command("pay"))
@router.message(F.text.lower().startswith("дать, передать"))
async def func(message: Message):
    user_id = message.from_user.id
    reply = message.reply_to_message
    reply_id = reply.from_user.id
    try:
        summ = int(message.text.split()[1])
    except:
        await message.reply("<i>🤷‍♂️ Неверно\nПример: /pay Сумма</i>")

    cursor.execute("SELECT balance FROM users WHERE user_id = %s", (user_id,))
    balance = cursor.fetchone()[0]
    reply_nick = reply.from_user.username
    
    if summ > balance:
        return await message.reply("<i>💰 У тебя мало мани</i>")
    
    if summ <= 0:
        return await message.reply("<i>💰 Столько мани дать нельзя</i>")
        
    if reply_id != user_id:
        cursor.execute("UPDATE users SET balance = balance - %s WHERE user_id = %s", (summ, user_id))
        cursor.execute("UPDATE users SET balance = balance + %s WHERE user_id = %s", (summ, reply_id))
        record_contract_action(user_id, "pay")
        await message.answer(f"<i>{reply_nick} получил +{summ} 💰 мани</i>")
    else:
        await message.answer(f"<i>{reply_nick} получил +{summ} 💰 мани</i>")