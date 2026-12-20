from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters.command import Command
from database.db import cursor
from keyboards import *

router = Router()

@router.message(Command("top"))
@router.message(F.text.lower().startswith("топ"))
async def func(message: Message):
    user_id = message.from_user.id
    cursor.execute("SELECT balance, nick FROM users WHERE user_id = %s", (user_id,))
    my_balance, my_nick = cursor.fetchone()
    cursor.execute("SELECT nick, balance FROM users ORDER BY balance DESC LIMIT 10") #WHERE user_id != 6328498375
    rows = cursor.fetchall()

    text = "<b>Топ по <u>деньгам 💰</u></b>\n\n"
    for i, (nick, balance) in enumerate(rows, start=1):
        text += f"{i}. <b>{nick}</b> - <i>{balance} мани</i>\n"

    #text += f"<code>············</code>\n<b>⬆️ {my_nick}</b> – <i>{my_balance} мани</i>"
    kb = InlineKeyboardBuilder()
    kb.button(text="⭐ Уровень", callback_data="top_level")
    kb = kb.as_markup()
    await message.answer(text, reply_markup=kb)

#button
@router.callback_query(F.data == "top_balance")
async def func(call: CallbackQuery):
    cursor.execute("SELECT nick, balance FROM users ORDER BY balance DESC LIMIT 10")
    rows = cursor.fetchall()

    text = "<b>Топ по <u>деньгам 💰</u></b>\n\n"
    for i, (nick, balance) in enumerate(rows, start=1):
        text += f"{i}. <b>{nick}</b> — <i>{balance}</i>\n"

    kb = InlineKeyboardBuilder()
    kb.button(text="⭐ Уровень", callback_data="top_level")
    kb = kb.as_markup()
    await call.message.edit_text(text, reply_markup=kb)

@router.callback_query(F.data == "top_level")
async def func(call: CallbackQuery):
    cursor.execute("""
        SELECT u.nick, p.level 
        FROM users u 
        JOIN player p ON u.user_id = p.user_id 
        ORDER BY p.level DESC 
        LIMIT 10
    """)
    rows = cursor.fetchall()

    text = "<b>Топ по <u>уровню ⭐</u></b>\n\n"
    for i, (nick, level) in enumerate(rows, start=1):
        text += f"{i}. <b>{nick}</b> — <i>{level}</i>\n"

    kb = InlineKeyboardBuilder()
    kb.button(text="💰 Мани", callback_data="top_balance")
    kb = kb.as_markup()
    await call.message.edit_text(text, reply_markup=kb)

