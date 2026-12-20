from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters.command import Command
from database.db import cursor
from keyboards import *
from utils.values import *
from utils.contract_progress import record_contract_action

router = Router()

@router.message(Command("market"))
@router.message(F.text.lower().startswith("рынок"))
async def func(message: Message):
    user_id = message.from_user.id
    cursor.execute("SELECT nick, name, emoji, count, value FROM market")
    rows = cursor.fetchall()

    if not rows:
        return await message.reply("<b>🔆 Рынок</b>")

    text = ""
    market = InlineKeyboardBuilder()

    for nick, name, emoji, count, value in rows:
        if count <= 0:
            continue
        
        #copy_content = types.CopyTextButton(text=f"/buy {name}") | copy_text=copy_content

        text += f"{emoji} {count} — {value}\n"
        market.button(text=f"{emoji} {count} — 💰 {value} ", callback_data=f"buy_{name}")

    market.adjust(1)
    market = market.as_markup()

    await message.reply(f"<b>🔆 Рынок</b>", reply_markup=market)


@router.message(Command("sell"))
@router.message(F.text.lower().startswith("продать"))
async def func(message: Message):
    user_id = message.from_user.id
    text = message.text
    try:
        item_id = text.lower().split()[1]
        count = int(text.split()[2])
        value = int(text.split()[3])
    except:
        return await message.reply("<i>🤷‍♂️ Неверно\nПример: /sell Ресс Колво Цена</i>")
    
    cursor.execute("SELECT id, name, emoji, count FROM items WHERE (id = %s OR id  = %s OR emoji = %s) AND user_id = %s", (item_id, name_to_id[item_id], item_id, user_id))
    row = cursor.fetchone()

    if not row:
        return await message.reply("<i>🤷‍♂️ Чо за вещь такая?</i>")

    item_id, name, emoji, have_count = row

    if have_count < count:
        return await message.reply("<i>🙅‍♂️ У тебя нет такой вещи</i>")

    nick = message.from_user.username

    insert_market(user_id, item_id, nick, name, emoji, count, value)
    update_item(-count, item_id, user_id)
    record_contract_action(user_id, "sell")
    await message.reply(f"""
<i>✅ Ты выставил
{emoji} {count} за 💰 {value}</i>""")