from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters.command import Command
from database.db import cursor
from keyboards import *

router = Router()

@router.message(Command("catalog"))
@router.message(F.text.lower().startswith("каталог"))
async def func(message: Message):
    user_id = message.from_user.id
    await message.reply("""
<b>📚 Все предметы</b>
<i>Список пополняется
<code>············</code>
🍃 Листья
🍄‍🟫 Гриб
🍎 Яблоко
💧 Вода
🌸 Цветок
🎲 Кубик
📦 Ящик
🧺 Корзинка
🪣 Ведро
🧲 Магнит
🔧 Спаннер
🪨 Камень
🐚 Ракушка
🌾 Камыш
🧊 Льдинка
🔮 Обломок реликвии
🐟 Рыба
🍵 Чай
🍲 Суп
🧃 Сок
💐 Венок
🪱 Наживка
🥗 Лесной салат</i>""")