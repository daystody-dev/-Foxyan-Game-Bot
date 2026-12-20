from aiogram import Router
from aiogram.filters.command import Command
from aiogram.types import Message
from html import escape

from database.db import conn, cursor
from utils.contract_progress import record_contract_action
from utils.values import name_to_id

router = Router()


@router.message(Command("profile"))
async def profile(message: Message):
    target = message.reply_to_message.from_user if message.reply_to_message else message.from_user
    cursor.execute(
        "SELECT u.nick,u.balance,p.level,p.exp,p.exp_max,p.energy,p.energy_max,p.mood "
        "FROM users u JOIN player p ON p.user_id=u.user_id WHERE u.user_id=%s",
        (target.id,),
    )
    row = cursor.fetchone()
    if row is None:
        return await message.reply("У этого игрока пока нет лисички.")
    nick, balance, level, exp, exp_max, energy, energy_max, mood = row
    nick = escape(nick or target.full_name)
    await message.reply(
        f"<b>🦊 Лисичка игрока {nick}</b>\n"
        f"⭐ Уровень {level} · опыт {exp}/{exp_max}\n"
        f"⚡ Энергия {energy}/{energy_max} · 💕 настроение {mood}/100\n"
        f"💰 Мани {balance}"
    )


@router.message(Command("giftitem"))
async def gift_item(message: Message):
    parts = (message.text or "").split()
    target = message.reply_to_message.from_user if message.reply_to_message else None
    if target is None:
        return await message.reply("Ответь на сообщение игрока: /giftitem предмет количество")
    if target.id == message.from_user.id:
        return await message.reply("Лисичка не может подарить вещь самой себе.")
    if len(parts) != 3:
        return await message.reply("Формат: ответь игроку командой /giftitem предмет количество")
    item_id = name_to_id.get(parts[1].lower(), parts[1].lower())
    try:
        quantity = int(parts[2])
    except ValueError:
        return await message.reply("Количество должно быть целым числом.")
    if quantity <= 0:
        return await message.reply("Количество должно быть больше нуля.")

    sender, recipient = message.from_user.id, target.id
    try:
        cursor.execute("BEGIN")
        cursor.execute("SELECT 1 FROM users WHERE user_id=%s", (recipient,))
        if cursor.fetchone() is None:
            conn.rollback()
            return await message.reply("Получатель должен сначала приручить лисичку через /start.")
        cursor.execute(
            "SELECT id,name,emoji FROM items WHERE user_id=%s AND id=%s AND count >= %s LIMIT 1 FOR UPDATE",
            (sender, item_id, quantity),
        )
        item = cursor.fetchone()
        if item is None:
            conn.rollback()
            return await message.reply("У тебя нет такого количества предмета.")
        item_id, name, emoji = item
        cursor.execute(
            "UPDATE items SET count=count-%s WHERE ctid=(SELECT ctid FROM items WHERE user_id=%s AND id=%s AND count >= %s LIMIT 1)",
            (quantity, sender, item_id, quantity),
        )
        if cursor.rowcount != 1:
            conn.rollback()
            return await message.reply("Не удалось передать предмет. Попробуй ещё раз.")
        cursor.execute(
            "UPDATE items SET count=count+%s WHERE ctid=(SELECT ctid FROM items WHERE user_id=%s AND id=%s LIMIT 1)",
            (quantity, recipient, item_id),
        )
        if cursor.rowcount == 0:
            cursor.execute(
                "INSERT INTO items (user_id,id,name,emoji,count,usage,usage_max,slot) VALUES (%s,%s,%s,%s,%s,0,0,0)",
                (recipient, item_id, name, emoji, quantity),
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    record_contract_action(sender, "gift")
    await message.reply(f"🎁 Ты подарил {target.full_name}: {emoji} {name} ×{quantity}.")
