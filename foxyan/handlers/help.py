from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters.command import Command
from database.db import cursor
from keyboards import *

router = Router()

@router.message(Command("help"))
@router.message(F.text.lower().startswith("помощь"))
async def func(message: Message):
    user_id = message.from_user.id
    await message.reply("""
<b>🔍 Все команды</b>
<code>············</code>
<i>🦊 /foxy
🎒 /inventory
🗝 /use
🌤 /walk
🎁 /bonus
✊ /skills
🔆 /market -
🔆 - /sell
🐰 /shop
💵 /top
🎁 /daily — награда за вход
🛠 /craft — рецепты
🍽 /eat — съесть приготовленное
🦊 /care — забота о лисичке
⚔️ /hunt — бой с монстром
🎣 /fish — рыбалка
🏅 /achievements — достижения
⛏ /mine — добыча руды
🌾 /farm — посадить/собрать
😴 /rest — восстановить энергию
🏋️ /train — улучшить параметры
🏡 /home — улучшать норку
🌦 /weather — погода мира
🧭 /expedition — вылазка
📜 /quests — задания дня
✏ /setname
📚 /catalog
💸 /pay
👤 /profile — карточка игрока (или ответом)
🎁 /giftitem — подарок в ответ на сообщение
⚡ /ping
🆔 /id
❔ /version</i>""")