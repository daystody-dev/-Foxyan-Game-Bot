from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters.command import Command, CommandStart
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from database.db import cursor
from keyboards import *

router = Router()

class Start(StatesGroup):
    register = State()
    confirm_name = State()

@router.message(CommandStart())
async def start(message: Message):
    await message.reply(f"""
<i>🖐 Привет {message.from_user.full_name} 
<code>············</code>
🥺 Тут вот лисичка
на ручки просится,
возьмешь ее к себе?</i>""", 
reply_markup=start1)

#button
@router.callback_query(F.data == "start1")
async def func(call: CallbackQuery):
    user_id = call.from_user.id
    if call.message.reply_to_message and call.message.reply_to_message.from_user.id == user_id:
        await call.message.edit_text(f"""
<i>🦊 Теперь ты отвечаешь
за собственую лисичку
<code>············</code>
🍼 За ней надо ухаживать,
поить, кормить, да и
гулять тоже иногда нужно
<code>············</code>
🕳 Кста, у нее есть норка,
не хочешь взглянуть?</i>""",
reply_markup=start2)
    
    else:
        await call.answer("😴 Не трогай, не твое") 
    await call.answer()

@router.callback_query(F.data == "start2")
async def func(call: CallbackQuery, state: FSMContext):
    user_id = call.from_user.id
    if call.message.reply_to_message and call.message.reply_to_message.from_user.id == user_id:
        await call.message.edit_text(f"""
<i>😊 А ниче, уютная такая
<code>············</code>
🤔 Надо б ее назвать как-то, 
чтобы все знали куда пришли
<code>············</code>
<b>✏ Ответь на сообщение с
названием для своей норки</b></i>""")
        await state.set_state(Start.register) 
    
    else:
        await call.answer("😴 Не трогай, не твое")
    await call.answer()

@router.message(Start.register)
async def ask_confirm(message: Message, state: FSMContext):
    await state.update_data(chosen_name=message.text) # Сохраняем имя в память
    
    # Кнопки прямо тут, без лишних функций
    kb = InlineKeyboardBuilder()
    kb.button(text="✅", callback_data="confirm_reg")
    kb.button(text="✏️", callback_data="start2")
    kb = kb.as_markup()
    
    await message.reply(f"""
👀 <b>«{message.text}»</b>?
<code>············</code>
<i>🤔 Оставляем это 
имя или перепишем?</i>""", 
reply_markup=kb)
    
    await state.set_state(Start.confirm_name)

@router.callback_query(F.data == "confirm_reg", Start.confirm_name)
async def finish_registration(call: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    final_name = data.get("chosen_name")
    user_id = call.from_user.id
    full_name = call.from_user.full_name
    
    cursor.execute("SELECT * FROM users WHERE user_id = %s", (user_id,))
    users = cursor.fetchone()

    if users is None:
        cursor.execute("""INSERT INTO users (user_id, nick, banbot, balance, donate, bonus, location, dice_coin) 
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                       (user_id, full_name, 'false', 0, 0, "true", "not_in", 0))

        cursor.execute("""INSERT INTO bot_time (user_id, food_time, bonus_time, walk_time, mine_time, farm_time, sea_time)
                       VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                       (user_id, 55, 86400, 7200, 5400, 7200, 9000))
        
        cursor.execute("""INSERT INTO player (user_id, exp, exp_max, level, energy, energy_max, food, food_max, 
                       skill_damage, damage, skill_defense, defense, skill_walk, 
                       skill_energy, energy_cahnce, skill_twins, twins_change) 
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                       (user_id, 0, 50, 1, 100, 100, 100, 100, 0, 2, 0, 0, 0, 0, 1, 0, 1))

        await call.bot.edit_message_text("""
<i>Привет, жми на кнопку!</i>""", 
chat_id=call.message.chat.id, message_id=call.message.message_id)
        
    else:
        await call.bot.edit_message_text("<i>🦊 У тебя уже есть лисичка</i>", 
                                            chat_id=call.message.chat.id, 
                                            message_id=call.message.message_id)
        
    await state.clear()
    
    await call.message.edit_text(f"""
✨ <i>Ну вот и усе теперь
Лисичка есть, норка есть
<code>············</code>
👻 Скажу тебе сразу, что
сдеся водятся монстрики
Дам тебе меч от них 🗡
<code>············</code>
💬 Можешь зайти к нам
в <a href="t.me/daystody">общий чат</a>, но сначало
прочти <a href="t.me/daystody">правила</a>, чтобы 
быстро не отлететь там</i>""",
disable_web_page_preview=True)
    await call.answer()
