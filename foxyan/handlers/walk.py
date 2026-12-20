import asyncio
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters.command import Command
from database.db import cursor
from keyboards import *
from utils.values import *
from utils.contract_progress import record_contract_action

used = True
router = Router()

@router.message(Command("walk"))
@router.message(F.text.lower().startswith("гулять"))
async def func(message: Message):
    user_id = message.from_user.id
    cursor.execute("SELECT nick FROM users WHERE user_id = %s", (user_id,))
    nick = cursor.fetchone()[0]
    cursor.execute("SELECT location FROM users WHERE user_id = %s", (user_id,))
    location = cursor.fetchone()[0]
    cursor.execute("SELECT walk_time FROM bot_time WHERE user_id = %s", (user_id,))
    walk_time = cursor.fetchone()[0]

    hours = walk_time // 3600
    minutes = (walk_time % 3600) // 60
    
    if location == "in":
        return await message.reply(f"""
<b>🌤 Прогулка</b>
<code>············</code>
<i>Она продлится
{hours} часов {minutes} минут</i>""")

    if location == "not_in":
        return await message.reply("<b>🌤 Прогулка</b>\n\n<i>Гуляй на улице\nи получай ресики</i>", reply_markup=walk_ready_kb)
            
    if location == "ress":
        walk_ress = ""
        leaf_count = 0
        cursor.execute("SELECT skill_walk FROM player WHERE user_id = %s", (user_id,))
        skill_row = cursor.fetchone()
        walk_bonus = min(20, skill_row[0] * 2) if skill_row else 0

        if randint(1, 100) <= min(95, walk_chanche["leaf"] + walk_bonus):
            leaf_count = randint(1, 3)
            cursor.execute("SELECT count FROM items WHERE user_id = %s AND id = %s", (user_id, "leaf"))
            row = cursor.fetchone()
            if row:
                cursor.execute("UPDATE items SET count = count + %s WHERE user_id = %s AND id = %s",
                            (leaf_count, user_id, "leaf"))
            else:
                cursor.execute("INSERT INTO items (user_id, id, name, emoji, count, usage, usage_max) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                            (user_id, "leaf", "листья", "🍃", leaf_count, 0, 0))
            walk_ress += f"+{leaf_count} 🍃 листья\n"

        if randint(1, 100) <= min(95, walk_chanche["apple"] + walk_bonus):
            apple_count = randint(1, 2)
            cursor.execute("SELECT count FROM items WHERE user_id = %s AND id = %s", (user_id, "apple"))
            row = cursor.fetchone()
            if row:
                cursor.execute("UPDATE items SET count = count + %s WHERE user_id = %s AND id = %s",
                            (apple_count, user_id, "apple"))
            else:
                cursor.execute("INSERT INTO items (user_id, id, name, emoji, count, usage, usage_max) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                            (user_id, "apple", "яблоко", "🍎", apple_count, 0, 0))
            walk_ress += f"+{apple_count} 🍎 яблоко\n"

        if randint(1, 100) <= min(95, walk_chanche["mushroom"] + walk_bonus):
            mushroom_count = 1
            cursor.execute("SELECT count FROM items WHERE user_id = %s AND id = %s", (user_id, "mushroom"))
            row = cursor.fetchone()
            if row:
                cursor.execute("UPDATE items SET count = count + %s WHERE user_id = %s AND id = %s",
                            (mushroom_count, user_id, "mushroom"))
            else:
                cursor.execute("INSERT INTO items (user_id, id, name, emoji, count, usage, usage_max) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                            (user_id, "mushroom", "гриб", "🍄‍🟫", mushroom_count, 0, 0))
            walk_ress += f"+{mushroom_count} 🍄‍🟫 гриб\n"

        cursor.execute("SELECT id, name, emoji, usage, usage_max FROM items WHERE user_id = %s AND slot > 0", (user_id,))
        accessories = cursor.fetchall()

        for acc_id, acc_name, acc_emoji, usage, usage_max in accessories:
            if usage <= 0:
                continue

            used = False

            if acc_id == "basket" and leaf_count > 0:
                bonus = randint(1, 3)
                old_leaf_count = leaf_count
                leaf_count += bonus
                cursor.execute("UPDATE items SET count = count + %s WHERE user_id = %s AND id = %s",
                            (bonus, user_id, "leaf"))
                walk_ress = walk_ress.replace(
                    f"+{old_leaf_count} 🍃 листья",
                    f"+{leaf_count} 🍃 листья (🧺)")
                used = True

            if acc_id == "bucket":
                if randint(1, 100) <= 50:
                    cursor.execute("SELECT count FROM items WHERE user_id = %s AND id = %s", (user_id, "water"))
                    row = cursor.fetchone()
                    if row:
                        cursor.execute("UPDATE items SET count = count + 1 WHERE user_id = %s AND id = %s",
                                    (user_id, "water"))
                    else:
                        cursor.execute("INSERT INTO items (user_id, id, name, emoji, count, usage, usage_max) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                                    (user_id, "water", "вода", "💧", 1, 0, 0))
                    walk_ress += "+1 💧 вода (🪣)\n"
                    used = True

            if acc_id == "magnet":
                if randint(1, 100) <= 99:
                    money = randint(10, 20)
                    cursor.execute("UPDATE users SET balance = balance + %s WHERE user_id = %s", (money, user_id,))
                    walk_ress += f"+{money} 💸 мани (🧲)\n"
                    used = True

            if used:
                cursor.execute("UPDATE items SET usage = usage - 1 WHERE id = %s AND user_id = %s", (acc_id, user_id))
                cursor.execute("SELECT usage FROM items WHERE id = %s AND user_id = %s", (acc_id, user_id))
                new_usage = cursor.fetchone()[0]
                if new_usage <= 0:
                    cursor.execute("UPDATE items SET slot = 0 WHERE id = %s AND user_id = %s", (acc_id, user_id))
                    await message.reply(f"<i>🤕 Блин!\n{acc_emoji} {acc_name} сломался!</i>")

        if not walk_ress.strip():
            walk_ress = "пусто."

        cursor.execute("UPDATE users SET location = %s WHERE user_id = %s", ("not_in", user_id))
        record_contract_action(user_id, "walk")
        await message.reply(f"""
<i>🌤 {nick}
Ты пришел
<code>············</code>
{walk_ress}</i>""")
        
#button
@router.callback_query(F.data == "walk_ready")
async def func(call: CallbackQuery):
    user_id = call.from_user.id
    if call.message.reply_to_message and call.message.reply_to_message.from_user.id == user_id:
        cursor.execute("SELECT location FROM users WHERE user_id = %s", (user_id,))
        location = cursor.fetchone()[0]
        cursor.execute("SELECT walk_time FROM bot_time WHERE user_id = %s", (user_id,))
        walk_time = cursor.fetchone()[0]
        cursor.execute("SELECT nick FROM users WHERE user_id = %s", (user_id,))
        nick = cursor.fetchone()[0]

        hours = walk_time // 3600
        minutes = (walk_time % 3600) // 60
        seconds = walk_time % 60

        cursor.execute(f"UPDATE users SET location = %s WHERE user_id = %s", ("in", user_id))
        await call.bot.edit_message_text(f"""
<b>🌤 Прогулка</b>
<code>············</code>
<i>Она продлится
{hours} часов {minutes} минут</i>""",
# reply_markup=forest,
chat_id=call.message.chat.id, message_id=call.message.message_id)
    else:
        await call.answer("😴 Не трогай, не твое")

    await call.answer()