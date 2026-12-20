from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters.command import Command
from database.db import cursor
from keyboards import *

router = Router()

@router.message(Command("foxy"))
@router.message(F.text.lower().startswith("фокси"))
async def func(message: Message):
    user_id = message.from_user.id
    cursor.execute("SELECT balance, donate FROM users WHERE user_id = %s", (user_id,))
    balance, donate = cursor.fetchone()
    cursor.execute("SELECT level, energy, food, exp, exp_max FROM player WHERE user_id = %s", (user_id,))
    level, energy, food, exp, exp_max = cursor.fetchone()
    await message.reply(f"""
<i>⭐ Уровень {level}
🌀 Опыта {exp}/{exp_max}
💰 Мани {balance}
💎 Кристаллы {donate}
⚡️ Энергии {energy}%
🍭 Хавчик {food}%
💧 Жажда 99%</i>""")

#button
@router.callback_query(F.data == "acces_back")
async def func(call: CallbackQuery):
    user_id = call.from_user.id
    if call.message.reply_to_message and call.message.reply_to_message.from_user.id == user_id:
        cursor.execute("SELECT balance, donate FROM users WHERE user_id = %s", (user_id,))
        balance, donate = cursor.fetchone()
        cursor.execute("SELECT level, energy, food, exp, exp_max FROM player WHERE user_id = %s", (user_id,))
        level, energy, food, exp, exp_max = cursor.fetchone()

        await call.message.edit_text(f"""
<i>⭐️ Уровень {level}
🌀 Опыта {exp}/{exp_max}
💰 Мани {balance}
💎 Кристаллы {donate}
⚡️ Энергии {energy}%
🍭 Хавчик {food}%
💧 Жажда 99%</i>""")
    
    else:
        await call.answer("😴 Не трогай, не твое")
    
    await call.answer()


@router.callback_query(F.data == "accessories_kb")
async def accessories(call: CallbackQuery):
    user_id = call.from_user.id
    if call.message.reply_to_message and call.message.reply_to_message.from_user.id == user_id:
        cursor.execute("SELECT slot, emoji, usage, usage_max FROM items WHERE user_id = %s AND slot > 0", (user_id,))
        equipped = {row[0]: f"{row[1]} {int((row[2]/row[3])*100)}%" for row in cursor.fetchall()}

        cursor.execute("SELECT level FROM player WHERE user_id = %s", (user_id,))
        level = cursor.fetchone()[0]
        if level >= 10: slots = 2; bttn = 2
        else: slots = 1; bttn = 1

        acces = InlineKeyboardBuilder()
        for i in range(1, slots+1):
            acces.button(text=equipped.get(i, "✋"), callback_data=f"slot_{i}") 
        
        acces.button(text="👈 Назад", callback_data="acces_back")
        acces.adjust(bttn)
        await call.message.edit_text("<b>🧺 Аксессуары</b>", reply_markup=acces.as_markup())
    else:
        await call.answer("😴 Не трогай, не твое")

    await call.answer()


@router.callback_query(F.data.startswith("slot_"))
async def show_items_for_slot(call: CallbackQuery):
    slot_num = int(call.data.split("_")[1])
    user_id = call.from_user.id

    if call.message.reply_to_message and call.message.reply_to_message.from_user.id == user_id:
        cursor.execute("SELECT id, name, emoji, slot, usage, usage_max FROM items WHERE user_id = %s AND usage > 0", (user_id,))
        items = cursor.fetchall()

        kb = InlineKeyboardBuilder()
        text_info = f"<b>Слот {slot_num}</b>"
        for item_id, name, emoji, slot, u, u_max in items:
            perc = int((u / u_max) * 100)
            status = " ✅" if slot == slot_num else ""
            kb.button(text=f"{emoji} {name} ({perc}%) {status}", callback_data=f"eq_{item_id}_{slot_num}")
        
        kb.button(text="👈 Назад", callback_data="accessories_kb")
        await call.message.edit_text(text_info, reply_markup=kb.adjust(1).as_markup())

    else:
        await call.answer("😴 Не трогай, не твое")

    await call.answer()


@router.callback_query(F.data.startswith("eq_"))
async def equip_item(call: CallbackQuery):
    _, item_id, slot_num = call.data.split("_")
    user_id, slot_num = call.from_user.id, int(slot_num)
    if call.message.reply_to_message and call.message.reply_to_message.from_user.id == user_id:
        cursor.execute("SELECT slot, name, emoji, usage FROM items WHERE id = %s AND user_id = %s", (item_id, user_id))
        row = cursor.fetchone()
        
        if not row or row[3] <= 0:
            return await call.answer("Вещь сломана или не найдена", show_alert=True)
        
        if row[0] == slot_num:
            cursor.execute("UPDATE items SET slot = 0 WHERE id = %s AND user_id = %s", (item_id, user_id))
            await call.answer(f"Снял {row[1]}")
        else:
            cursor.execute("UPDATE items SET slot = 0 WHERE user_id = %s AND slot = %s", (user_id, slot_num))
            cursor.execute("UPDATE items SET slot = %s WHERE id = %s AND user_id = %s", (slot_num, item_id, user_id))
            await call.answer(f"Надел {row[2]}")

        await accessories(call)
    else:
        await call.answer("😴 Не трогай, не твое")

    await call.answer()