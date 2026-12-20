from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters.command import Command
from database.db import cursor
from keyboards import *

router = Router()

@router.message(Command("shop"))
@router.message(F.text.lower().startswith("магазин"))
async def func(message: Message):
    user_id = message.from_user.id
    await message.answer_sticker("CAACAgIAAxkBAAEOPSpn8WaLa-oIExBPfZJ7D2MMNQPIagACFJQAAp7OCwABee_de7HyAaA2BA")
    await message.reply("<b>✨ Приветики! В моей лавке\nесть крутые вещички для тебя!</b>", reply_markup=shop_kb)

#button
@router.callback_query(F.data == "sbuy_bucket")
async def register(call: CallbackQuery):
    user_id = call.from_user.id
    if call.message.reply_to_message and call.message.reply_to_message.from_user.id == user_id:
        cursor.execute("SELECT balance FROM users WHERE user_id = %s", (user_id,))
        balance = cursor.fetchone()[0]

        if balance >= 650:
            cursor.execute("UPDATE users SET balance = balance - 650 WHERE user_id = %s", (user_id,))
            await call.answer("+1 🪣 Ведро")
        else:
            await call.answer(text="💰 У тебя нехватает мани")
    else:
        await call.answer("😴 Не трогай, не твое")
    
    await call.answer()


@router.callback_query(F.data == "sbuy_basket")
async def register(call: CallbackQuery):
    user_id = call.from_user.id
    if call.message.reply_to_message and call.message.reply_to_message.from_user.id == user_id:
        cursor.execute("SELECT balance FROM users WHERE user_id = %s", (user_id,))
        balance = cursor.fetchone()[0]

        if balance >= 420:
            cursor.execute("UPDATE users SET balance = balance - 420 WHERE user_id = %s", (user_id,))
            await call.answer("+1 🧺 Корзина")
        else:
            await call.answer(text="💰 У тебя нехватает мани")
    else:
        await call.answer("😴 Не трогай, не твое")
    
    await call.answer()


@router.callback_query(F.data == "sbuy_carrot")
async def register(call: CallbackQuery):
    user_id = call.from_user.id
    if call.message.reply_to_message and call.message.reply_to_message.from_user.id == user_id:
        cursor.execute("SELECT balance FROM users WHERE user_id = %s", (user_id,))
        balance = cursor.fetchone()[0]
        cursor.execute("SELECT count FROM items WHERE user_id = %s AND id = %s", (user_id, 'carrot'))
        rows = cursor.fetchall()

        if balance >= 100:
            cursor.execute("UPDATE users SET balance = balance - 100 WHERE user_id = %s", (user_id,))
            apple_count = randint(1, 2)

            if rows:
                cursor.execute("UPDATE items SET count = count + %s WHERE user_id = %s AND id = %s", (apple_count, user_id, "apple"))
            else:
                cursor.execute("INSERT INTO items (user_id, id, name, emoji, count, usage, usage_max) VALUES (%s,%s,%s,%s,%s,%s,%s)", (user_id, "apple", "яблоко", "🍎", apple_count, 0, 0))
            await call.answer("+1 🥕 Морковка")
        else:
            await call.answer(text="💰 У тебя нехватает мани")
    else:
        await call.answer("😴 Не трогай, не твое")
        
    await call.answer()


@router.callback_query(F.data == "sbuy_dice")
async def register(call: CallbackQuery):
    user_id = call.from_user.id
    if call.message.reply_to_message and call.message.reply_to_message.from_user.id == user_id:
        cursor.execute("SELECT balance FROM users WHERE user_id = %s", (user_id,))
        balance = cursor.fetchone()[0]

        if balance >= 50:
            cursor.execute("UPDATE users SET balance = balance - 50 WHERE user_id = %s", (user_id,))
            await call.answer("+1 🎲 Кубик")
        else:
            await call.answer(text="💰 У тебя нехватает мани")
    else:
        await call.answer("😴 Не трогай, не твое")
    
    await call.answer()