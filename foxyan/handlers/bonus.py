from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters.command import Command
from database.db import cursor
from keyboards import *
from utils.values import *
from utils.contract_progress import record_contract_action

router = Router()

@router.message(Command("bonus"))
@router.message(F.text.lower().startswith("бонус"))
async def func(message: Message):
    user_id = message.from_user.id
    cursor.execute("SELECT nick FROM users WHERE user_id = %s", (user_id,))
    nick = cursor.fetchone()[0]
    cursor.execute("SELECT bonus FROM users WHERE user_id = %s", (user_id,))
    bonus = cursor.fetchone()[0]
    cursor.execute("SELECT bonus_time FROM bot_time WHERE user_id = %s", (user_id,))
    bonus_time = cursor.fetchone()[0]

    hours = bonus_time // 3600
    minutes = (bonus_time % 3600) // 60
    seconds = bonus_time % 60

    if bonus == "true":

        text = ""
        money = randint(25, 50)
        leaf = randint(1, 4)
        tea = randint(1, 2)
        carrot = randint(1, 3)
        mushroom = randint(1, 2)
        apple = randint(1, 2)
        flower = randint(1, 2)

        if randint(1, 100) <= 30:
            text += f"+{leaf} 🍃 листья\n"
            update_item(leaf, "leaf", user_id)

        elif randint(1, 100) <= 30:
            text += f"+{carrot} 🥕 морковки\n"
            update_item(carrot, "carrot", user_id)

        elif randint(1, 100) <= 30:
            text += f"+{tea} 🍵 чай\n"
            update_item(tea, "tea", user_id)

        elif randint(1, 100) <= 30:
            text += f"+{mushroom} 🍄‍🟫 гриб\n"
            update_item(mushroom, "mushroom", user_id)

        elif randint(1, 100) <= 30:
            text += f"+{apple} 🍎 яблоко\n"
            update_item(apple, "apple", user_id)

        elif randint(1, 100) <= 25:
            text += f"+{apple} 🌸 цветик\n"
            update_item(flower, "flower", user_id)
        
        else:
            text += f"+{money} 💰 мани\n"
            cursor.execute("UPDATE users SET balance = balance + %s WHERE user_id = %s", (money, user_id))
        
        cursor.execute("UPDATE users SET bonus = 'false' WHERE user_id = %s", (user_id,))
        record_contract_action(user_id, "bonus")
        await message.reply(f"""
<i>🎁 {nick}
получил бонус
<code>············</code>
{text}</i>""")
    else:
        await message.reply(f"""
<i>⏰ Еще не доступно  
подожди {hours} часов {minutes} минут</i>""")