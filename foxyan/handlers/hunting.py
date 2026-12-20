import asyncio
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters.command import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from utils.contract_progress import record_contract_action
from database.db import cursor

router = Router()
hp = 10
my_hp = 100
damage = 1
speed_attack = 1.1
is_fighting = False

async def monster_hits(message: Message):
    global hp, my_hp, damage, is_fighting
    
    source = message.reply_to_message
    user_id = source.from_user.id if source and source.from_user else None
    defense = 0
    if user_id is not None:
        cursor.execute("SELECT defense FROM player WHERE user_id = %s", (user_id,))
        row = cursor.fetchone()
        defense = row[0] if row else 0
    kb = InlineKeyboardBuilder()
    kb.button(text="ударить", callback_data="attack")
    
    while my_hp > 0 and hp > 0:
        await asyncio.sleep(speed_attack)
        
        if hp <= 0: 
            break
            
        my_hp -= max(0, damage - defense)
        
        try:
            await message.edit_text(text=f"""
<b>🧟 Зомбарь</b>
<code>............</code>
<i>💕 {hp} | 👊 {damage}
(💕 Мое хп - {my_hp})</i>""", reply_markup=kb.as_markup())
        except Exception:
            pass
            
    if my_hp <= 0:
        await message.answer("💀 Ты проиграл!")
    elif hp <= 0:
        await message.answer("🏆 Ты победил!")
    
    is_fighting = False

@router.message(Command("hunt"))
async def func(message: Message):
    global hp, my_hp, is_fighting
    
    if is_fighting:
        return await message.answer("Ты уже и так дерешься!")
        
    hp, my_hp = 10, 100
    is_fighting = True
    
    kb = InlineKeyboardBuilder()
    kb.button(text="ударить", callback_data="attack")
    
    msg = await message.reply(text=f"""
<b>🧟 Зомбарь</b>
<code>............</code>
<i>💕 {hp} | 👊 {damage}
(💕 Мое хп - {my_hp})</i>""", reply_markup=kb.as_markup())
    
    asyncio.create_task(monster_hits(msg))

@router.callback_query(F.data == "attack")
async def player_attack(call: CallbackQuery):
    global hp, my_hp, damage
    source = call.message.reply_to_message if call.message else None
    if not source or not source.from_user or source.from_user.id != call.from_user.id:
        return await call.answer("Это не твой бой", show_alert=True)
    cursor.execute("SELECT damage FROM player WHERE user_id = %s", (call.from_user.id,))
    row = cursor.fetchone()
    attack_damage = row[0] if row else 2
    if hp <= 0 or my_hp <= 0:
        return await call.answer("Бой завершен!")

    hp -= attack_damage
    if hp <= 0:
        record_contract_action(call.from_user.id, "hunt")
    
    try:
        await call.message.edit_text(text=f"""
<b>🧟 Зомбарь</b>
<code>............</code>
<i>💕 {hp} | 👊 {damage}
(💕 Мое хп - {my_hp})</i>""", reply_markup=call.message.reply_markup)
    except Exception:
        pass
    await call.answer()
