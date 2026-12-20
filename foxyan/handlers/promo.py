from aiogram import Router, F, Bot
from aiogram.types import Message
from aiogram.filters.command import Command
from database.db import cursor
from keyboards import *

router = Router()

@router.message(Command("fcode"))
async def func(message: Message):
    user_id = message.from_user.id
    try:
        name = message.text.split()[1]
        summ = message.text.split()[2]
        act = int(message.text.split()[3])
    except:
        await message.reply("🤷‍♂️ Неверно\nПример: /newcode Название Сумма Активации")
        return

    cursor.execute("SELECT balance FROM users WHERE user_id = %s", (user_id,))
    balance = cursor.fetchone()[0]
    try:
        su2 = (summ).replace("к", "000")
        su3 = (su2).replace("м", "000000")
        su4 = float(su3)
        summ1 = int(su4)
    except:
        await message.reply("‼️ Проверьте правильность ввода команды")
        return

    if summ1 > 0 and act > 0:
        if balance >= summ1 * act:
            cursor.execute("SELECT name FROM promo WHERE name = %s", (name,))
            f = cursor.fetchone()
            if f is None:
                cursor.execute("UPDATE users SET balance = balance - %s WHERE user_id = %s AND balance >= %s", (summ1 * act, user_id, summ1 * act))
                if cursor.rowcount != 1:
                    return await message.reply("<i>💰 Недостаточно мани для создания промокода</i>")
                cursor.execute(f"INSERT INTO promo VALUES(%s, %s, %s, %s)", (user_id, name, summ1, act))
                suu = summ1 * act
                summ2 = '{:,}'.format(suu).replace(',', '.')
                act2 = '{:,}'.format(act).replace(',', '.')
                await message.reply(f"""
<b>Промокод создан</b>
┗ «<code>{name}</code>»
<code>············</code>
<i>💰 {summ1} мани
🎟 {act} активаций</i>""")
            else:
                await message.reply("<i>🙅‍♂️ Промокод с таким название  уже существует</i>")
        else:
            await message.reply("<i>💰 Недостаточно мани для создания промокода</i>")
    else:
        await message.reply("<i>💰 Сумма должна быть положительной</i>")


@router.message(Command("foxycode"))
async def func(message: Message, bot: Bot):
    user_id = message.from_user.id
    cursor.execute("SELECT nick FROM users WHERE user_id = %s", (user_id,))
    nick = cursor.fetchone()[0]
    try:
        name = message.text.split()[1]
    except:
        await message.reply("Не хватает аргументов!\nПример: /foxycode (название)")
        return

    cursor.execute("SELECT name FROM promo WHERE name = %s", (name,))
    f = cursor.fetchone()
    if f != None:
        cursor.execute("SELECT act FROM promo WHERE name = %s", (name,))
        act = cursor.fetchone()
        if int(act[0]) > 0:
            cursor.execute("SELECT name FROM promold WHERE name = %s AND user_id = %s", (name, user_id))
            r = cursor.fetchone()

            if r is None:
                cursor.execute("SELECT money FROM promo WHERE name = %s", (name,))
                summ = cursor.fetchone()[0]
                summ2 = '{:,}'.format(summ).replace(',', '.')
                cursor.execute("SELECT balance from users where user_id = %s", (user_id,))
                balance = cursor.fetchone()[0]
                cursor.execute("UPDATE users SET balance = balance + %s WHERE user_id = %s", (summ, user_id))
                cursor.execute("UPDATE promo SET act = act - 1 WHERE name = %s AND act > 0", (name,))
                cursor.execute("INSERT INTO promold VALUES(%s, %s)", (user_id, name))
                await message.reply(f"""
<b>Опа! Промокод
активирован!</b>
<code>············</code>
<i>+{summ} 💰 мани</i>""")
                await bot.send_message(chat_id=-1003086482868, text=f"<i>👀 Log: {nick} активировал промокод «{name}»</i>")
            else:
                await message.reply("<i>🙅‍♂️ Ты уже использовал этот промокод</i>")
        else:
            await message.reply("<i>😥 Упс! На промокоде закончились активации</i>")
    else:
        await message.reply("<i>🤷‍♂️ Такого промокода нету</i>")
