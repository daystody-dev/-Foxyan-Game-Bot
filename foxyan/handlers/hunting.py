import asyncio
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters.command import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from utils.contract_progress import record_contract_action

router = Router()
hp = 10
my_hp = 100
damage = 1
speed_attack = 1.1
is_fighting = False

async def monster_hits(message: Message):
    global hp, my_hp, damage, is_fighting
    
    kb = InlineKeyboardBuilder()
    kb.button(text="ударить", callback_data="attack")
    
    while my_hp > 0 and hp > 0:
        await asyncio.sleep(speed_attack)
        
        if hp <= 0: 
            break
            
        my_hp -= damage
        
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
    
    msg = await message.answer(text=f"""
<b>🧟 Зомбарь</b>
<code>............</code>
<i>💕 {hp} | 👊 {damage}
(💕 Мое хп - {my_hp})</i>""", reply_markup=kb.as_markup())
    
    asyncio.create_task(monster_hits(msg))

@router.callback_query(F.data == "attack")
async def player_attack(call: CallbackQuery):
    global hp, my_hp, damage
    if hp <= 0 or my_hp <= 0:
        return await call.answer("Бой завершен!")

    hp -= 2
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
