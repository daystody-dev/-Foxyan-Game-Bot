from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters.command import Command
from database.db import cursor
from keyboards import *

router = Router()

@router.message(Command("skills", "skill"))
@router.message(F.text.lower().startswith(("скиллы", "скилл")))
async def func(message: Message):
    user_id = message.from_user.id
    await message.reply("""
<b>✊ Скиллы</b>
<i>• Скилл-поинты 0</i>
<code>············</code>
<blockquote><i>💕 Хепешка - 1
💪 Сила - 10
🛡 Защита - 1
🏃‍♂️ Спиди - 1
🍀 Удача - 1
⚡ Энергос - 1</i></blockquote>
<code>············</code>
<i>❓ получай +1 поинт за 
каждый новый уровень</i>""")